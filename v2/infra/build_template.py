"""Generate v2/infra/stack.json, the CloudFormation template for the v2 workflow.

The template is generated so that the ten Lambda functions each get their own least-privilege
role without copy-pasted YAML, and so that the ASL definition and the managed prompts stay in
their own files (v2/workflow/claims.asl.json, v2/prompts/*.txt).

    python v2/infra/build_template.py      # writes v2/infra/stack.json

Human review uses a Step Functions task token and a review page on a Lambda function URL, with
sign-in through an Amazon Cognito user pool. Amazon A2I was the first design; SageMaker workforce
management no longer accepts new customers, so this account cannot create the private workforce
that A2I needs.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

V2 = Path(__file__).resolve().parent.parent
PROJECT = {"Key": "Project", "Value": {"Ref": "ProjectTag"}}
TAGS = [PROJECT]


def sub(s: str) -> dict:
    return {"Fn::Sub": s}


def ref(name: str) -> dict:
    return {"Ref": name}


def gatt(name: str, attr: str) -> dict:
    return {"Fn::GetAtt": [name, attr]}


def stmt(actions, resources, **extra) -> dict:
    s = {"Effect": "Allow", "Action": actions, "Resource": resources}
    s.update(extra)
    return s


def claims_obj(prefix: str) -> dict:
    return sub("${ClaimsBucket.Arn}/" + prefix)


def ledger(*actions: str) -> dict:
    return stmt([f"dynamodb:{a}" for a in actions], gatt("LedgerTable", "Arn"))


KMS_USE = stmt(["kms:Decrypt", "kms:GenerateDataKey"], gatt("DataKey", "Arn"))
LIST_CLAIMS = stmt("s3:ListBucket", gatt("ClaimsBucket", "Arn"))
READ_WORDINGS = [stmt("s3:GetObject", [sub("${PolicyBucket.Arn}/wordings/*"), sub("${PolicyBucket.Arn}/schedules/*"),
                                         sub("${PolicyBucket.Arn}/real-text/*")]),
                 stmt("s3:ListBucket", gatt("PolicyBucket", "Arn"))]
INVOKE_AGENT = stmt("bedrock-agentcore:InvokeAgentRuntime",
                    [gatt("AgentRuntime", "AgentRuntimeArn"), sub("${AgentRuntime.AgentRuntimeArn}/*")])
INTAKE_GUARDRAIL = stmt("bedrock:ApplyGuardrail", gatt("IntakeGuardrail", "GuardrailArn"))
GROUNDING_GUARDRAIL = stmt("bedrock:ApplyGuardrail", gatt("GroundingGuardrail", "GuardrailArn"))

COMMON_ENV = {
    "LEDGER_TABLE": ref("LedgerTable"),
    "CLAIMS_BUCKET": ref("ClaimsBucket"),
    "POLICY_BUCKET": ref("PolicyBucket"),
}

FUNCTIONS = {
    "Prepare": ("prepare", 30, {
        "PROMPT_EXTRACTION": gatt("ExtractionPromptVersion", "Arn"),
        "PROMPT_SUPERVISOR": gatt("SupervisorPromptVersion", "Arn"),
        "PROMPT_SPECIALIST": gatt("SpecialistPromptVersion", "Arn"),
    }, [stmt("s3:GetObject", claims_obj("raw/*")), LIST_CLAIMS, KMS_USE, ledger("PutItem")]),
    "Screen": ("screen", 120, {
        "INTAKE_GUARDRAIL_ID": gatt("IntakeGuardrail", "GuardrailId"),
        "INTAKE_GUARDRAIL_VERSION": gatt("IntakeGuardrailVersion", "Version"),
    }, [stmt("s3:GetObject", claims_obj("raw/*")), stmt("s3:PutObject", claims_obj("masked/*")),
        KMS_USE, INTAKE_GUARDRAIL, ledger("PutItem")]),
    "Extract": ("extract", 600, {
        "AGENT_RUNTIME_ARN": gatt("AgentRuntime", "AgentRuntimeArn"),
        "EXTRACT_MODEL": ref("ExtractModel"),
    }, [stmt("s3:GetObject", claims_obj("raw/*")), stmt("s3:PutObject", claims_obj("runs/*")),
        KMS_USE, INVOKE_AGENT, ledger("PutItem")]),
    "Rules": ("rules", 60, {}, [stmt("s3:GetObject", claims_obj("runs/*")), KMS_USE, *READ_WORDINGS,
                                 ledger("PutItem")]),
    "Assess": ("assess", 900, {
        "AGENT_RUNTIME_ARN": gatt("AgentRuntime", "AgentRuntimeArn"),
        "KB_ID": ref("KnowledgeBase"),
        "REAL_DATA_SOURCE_ID": gatt("RealWordingsDataSource", "DataSourceId"),
        "SUPERVISOR_MODEL": ref("SupervisorModel"),
        "SPECIALIST_MODEL": ref("SpecialistModel"),
    }, [stmt("s3:PutObject", claims_obj("runs/*")), KMS_USE, INVOKE_AGENT, ledger("PutItem")]),
    "Check": ("check", 120, {
        "GROUNDING_GUARDRAIL_ID": gatt("GroundingGuardrail", "GuardrailId"),
        "GROUNDING_GUARDRAIL_VERSION": gatt("GroundingGuardrailVersion", "Version"),
    }, [stmt("s3:GetObject", [claims_obj("runs/*"), claims_obj("masked/*")]), KMS_USE, *READ_WORDINGS,
        GROUNDING_GUARDRAIL, ledger("PutItem")]),
    "Route": ("route", 30, {
        "PAYOUT_THRESHOLDS": ref("PayoutThresholds"),
        "SAMPLE_RATE": ref("SampleRate"),
    }, [ledger("PutItem")]),
    "ReviewStart": ("review_start", 120, {
        "INTAKE_GUARDRAIL_ID": gatt("IntakeGuardrail", "GuardrailId"),
        "INTAKE_GUARDRAIL_VERSION": gatt("IntakeGuardrailVersion", "Version"),
    }, [stmt("s3:GetObject", [claims_obj("runs/*"), claims_obj("masked/*")]),
        stmt("s3:PutObject", claims_obj("runs/*")), KMS_USE, INTAKE_GUARDRAIL, ledger("PutItem")]),
    "ReviewPage": ("review_page", 30, {
        "USER_POOL_ID": ref("ReviewUserPool"),
        "APP_CLIENT_NAME": "claims-review-page",
        "COGNITO_DOMAIN": sub("https://${ReviewDomain}.auth.${AWS::Region}.amazoncognito.com"),
        "REVIEW_GROUP": ref("ReviewGroup"),
    }, [stmt("s3:GetObject", claims_obj("runs/*")), stmt("s3:PutObject", claims_obj("runs/*")), KMS_USE,
        ledger("Scan", "GetItem", "DeleteItem", "PutItem"),
        stmt(["states:SendTaskSuccess", "states:SendTaskFailure"], ref("StateMachine")),
        stmt(["cognito-idp:ListUserPoolClients", "cognito-idp:DescribeUserPoolClient",
              "cognito-idp:AdminListGroupsForUser"], gatt("ReviewUserPool", "Arn"))]),
    "Finalize": ("finalize", 60, {
        "AUDIT_BUCKET": ref("AuditBucket"),
        "NOTIFY_TOPIC_ARN": ref("NotifyTopic"),
    }, [ledger("PutItem", "Query"), stmt("s3:PutObject", sub("${AuditBucket.Arn}/audit/*")), KMS_USE,
        stmt("sns:Publish", ref("NotifyTopic"))]),
}


def lambda_resources() -> dict:
    out: dict = {}
    for name, (handler, timeout, env, statements) in FUNCTIONS.items():
        out[f"{name}LogGroup"] = {
            "Type": "AWS::Logs::LogGroup",
            "Properties": {"LogGroupName": sub(f"/aws/lambda/${{AWS::StackName}}-{handler}"),
                           "RetentionInDays": 7, "KmsKeyId": gatt("DataKey", "Arn"), "Tags": TAGS},
        }
        out[f"{name}Role"] = {
            "Type": "AWS::IAM::Role",
            "Properties": {
                "AssumeRolePolicyDocument": {"Version": "2012-10-17", "Statement": [{
                    "Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"},
                    "Action": "sts:AssumeRole"}]},
                "Policies": [{"PolicyName": "state", "PolicyDocument": {"Version": "2012-10-17", "Statement": [
                    stmt(["logs:CreateLogStream", "logs:PutLogEvents"], sub(f"${{{name}LogGroup.Arn}}")),
                    *statements]}}],
                "Tags": TAGS,
            },
        }
        out[f"{name}Function"] = {
            "Type": "AWS::Lambda::Function",
            "Properties": {
                "FunctionName": sub(f"${{AWS::StackName}}-{handler}"),
                "Runtime": "python3.13", "Architectures": ["arm64"], "MemorySize": 512, "Timeout": timeout,
                "Handler": "review_page.handler" if handler == "review_page" else f"handlers.{handler}",
                "Code": {"S3Bucket": ref("ArtifactBucket"), "S3Key": ref("LambdaCodeKey")},
                "Role": gatt(f"{name}Role", "Arn"),
                "Environment": {"Variables": {**COMMON_ENV, **env}},
                "LoggingConfig": {"LogGroup": ref(f"{name}LogGroup")},
                "Tags": TAGS,
            },
        }
    return out


def prompt(name: str, file: str, variables: list[str]) -> dict:
    text = (V2 / "prompts" / file).read_text(encoding="utf-8").strip()
    variant = {"Name": "default", "TemplateType": "TEXT",
               "TemplateConfiguration": {"Text": {"Text": text,
                                                  "InputVariables": [{"Name": v} for v in variables]}}}
    return {
        f"{name}Prompt": {"Type": "AWS::Bedrock::Prompt", "Properties": {
            "Name": sub(f"${{AWS::StackName}}-{file.removesuffix('.txt')}"),
            "Description": f"System prompt for the {file.removesuffix('.txt')} agent",
            "DefaultVariant": "default", "Variants": [variant],
            "Tags": {"Project": ref("ProjectTag")}}},
        f"{name}PromptVersion": {"Type": "AWS::Bedrock::PromptVersion", "Properties": {
            # The text hash in the description makes CloudFormation cut a new immutable version
            # whenever the prompt text changes.
            "PromptArn": gatt(f"{name}Prompt", "Arn"),
            "Description": f"Version referenced by the workflow, text sha256 {hashlib.sha256(text.encode()).hexdigest()[:12]}",
            "Tags": {"Project": ref("ProjectTag")}}},
    }


def bucket(encryption: dict, **extra) -> dict:
    props = {
        "BucketEncryption": {"ServerSideEncryptionConfiguration": [encryption]},
        "PublicAccessBlockConfiguration": {"BlockPublicAcls": True, "BlockPublicPolicy": True,
                                           "IgnorePublicAcls": True, "RestrictPublicBuckets": True},
        "OwnershipControls": {"Rules": [{"ObjectOwnership": "BucketOwnerEnforced"}]},
        "Tags": TAGS,
    }
    props.update(extra)
    return {"Type": "AWS::S3::Bucket", "Properties": props}


def tls_only(bucket_name: str, extra_statements: list | None = None) -> dict:
    return {"Type": "AWS::S3::BucketPolicy", "Properties": {"Bucket": ref(bucket_name), "PolicyDocument": {
        "Version": "2012-10-17", "Statement": [{
            "Sid": "DenyInsecureTransport", "Effect": "Deny", "Principal": "*", "Action": "s3:*",
            "Resource": [gatt(bucket_name, "Arn"), sub(f"${{{bucket_name}.Arn}}/*")],
            "Condition": {"Bool": {"aws:SecureTransport": "false"}}}] + (extra_statements or [])}}}


KMS = {"ServerSideEncryptionByDefault": {"SSEAlgorithm": "aws:kms", "KMSMasterKeyID": gatt("DataKey", "Arn")},
       "BucketKeyEnabled": True}
SSE_S3 = {"ServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}


def build() -> dict:
    asl = (V2 / "workflow" / "claims.asl.json").read_text(encoding="utf-8")
    substitutions = {f"{n}FunctionArn": gatt(f"{n}Function", "Arn") for n in FUNCTIONS if n != "ReviewPage"}

    resources: dict = {
        # Encryption ------------------------------------------------------------------------
        "DataKey": {"Type": "AWS::KMS::Key", "Properties": {
            "Description": "Claims v2 data key: raw and masked claims, run artifacts, audit copies, logs",
            "EnableKeyRotation": True, "PendingWindowInDays": 7,
            "KeyPolicy": {"Version": "2012-10-17", "Statement": [
                {"Sid": "AccountAdmin", "Effect": "Allow",
                 "Principal": {"AWS": sub("arn:${AWS::Partition}:iam::${AWS::AccountId}:root")},
                 "Action": "kms:*", "Resource": "*"},
                {"Sid": "CloudWatchLogs", "Effect": "Allow",
                 "Principal": {"Service": sub("logs.${AWS::Region}.amazonaws.com")},
                 "Action": ["kms:Encrypt*", "kms:Decrypt*", "kms:ReEncrypt*", "kms:GenerateDataKey*", "kms:Describe*"],
                 "Resource": "*",
                 "Condition": {"ArnLike": {"kms:EncryptionContext:aws:logs:arn":
                     sub("arn:${AWS::Partition}:logs:${AWS::Region}:${AWS::AccountId}:log-group:*")}}},
                {"Sid": "CloudTrail", "Effect": "Allow", "Principal": {"Service": "cloudtrail.amazonaws.com"},
                 "Action": ["kms:GenerateDataKey*", "kms:DescribeKey"], "Resource": "*",
                 "Condition": {"StringEquals": {"aws:SourceAccount": ref("AWS::AccountId")}}}]},
            "Tags": TAGS}},

        # Storage ---------------------------------------------------------------------------
        "ClaimsBucket": bucket(KMS,
            NotificationConfiguration={"EventBridgeConfiguration": {"EventBridgeEnabled": True}},
            LifecycleConfiguration={"Rules": [
                {"Id": "raw-30-days", "Status": "Enabled", "Prefix": "raw/", "ExpirationInDays": 30},
                {"Id": "everything-else-30-days", "Status": "Enabled", "ExpirationInDays": 30}]}),
        "ClaimsBucketPolicy": tls_only("ClaimsBucket"),
        "PolicyBucket": bucket(SSE_S3),
        "PolicyBucketPolicy": tls_only("PolicyBucket"),
        # Audit copies: Object Lock in governance mode with a 1-day default retention. Compliance
        # mode or a long retention would stop the lab from being torn down.
        "AuditBucket": bucket(KMS,
            VersioningConfiguration={"Status": "Enabled"},
            ObjectLockEnabled=True,
            ObjectLockConfiguration={"ObjectLockEnabled": "Enabled",
                                     "Rule": {"DefaultRetention": {"Mode": "GOVERNANCE", "Days": 1}}}),
        "AuditBucketPolicy": tls_only("AuditBucket"),
        "LedgerTable": {"Type": "AWS::DynamoDB::Table", "Properties": {
            "BillingMode": "PAY_PER_REQUEST",
            "AttributeDefinitions": [{"AttributeName": "pk", "AttributeType": "S"},
                                     {"AttributeName": "sk", "AttributeType": "S"}],
            "KeySchema": [{"AttributeName": "pk", "KeyType": "HASH"}, {"AttributeName": "sk", "KeyType": "RANGE"}],
            "SSESpecification": {"SSEEnabled": True}, "Tags": TAGS}},

        # CloudTrail data events on the restricted raw/ prefix -------------------------------------
        "TrailBucket": bucket(SSE_S3, LifecycleConfiguration={"Rules": [
            {"Id": "expire", "Status": "Enabled", "ExpirationInDays": 30}]}),
        "TrailBucketPolicy": tls_only("TrailBucket", [
            {"Sid": "TrailAcl", "Effect": "Allow", "Principal": {"Service": "cloudtrail.amazonaws.com"},
             "Action": "s3:GetBucketAcl", "Resource": gatt("TrailBucket", "Arn"),
             "Condition": {"StringEquals": {"aws:SourceArn": sub(
                 "arn:${AWS::Partition}:cloudtrail:${AWS::Region}:${AWS::AccountId}:trail/${AWS::StackName}-raw-access")}}},
            {"Sid": "TrailWrite", "Effect": "Allow", "Principal": {"Service": "cloudtrail.amazonaws.com"},
             "Action": "s3:PutObject", "Resource": sub("${TrailBucket.Arn}/AWSLogs/${AWS::AccountId}/*"),
             "Condition": {"StringEquals": {"s3:x-amz-acl": "bucket-owner-full-control", "aws:SourceArn": sub(
                 "arn:${AWS::Partition}:cloudtrail:${AWS::Region}:${AWS::AccountId}:trail/${AWS::StackName}-raw-access")}}}]),
        "RawAccessTrail": {"Type": "AWS::CloudTrail::Trail", "DependsOn": "TrailBucketPolicy", "Properties": {
            "TrailName": sub("${AWS::StackName}-raw-access"), "S3BucketName": ref("TrailBucket"),
            "IsLogging": True, "IsMultiRegionTrail": False, "IncludeGlobalServiceEvents": False,
            "EnableLogFileValidation": True,
            "AdvancedEventSelectors": [{"Name": "Raw claim objects", "FieldSelectors": [
                {"Field": "eventCategory", "Equals": ["Data"]},
                {"Field": "resources.type", "Equals": ["AWS::S3::Object"]},
                {"Field": "resources.ARN", "StartsWith": [sub("${ClaimsBucket.Arn}/raw/")]}]}],
            "Tags": TAGS}},

        # Guardrails ------------------------------------------------------------------------
        "IntakeGuardrail": {"Type": "AWS::Bedrock::Guardrail", "Properties": {
            "Name": sub("${AWS::StackName}-intake"),
            "Description": "Masks PII in claim documents (built-in entities and SA patterns) and detects prompt attacks without blocking.",
            "BlockedInputMessaging": "This claim text was blocked by the intake guardrail.",
            "BlockedOutputsMessaging": "This text was blocked by the intake guardrail.",
            "SensitiveInformationPolicyConfig": {
                # InputAction and InputEnabled must be set: with Action alone the guardrail masks nothing on input.
                "PiiEntitiesConfig": [{"Type": t, "Action": "ANONYMIZE", "InputAction": "ANONYMIZE", "InputEnabled": True} for t in (
                    "NAME", "EMAIL", "PHONE", "ADDRESS", "CREDIT_DEBIT_CARD_NUMBER", "US_SOCIAL_SECURITY_NUMBER",
                    "US_BANK_ACCOUNT_NUMBER", "INTERNATIONAL_BANK_ACCOUNT_NUMBER")],
                "RegexesConfig": "__SA_REGEXES__"},
            "ContentPolicyConfig": {"FiltersConfig": [{
                "Type": "PROMPT_ATTACK", "InputStrength": "HIGH", "OutputStrength": "NONE",
                "InputAction": "NONE", "InputEnabled": True}]},
            "Tags": TAGS}},
        "IntakeGuardrailVersion": {"Type": "AWS::Bedrock::GuardrailVersion", "Properties": {
            "GuardrailIdentifier": gatt("IntakeGuardrail", "GuardrailId"), "Description": "v2 intake policy"}},
        "GroundingGuardrail": {"Type": "AWS::Bedrock::Guardrail", "Properties": {
            "Name": sub("${AWS::StackName}-grounding"),
            "Description": "Contextual grounding check on specialist assessments, detect mode (scores only).",
            "BlockedInputMessaging": "Blocked.", "BlockedOutputsMessaging": "Blocked.",
            "ContextualGroundingPolicyConfig": {"FiltersConfig": [
                {"Type": "GROUNDING", "Threshold": ref("GroundingThreshold"), "Action": "NONE", "Enabled": True},
                {"Type": "RELEVANCE", "Threshold": ref("RelevanceThreshold"), "Action": "NONE", "Enabled": True}]},
            "Tags": TAGS}},
        "GroundingGuardrailVersion": {"Type": "AWS::Bedrock::GuardrailVersion", "Properties": {
            "GuardrailIdentifier": gatt("GroundingGuardrail", "GuardrailId"), "Description": "v2 grounding policy"}},

        # Knowledge Base on S3 Vectors --------------------------------------------------------
        "VectorBucket": {"Type": "AWS::S3Vectors::VectorBucket", "Properties": {"Tags": TAGS}},
        "VectorIndex": {"Type": "AWS::S3Vectors::Index", "Properties": {
            "VectorBucketArn": gatt("VectorBucket", "VectorBucketArn"), "IndexName": "policy-clauses",
            "DataType": "float32", "Dimension": 1024, "DistanceMetric": "cosine",
            "MetadataConfiguration": {"NonFilterableMetadataKeys": ["AMAZON_BEDROCK_TEXT", "AMAZON_BEDROCK_METADATA"]},
            "Tags": TAGS}},
        "KnowledgeBaseRole": {"Type": "AWS::IAM::Role", "Properties": {
            "AssumeRolePolicyDocument": {"Version": "2012-10-17", "Statement": [{
                "Effect": "Allow", "Principal": {"Service": "bedrock.amazonaws.com"}, "Action": "sts:AssumeRole",
                "Condition": {"StringEquals": {"aws:SourceAccount": ref("AWS::AccountId")}}}]},
            "Policies": [{"PolicyName": "kb", "PolicyDocument": {"Version": "2012-10-17", "Statement": [
                stmt("bedrock:InvokeModel", sub("arn:${AWS::Partition}:bedrock:${AWS::Region}::foundation-model/amazon.titan-embed-text-v2:0")),
                stmt("s3:GetObject", [sub("${PolicyBucket.Arn}/kb/*"), sub("${PolicyBucket.Arn}/real/*")]),
                # Foundation-model parser for the real PDFs (cross-region profile and its member models).
                stmt("bedrock:InvokeModel", [
                    sub("arn:${AWS::Partition}:bedrock:${AWS::Region}:${AWS::AccountId}:inference-profile/${ParsingModel}"),
                    "arn:aws:bedrock:*::foundation-model/*"]),
                stmt("bedrock:GetInferenceProfile",
                     sub("arn:${AWS::Partition}:bedrock:${AWS::Region}:${AWS::AccountId}:inference-profile/${ParsingModel}")),
                stmt("s3:ListBucket", gatt("PolicyBucket", "Arn")),
                stmt(["s3vectors:PutVectors", "s3vectors:GetVectors", "s3vectors:DeleteVectors",
                      "s3vectors:QueryVectors", "s3vectors:GetIndex"], gatt("VectorIndex", "IndexArn"))]}}],
            "Tags": TAGS}},
        "KnowledgeBase": {"Type": "AWS::Bedrock::KnowledgeBase", "Properties": {
            "Name": sub("${AWS::StackName}-policy-clauses"),
            "Description": "Policy wording sections with policy number and effective-date metadata",
            "RoleArn": gatt("KnowledgeBaseRole", "Arn"),
            "KnowledgeBaseConfiguration": {"Type": "VECTOR", "VectorKnowledgeBaseConfiguration": {
                "EmbeddingModelArn": sub("arn:${AWS::Partition}:bedrock:${AWS::Region}::foundation-model/amazon.titan-embed-text-v2:0"),
                "EmbeddingModelConfiguration": {"BedrockEmbeddingModelConfiguration": {
                    "Dimensions": 1024, "EmbeddingDataType": "FLOAT32"}}}},
            "StorageConfiguration": {"Type": "S3_VECTORS", "S3VectorsConfiguration": {
                "IndexArn": gatt("VectorIndex", "IndexArn")}},
            "Tags": {"Project": ref("ProjectTag")}}},
        "PolicyDataSource": {"Type": "AWS::Bedrock::DataSource", "Properties": {
            "Name": "policy-sections", "KnowledgeBaseId": ref("KnowledgeBase"), "DataDeletionPolicy": "DELETE",
            "DataSourceConfiguration": {"Type": "S3", "S3Configuration": {
                "BucketArn": gatt("PolicyBucket", "Arn"), "InclusionPrefixes": ["kb/"]}},
            # One document per policy section, so no chunking: a clause is never split.
            "VectorIngestionConfiguration": {"ChunkingConfiguration": {"ChunkingStrategy": "NONE"}}}},
        "RealWordingsDataSource": {"Type": "AWS::Bedrock::DataSource", "Properties": {
            "Name": "real-wordings", "KnowledgeBaseId": ref("KnowledgeBase"), "DataDeletionPolicy": "DELETE",
            "Description": "Published SA motor and household policy wordings (PDF), parsed by a foundation model",
            "DataSourceConfiguration": {"Type": "S3", "S3Configuration": {
                "BucketArn": gatt("PolicyBucket", "Arn"), "InclusionPrefixes": ["real/"]}},
            "VectorIngestionConfiguration": {
                "ParsingConfiguration": {"ParsingStrategy": "BEDROCK_FOUNDATION_MODEL",
                    "BedrockFoundationModelConfiguration": {
                        "ModelArn": sub("arn:${AWS::Partition}:bedrock:${AWS::Region}:${AWS::AccountId}:inference-profile/${ParsingModel}"),
                        "ParsingPrompt": {"ParsingPromptText": (V2 / "prompts" / "parsing.txt").read_text(encoding="utf-8").strip()}}},
                # Parent chunks keep a clause with its section; child chunks are what gets matched.
                "ChunkingConfiguration": {"ChunkingStrategy": "HIERARCHICAL", "HierarchicalChunkingConfiguration": {
                    "LevelConfigurations": [{"MaxTokens": 1500}, {"MaxTokens": 300}], "OverlapTokens": 60}}}}},

        # AgentCore Runtime -----------------------------------------------------------------
        "AgentRole": {"Type": "AWS::IAM::Role", "Properties": {
            "AssumeRolePolicyDocument": {"Version": "2012-10-17", "Statement": [{
                "Effect": "Allow", "Principal": {"Service": "bedrock-agentcore.amazonaws.com"},
                "Action": "sts:AssumeRole",
                "Condition": {"StringEquals": {"aws:SourceAccount": ref("AWS::AccountId")},
                              "ArnLike": {"aws:SourceArn": sub("arn:${AWS::Partition}:bedrock-agentcore:${AWS::Region}:${AWS::AccountId}:*")}}}]},
            "Policies": [{"PolicyName": "agents", "PolicyDocument": {"Version": "2012-10-17", "Statement": [
                stmt(["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"], [
                    "arn:aws:bedrock:*::foundation-model/*",
                    sub("arn:${AWS::Partition}:bedrock:*:${AWS::AccountId}:inference-profile/*")]),
                stmt("bedrock:GetPrompt", sub("arn:${AWS::Partition}:bedrock:${AWS::Region}:${AWS::AccountId}:prompt/*")),
                stmt("bedrock:Retrieve", gatt("KnowledgeBase", "KnowledgeBaseArn")),
                stmt("s3:GetObject", [claims_obj("raw/*"), claims_obj("masked/*")]),
                *READ_WORDINGS,
                stmt("s3:GetObject", sub("arn:${AWS::Partition}:s3:::${ArtifactBucket}/${AgentCodeKey}")),
                KMS_USE,
                stmt(["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams",
                      "logs:DescribeLogGroups"],
                     sub("arn:${AWS::Partition}:logs:${AWS::Region}:${AWS::AccountId}:log-group:/aws/bedrock-agentcore/runtimes/*")),
                stmt(["xray:PutTraceSegments", "xray:PutTelemetryRecords"], "*"),
                stmt("cloudwatch:PutMetricData", "*", Condition={"StringEquals": {"cloudwatch:namespace": "bedrock-agentcore"}}),
                stmt(["bedrock-agentcore:GetWorkloadAccessToken", "bedrock-agentcore:GetWorkloadAccessTokenForJWT",
                      "bedrock-agentcore:GetWorkloadAccessTokenForUserId"],
                     sub("arn:${AWS::Partition}:bedrock-agentcore:${AWS::Region}:${AWS::AccountId}:workload-identity-directory/default*"))]}}],
            "Tags": TAGS}},
        "AgentRuntime": {"Type": "AWS::BedrockAgentCore::Runtime", "Properties": {
            "AgentRuntimeName": sub("claims_agents_${RuntimeSuffix}"),
            "Description": "Claims v2: extraction agent, supervisor and specialist agents (Strands)",
            "AgentRuntimeArtifact": {"CodeConfiguration": {
                "Code": {"S3": {"Bucket": ref("ArtifactBucket"), "Prefix": ref("AgentCodeKey")}},
                "Runtime": "PYTHON_3_13", "EntryPoint": ["main.py"]}},
            "RoleArn": gatt("AgentRole", "Arn"),
            "NetworkConfiguration": {"NetworkMode": "PUBLIC"},
            "ProtocolConfiguration": "HTTP",
            "Tags": {"Project": ref("ProjectTag")}}},

        # Prompts are added below -------------------------------------------------------------

        # Workflow --------------------------------------------------------------------------
        "StateMachineRole": {"Type": "AWS::IAM::Role", "Properties": {
            "AssumeRolePolicyDocument": {"Version": "2012-10-17", "Statement": [{
                "Effect": "Allow", "Principal": {"Service": "states.amazonaws.com"}, "Action": "sts:AssumeRole",
                "Condition": {"StringEquals": {"aws:SourceAccount": ref("AWS::AccountId")}}}]},
            "Policies": [{"PolicyName": "invoke", "PolicyDocument": {"Version": "2012-10-17", "Statement": [
                stmt("lambda:InvokeFunction", [gatt(f"{n}Function", "Arn") for n in FUNCTIONS if n != "ReviewPage"])]}}],
            "Tags": TAGS}},
        "StateMachine": {"Type": "AWS::StepFunctions::StateMachine", "Properties": {
            "StateMachineName": sub("${AWS::StackName}-claims"),
            "StateMachineType": "STANDARD",
            "RoleArn": gatt("StateMachineRole", "Arn"),
            "DefinitionString": asl,
            "DefinitionSubstitutions": substitutions,
            "Tags": TAGS}},
        "StartRole": {"Type": "AWS::IAM::Role", "Properties": {
            "AssumeRolePolicyDocument": {"Version": "2012-10-17", "Statement": [{
                "Effect": "Allow", "Principal": {"Service": "events.amazonaws.com"}, "Action": "sts:AssumeRole",
                "Condition": {"StringEquals": {"aws:SourceAccount": ref("AWS::AccountId")}}}]},
            "Policies": [{"PolicyName": "start", "PolicyDocument": {"Version": "2012-10-17", "Statement": [
                stmt("states:StartExecution", ref("StateMachine"))]}}],
            "Tags": TAGS}},
        "ClaimUploadedRule": {"Type": "AWS::Events::Rule", "Properties": {
            "Description": "A claim form uploaded to raw/<run>/<claim>/claim.txt starts the workflow",
            "EventPattern": {"source": ["aws.s3"], "detail-type": ["Object Created"],
                             "detail": {"bucket": {"name": [ref("ClaimsBucket")]},
                                        "object": {"key": [{"wildcard": "raw/*/*/claim.txt"}]}}},
            "Targets": [{"Id": "workflow", "Arn": ref("StateMachine"), "RoleArn": gatt("StartRole", "Arn")}]}},
        "NotifyTopic": {"Type": "AWS::SNS::Topic", "Properties": {
            "TopicName": sub("${AWS::StackName}-decisions"), "KmsMasterKeyId": "alias/aws/sns", "Tags": TAGS}},

        # Human review: Cognito sign-in and the review page ---------------------------------------
        "ReviewUserPool": {"Type": "AWS::Cognito::UserPool", "Properties": {
            "UserPoolName": sub("${AWS::StackName}-reviewers"),
            "UsernameAttributes": ["email"], "AutoVerifiedAttributes": ["email"],
            "AdminCreateUserConfig": {"AllowAdminCreateUserOnly": True, "InviteMessageTemplate": {
                "EmailSubject": "Claims review page: your sign-in",
                "EmailMessage": "You are a reviewer for the claims v2 lab. Username: {username}. Temporary password: {####}"}},
            "Policies": {"PasswordPolicy": {"MinimumLength": 12, "RequireLowercase": True, "RequireUppercase": True,
                                            "RequireNumbers": True, "RequireSymbols": False,
                                            "TemporaryPasswordValidityDays": 3}},
            "AccountRecoverySetting": {"RecoveryMechanisms": [{"Name": "verified_email", "Priority": 1}]},
            "UserPoolTags": {"Project": ref("ProjectTag")}}},
        "ReviewDomain": {"Type": "AWS::Cognito::UserPoolDomain", "Properties": {
            "UserPoolId": ref("ReviewUserPool"), "Domain": sub("claims-review-${AWS::AccountId}"),
            "ManagedLoginVersion": 1}},
        "ReviewGroup": {"Type": "AWS::Cognito::UserPoolGroup", "Properties": {
            "UserPoolId": ref("ReviewUserPool"), "GroupName": "claims-reviewers",
            "Description": "Users who may decide claims on the review page"}},
        "ReviewAppClient": {"Type": "AWS::Cognito::UserPoolClient", "Properties": {
            "UserPoolId": ref("ReviewUserPool"), "ClientName": "claims-review-page", "GenerateSecret": True,
            "AllowedOAuthFlows": ["code"], "AllowedOAuthScopes": ["openid", "email", "aws.cognito.signin.user.admin"],
            "AllowedOAuthFlowsUserPoolClient": True, "SupportedIdentityProviders": ["COGNITO"],
            "CallbackURLs": [sub("${ReviewPageUrl.FunctionUrl}callback")],
            "LogoutURLs": [gatt("ReviewPageUrl", "FunctionUrl")],
            "ExplicitAuthFlows": ["ALLOW_USER_SRP_AUTH", "ALLOW_REFRESH_TOKEN_AUTH"],
            "AccessTokenValidity": 60, "IdTokenValidity": 60, "TokenValidityUnits": {
                "AccessToken": "minutes", "IdToken": "minutes"},
            "PreventUserExistenceErrors": "ENABLED"}},
        "Reviewer": {"Type": "AWS::Cognito::UserPoolUser", "Properties": {
            "UserPoolId": ref("ReviewUserPool"), "Username": ref("ReviewerEmail"),
            "DesiredDeliveryMediums": ["EMAIL"],
            "UserAttributes": [{"Name": "email", "Value": ref("ReviewerEmail")},
                               {"Name": "email_verified", "Value": "true"}]}},
        "ReviewerInGroup": {"Type": "AWS::Cognito::UserPoolUserToGroupAttachment", "Properties": {
            "UserPoolId": ref("ReviewUserPool"), "GroupName": ref("ReviewGroup"), "Username": ref("Reviewer")}},
        "ReviewPageUrl": {"Type": "AWS::Lambda::Url", "Properties": {
            "TargetFunctionArn": gatt("ReviewPageFunction", "Arn"), "AuthType": "NONE"}},
        "ReviewPageUrlPermission": {"Type": "AWS::Lambda::Permission", "Properties": {
            "FunctionName": ref("ReviewPageFunction"), "Action": "lambda:InvokeFunctionUrl",
            "Principal": "*", "FunctionUrlAuthType": "NONE"}},
        "ReviewPageInvokePermission": {"Type": "AWS::Lambda::Permission", "Properties": {
            "FunctionName": ref("ReviewPageFunction"), "Action": "lambda:InvokeFunction",
            "Principal": "*", "InvokedViaFunctionUrl": True}},
    }
    resources.update(prompt("Extraction", "extraction.txt", []))
    resources.update(prompt("Supervisor", "supervisor.txt", []))
    resources.update(prompt("Specialist", "specialist.txt", ["line"]))
    resources.update(lambda_resources())

    import sys
    sys.path.insert(0, str(V2.parent))
    from claims_v2.pii import GUARDRAIL_REGEXES
    resources["IntakeGuardrail"]["Properties"]["SensitiveInformationPolicyConfig"]["RegexesConfig"] = [
        {"Name": name, "Pattern": pattern, "Action": "ANONYMIZE", "InputAction": "ANONYMIZE", "InputEnabled": True}
        for name, pattern in GUARDRAIL_REGEXES.items()]

    # A GuardrailVersion is only published when the resource changes, so tie its description to
    # the guardrail's configuration: any policy change then publishes a new version.
    for g in ("IntakeGuardrail", "GroundingGuardrail"):
        digest = hashlib.sha256(json.dumps(resources[g]["Properties"], sort_keys=True).encode()).hexdigest()[:12]
        resources[f"{g}Version"]["Properties"]["Description"] += f", config sha256 {digest}"

    return {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Description": "Insurance claims v2 lab: Step Functions, AgentCore agents, Guardrails, Knowledge Base on S3 Vectors, human review page with Cognito sign-in, decision ledger. Tag Project=claims-poc.",
        "Parameters": {
            "ProjectTag": {"Type": "String", "Default": "claims-poc"},
            "ArtifactBucket": {"Type": "String", "Description": "Bucket that holds the Lambda and agent code zips"},
            "LambdaCodeKey": {"Type": "String"},
            "AgentCodeKey": {"Type": "String"},
            "RuntimeSuffix": {"Type": "String", "Default": "v2", "AllowedPattern": "[a-zA-Z0-9_]{1,20}"},
            "ExtractModel": {"Type": "String", "Default": "us.anthropic.claude-haiku-4-5-20251001-v1:0"},
            "SupervisorModel": {"Type": "String", "Default": "us.anthropic.claude-haiku-4-5-20251001-v1:0"},
            "SpecialistModel": {"Type": "String", "Default": "us.anthropic.claude-haiku-4-5-20251001-v1:0"},
            "GroundingThreshold": {"Type": "Number", "Default": 0.75},
            "RelevanceThreshold": {"Type": "Number", "Default": 0.5},
            "PayoutThresholds": {"Type": "String", "Default": '{"ZAR": 150000, "USD": 10000}'},
            "SampleRate": {"Type": "String", "Default": "0.2",
                           "Description": "Share of auto-decided claims also sent for quality review"},
            "ParsingModel": {"Type": "String", "Default": "us.anthropic.claude-haiku-4-5-20251001-v1:0",
                             "Description": "Inference profile that parses the real policy PDFs"},
            "ReviewerEmail": {"Type": "String", "Description": "The reviewer's email address. Cognito sends the sign-in invitation here."},
        },
        "Resources": resources,
        "Outputs": {
            "ClaimsBucket": {"Value": ref("ClaimsBucket")},
            "PolicyBucket": {"Value": ref("PolicyBucket")},
            "AuditBucket": {"Value": ref("AuditBucket")},
            "TrailBucket": {"Value": ref("TrailBucket")},
            "LedgerTable": {"Value": ref("LedgerTable")},
            "StateMachineArn": {"Value": ref("StateMachine")},
            "KnowledgeBaseId": {"Value": ref("KnowledgeBase")},
            "DataSourceId": {"Value": gatt("PolicyDataSource", "DataSourceId")},
            "RealDataSourceId": {"Value": gatt("RealWordingsDataSource", "DataSourceId")},
            "AgentRuntimeArn": {"Value": gatt("AgentRuntime", "AgentRuntimeArn")},
            "ReviewPageUrl": {"Value": gatt("ReviewPageUrl", "FunctionUrl")},
            "DataKeyArn": {"Value": gatt("DataKey", "Arn")},
            "NotifyTopicArn": {"Value": ref("NotifyTopic")},
            "ExtractionPromptVersionArn": {"Value": gatt("ExtractionPromptVersion", "Arn")},
            "SupervisorPromptVersionArn": {"Value": gatt("SupervisorPromptVersion", "Arn")},
            "SpecialistPromptVersionArn": {"Value": gatt("SpecialistPromptVersion", "Arn")},
            "SpecialistPromptArn": {"Value": gatt("SpecialistPrompt", "Arn")},
        },
    }


if __name__ == "__main__":
    out = V2 / "infra" / "stack.json"
    out.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}")
