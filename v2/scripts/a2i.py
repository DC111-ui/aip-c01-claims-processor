"""Create or delete the Amazon A2I pieces that CloudFormation does not support.

    python v2/scripts/a2i.py setup --email reviewer@example.com
    python v2/scripts/a2i.py teardown

setup creates, in order:
1. a Cognito user pool, app client, domain and group for the private workforce;
2. the SageMaker private workforce and a work team that uses that group;
3. the reviewer user (Cognito emails an invitation with a temporary password);
4. the human task UI from v2/review/worker-template.html;
5. the flow definition, writing reviewer output to s3://<claims bucket>/a2i/ with the data key;
6. the SSM parameter the review Lambda reads for the flow definition ARN.

Everything is tagged Project=claims-poc. One private workforce is allowed per Region, so setup
stops if the account already has one that this script did not create.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "v2" / "build" / "a2i.json"
STACK = os.environ.get("CLAIMS_V2_STACK", "claims-poc-v2")
TAG = {"Key": "Project", "Value": "claims-poc"}
WORKFORCE = "claims-poc-reviewers"


def outputs(cfn) -> dict[str, str]:
    stack = cfn.describe_stacks(StackName=STACK)["Stacks"][0]
    return {o["OutputKey"]: o["OutputValue"] for o in stack.get("Outputs", [])}


def setup(session: boto3.Session, email: str) -> None:
    out = outputs(session.client("cloudformation"))
    cognito, sm, ssm = session.client("cognito-idp"), session.client("sagemaker"), session.client("ssm")
    existing = sm.list_workforces().get("Workforces", [])
    if existing and existing[0]["WorkforceName"] != WORKFORCE:
        sys.exit(f"This Region already has a private workforce ({existing[0]['WorkforceName']}). "
                 "Use it or delete it first.")
    state = json.loads(STATE.read_text()) if STATE.exists() else {}

    if "user_pool_id" not in state:
        pool = cognito.create_user_pool(
            PoolName=f"{STACK}-reviewers",
            AdminCreateUserConfig={"AllowAdminCreateUserOnly": True},
            AutoVerifiedAttributes=["email"], UsernameAttributes=["email"],
            MfaConfiguration="OFF", UserPoolTags={"Project": "claims-poc"},
        )["UserPool"]
        state["user_pool_id"] = pool["Id"]
        STATE.write_text(json.dumps(state, indent=2))
    pool_id = state["user_pool_id"]

    if "client_id" not in state:
        client = cognito.create_user_pool_client(
            UserPoolId=pool_id, ClientName="a2i-workforce", GenerateSecret=True,
            AllowedOAuthFlows=["code", "implicit"], AllowedOAuthScopes=["email", "openid", "profile"],
            AllowedOAuthFlowsUserPoolClient=True, SupportedIdentityProviders=["COGNITO"],
            CallbackURLs=["https://example.com/callback"], LogoutURLs=["https://example.com/logout"],
            ExplicitAuthFlows=["ALLOW_USER_SRP_AUTH", "ALLOW_REFRESH_TOKEN_AUTH"],
        )["UserPoolClient"]
        state["client_id"] = client["ClientId"]
        STATE.write_text(json.dumps(state, indent=2))

    if "domain" not in state:
        domain = f"claims-poc-review-{session.client('sts').get_caller_identity()['Account'][-6:]}"
        cognito.create_user_pool_domain(UserPoolId=pool_id, Domain=domain)
        state["domain"] = domain
        STATE.write_text(json.dumps(state, indent=2))

    if "group" not in state:
        cognito.create_group(UserPoolId=pool_id, GroupName="claims-reviewers",
                             Description="A2I private work team for claims-poc")
        state["group"] = "claims-reviewers"
        STATE.write_text(json.dumps(state, indent=2))

    if not existing:
        sm.create_workforce(WorkforceName=WORKFORCE,
                            CognitoConfig={"UserPool": pool_id, "ClientId": state["client_id"]}, Tags=[TAG])
    workforce = sm.describe_workforce(WorkforceName=WORKFORCE)["Workforce"]
    portal = f"https://{workforce['SubDomain']}"
    # The app client must accept the worker portal's sign-in callback.
    cognito.update_user_pool_client(
        UserPoolId=pool_id, ClientId=state["client_id"], AllowedOAuthFlows=["code", "implicit"],
        AllowedOAuthScopes=["email", "openid", "profile"], AllowedOAuthFlowsUserPoolClient=True,
        SupportedIdentityProviders=["COGNITO"], CallbackURLs=[f"{portal}/oauth2/idpresponse"],
        LogoutURLs=[f"{portal}/logout"], ExplicitAuthFlows=["ALLOW_USER_SRP_AUTH", "ALLOW_REFRESH_TOKEN_AUTH"])

    if "workteam_arn" not in state:
        team = sm.create_workteam(
            WorkteamName="claims-poc-reviewers", WorkforceName=WORKFORCE,
            Description="Claims v2 reviewers",
            MemberDefinitions=[{"CognitoMemberDefinition": {
                "UserPool": pool_id, "UserGroup": state["group"], "ClientId": state["client_id"]}}],
            Tags=[TAG])
        state["workteam_arn"] = team["WorkteamArn"]
        STATE.write_text(json.dumps(state, indent=2))

    if "user" not in state:
        cognito.admin_create_user(UserPoolId=pool_id, Username=email,
                                  UserAttributes=[{"Name": "email", "Value": email},
                                                  {"Name": "email_verified", "Value": "true"}],
                                  DesiredDeliveryMediums=["EMAIL"])
        cognito.admin_add_user_to_group(UserPoolId=pool_id, Username=email, GroupName=state["group"])
        state["user"] = email
        STATE.write_text(json.dumps(state, indent=2))

    if "ui_arn" not in state:
        ui = sm.create_human_task_ui(
            HumanTaskUiName=f"{STACK}-claim-review",
            UiTemplate={"Content": (ROOT / "v2" / "review" / "worker-template.html").read_text(encoding="utf-8")},
            Tags=[TAG])
        state["ui_arn"] = ui["HumanTaskUiArn"]
        STATE.write_text(json.dumps(state, indent=2))

    if "flow_arn" not in state:
        flow = sm.create_flow_definition(
            FlowDefinitionName=f"{STACK}-claim-review",
            HumanLoopConfig={
                "WorkteamArn": state["workteam_arn"], "HumanTaskUiArn": state["ui_arn"],
                "TaskTitle": "Review an insurance claim",
                "TaskDescription": "Approve, decline or request information, and give a reason.",
                "TaskCount": 1, "TaskAvailabilityLifetimeInSeconds": 7 * 24 * 3600,
                "TaskTimeLimitInSeconds": 3600, "TaskKeywords": ["claims", "review"]},
            OutputConfig={"S3OutputPath": f"s3://{out['ClaimsBucket']}/a2i/", "KmsKeyId": out["DataKeyArn"]},
            RoleArn=out["A2IRoleArn"], Tags=[TAG])
        state["flow_arn"] = flow["FlowDefinitionArn"]
        STATE.write_text(json.dumps(state, indent=2))
    for _ in range(30):
        status = sm.describe_flow_definition(FlowDefinitionName=f"{STACK}-claim-review")["FlowDefinitionStatus"]
        if status == "Active":
            break
        if status == "Failed":
            sys.exit("Flow definition failed")
        time.sleep(5)

    ssm.put_parameter(Name="/claims-poc-v2/flow-definition-arn", Value=state["flow_arn"], Type="String",
                      Overwrite=True)
    ssm.add_tags_to_resource(ResourceType="Parameter", ResourceId="/claims-poc-v2/flow-definition-arn", Tags=[TAG])
    state["portal"] = portal
    STATE.write_text(json.dumps(state, indent=2))
    print(f"Worker portal: {portal}\nInvitation sent to {email} by Cognito. Flow definition: {state['flow_arn']}")


def ignore_missing(fn, *args, **kwargs) -> None:
    try:
        fn(*args, **kwargs)
    except ClientError as exc:
        code = exc.response["Error"]["Code"]
        if code not in ("ResourceNotFound", "ResourceNotFoundException", "ParameterNotFound",
                        "ValidationException", "NotFoundException"):
            raise
        print(f"  skipped: {code}")


def teardown(session: boto3.Session) -> None:
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    sm, cognito, ssm = session.client("sagemaker"), session.client("cognito-idp"), session.client("ssm")
    a2i = session.client("sagemaker-a2i-runtime")
    if state.get("flow_arn"):
        for loop in a2i.list_human_loops(FlowDefinitionArn=state["flow_arn"]).get("HumanLoopSummaries", []):
            if loop["HumanLoopStatus"] == "InProgress":
                ignore_missing(a2i.stop_human_loop, HumanLoopName=loop["HumanLoopName"])
        ignore_missing(sm.delete_flow_definition, FlowDefinitionName=f"{STACK}-claim-review")
    ignore_missing(ssm.delete_parameter, Name="/claims-poc-v2/flow-definition-arn")
    if state.get("ui_arn"):
        for _ in range(24):  # the flow definition must finish deleting first
            try:
                sm.delete_human_task_ui(HumanTaskUiName=f"{STACK}-claim-review")
                break
            except ClientError as exc:
                if exc.response["Error"]["Code"] in ("ResourceNotFound", "ResourceNotFoundException"):
                    break
                time.sleep(5)
    ignore_missing(sm.delete_workteam, WorkteamName="claims-poc-reviewers")
    for _ in range(24):
        try:
            sm.delete_workforce(WorkforceName=WORKFORCE)
            break
        except ClientError as exc:
            if exc.response["Error"]["Code"] in ("ResourceNotFound", "ValidationException") and \
                    not sm.list_workforces().get("Workforces"):
                break
            time.sleep(5)
    if state.get("user_pool_id"):
        if state.get("domain"):
            ignore_missing(cognito.delete_user_pool_domain, UserPoolId=state["user_pool_id"], Domain=state["domain"])
        ignore_missing(cognito.delete_user_pool, UserPoolId=state["user_pool_id"])
    STATE.unlink(missing_ok=True)
    print("A2I resources deleted.")


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup")
    s.add_argument("--email", required=True, help="the reviewer's email address (Cognito sends the invitation)")
    sub.add_parser("teardown")
    args = p.parse_args()
    STATE.parent.mkdir(parents=True, exist_ok=True)
    session = boto3.Session(region_name=os.environ.get("AWS_REGION", "us-east-1"))
    setup(session, args.email) if args.cmd == "setup" else teardown(session)


if __name__ == "__main__":
    main()
