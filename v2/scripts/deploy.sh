#!/usr/bin/env bash
# Deploy the v2 lab: code zips, the artifacts bucket, the main stack (with the review page), then policies.
#   AWS_PROFILE=westerwick-sandbox bash v2/scripts/deploy.sh reviewer@example.com
# Run from the repo root in Git Bash with MSYS_NO_PATHCONV=1.
set -euo pipefail
EMAIL="${1:?reviewer email address}"
STACK="${CLAIMS_V2_STACK:-claims-poc-v2}"
REGION="${AWS_REGION:-us-east-1}"
PY="${PYTHON:-.venv/Scripts/python}"
export AWS_REGION="$REGION"

aws sts get-caller-identity --query Account --output text
"$PY" v2/infra/build_template.py
"$PY" v2/scripts/package.py

aws cloudformation deploy --region "$REGION" --stack-name "$STACK-artifacts" \
  --template-file v2/infra/artifacts.yaml --tags Project=claims-poc
ART=$(aws cloudformation describe-stacks --region "$REGION" --stack-name "$STACK-artifacts" \
  --query "Stacks[0].Outputs[?OutputKey=='ArtifactBucket'].OutputValue" --output text)
LAMBDA_ZIP=$(ls v2/build/lambda-*.zip); AGENT_ZIP=$(ls v2/build/agent-*.zip)
aws s3 cp "$LAMBDA_ZIP" "s3://$ART/$(basename "$LAMBDA_ZIP")" --region "$REGION"
aws s3 cp "$AGENT_ZIP" "s3://$ART/$(basename "$AGENT_ZIP")" --region "$REGION"

aws cloudformation deploy --region "$REGION" --stack-name "$STACK" \
  --template-file v2/infra/stack.json --s3-bucket "$ART" --s3-prefix templates --capabilities CAPABILITY_IAM --tags Project=claims-poc \
  --parameter-overrides ArtifactBucket="$ART" LambdaCodeKey="$(basename "$LAMBDA_ZIP")" \
    AgentCodeKey="$(basename "$AGENT_ZIP")" ReviewerEmail="$EMAIL" ${EXTRA_PARAMS:-}

"$PY" v2/scripts/run.py policies
echo "Review page: $(aws cloudformation describe-stacks --region "$REGION" --stack-name "$STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='ReviewPageUrl'].OutputValue" --output text)"
echo "Cognito emails the reviewer a temporary password."
