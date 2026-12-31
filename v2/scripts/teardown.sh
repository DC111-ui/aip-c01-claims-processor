#!/usr/bin/env bash
# Delete everything the v2 lab created, then list anything still tagged Project=claims-poc.
#   AWS_PROFILE=westerwick-sandbox bash v2/scripts/teardown.sh
set -euo pipefail
STACK="${CLAIMS_V2_STACK:-claims-poc-v2}"
REGION="${AWS_REGION:-us-east-1}"
PY="${PYTHON:-.venv/Scripts/python}"
export AWS_REGION="$REGION"

"$PY" v2/scripts/a2i.py teardown

out() { aws cloudformation describe-stacks --region "$REGION" --stack-name "$1" \
  --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue" --output text 2>/dev/null || true; }

if aws cloudformation describe-stacks --region "$REGION" --stack-name "$STACK" >/dev/null 2>&1; then
  for KEY in ClaimsBucket PolicyBucket TrailBucket; do
    B=$(out "$STACK" "$KEY"); [ -n "$B" ] && [ "$B" != "None" ] && aws s3 rm "s3://$B" --recursive --region "$REGION" --quiet
  done
  # The audit bucket is versioned with Object Lock (governance mode): delete every version, bypassing governance.
  AUDIT=$(out "$STACK" AuditBucket)
  if [ -n "$AUDIT" ] && [ "$AUDIT" != "None" ]; then
    "$PY" - "$AUDIT" <<'PYEOF'
import sys, boto3
b = boto3.resource("s3").Bucket(sys.argv[1])
b.object_versions.delete(BypassGovernanceRetention=True)
print(f"emptied {sys.argv[1]}")
PYEOF
  fi
  # Stop executions still waiting for a reviewer.
  SM=$(out "$STACK" StateMachineArn)
  for E in $(aws stepfunctions list-executions --region "$REGION" --state-machine-arn "$SM" \
      --status-filter RUNNING --query "executions[].executionArn" --output text); do
    aws stepfunctions stop-execution --region "$REGION" --execution-arn "$E" >/dev/null
  done
  aws cloudformation delete-stack --region "$REGION" --stack-name "$STACK"
  aws cloudformation wait stack-delete-complete --region "$REGION" --stack-name "$STACK"
  echo "Stack $STACK deleted."
fi

if aws cloudformation describe-stacks --region "$REGION" --stack-name "$STACK-artifacts" >/dev/null 2>&1; then
  ART=$(out "$STACK-artifacts" ArtifactBucket)
  aws s3 rm "s3://$ART" --recursive --region "$REGION" --quiet
  aws cloudformation delete-stack --region "$REGION" --stack-name "$STACK-artifacts"
  aws cloudformation wait stack-delete-complete --region "$REGION" --stack-name "$STACK-artifacts"
  echo "Stack $STACK-artifacts deleted."
fi

# AgentCore writes its own log groups; delete them too.
for LG in $(aws logs describe-log-groups --region "$REGION" --log-group-name-prefix /aws/bedrock-agentcore/runtimes/claims_agents \
    --query "logGroups[].logGroupName" --output text); do
  aws logs delete-log-group --region "$REGION" --log-group-name "$LG"
done

echo "Still tagged Project=claims-poc (expect none; KMS keys show until their 7-day deletion window ends):"
aws resourcegroupstaggingapi get-resources --region "$REGION" --tag-filters Key=Project,Values=claims-poc \
  --query "ResourceTagMappingList[].ResourceARN" --output text
