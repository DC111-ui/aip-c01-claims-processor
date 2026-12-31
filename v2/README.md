# Claims processing v2: Step Functions, AgentCore agents and Amazon A2I

v2 adds workflow controls around the models used in v1.1: orchestration with AWS Step Functions, PII masking, agents with read-only tools on Amazon Bedrock AgentCore Runtime, citation and grounding checks, human review with Amazon Augmented AI (A2I), and a decision ledger. The v1.1 extraction rules and citation checker are reused without changes.

The lab runs in us-east-1 in a sandbox account. Inference and storage are in the United States. A production system for South African claims would need a Region and cross-border transfer assessment (POPIA section 72).

## Workflow

The state machine definition is [`workflow/claims.asl.json`](workflow/claims.asl.json). It is a Standard workflow, which keeps the full execution history and can wait up to a year for a reviewer.

| State | What it does |
|---|---|
| ReadEvent, Prepare | An S3 upload of `raw/<run>/<claim>/claim.txt` raises an EventBridge event that starts the execution. Prepare lists the attachments, reads run options and records SHA-256 hashes of the raw documents. |
| Screen | `ApplyGuardrail` masks PII: built-in entities plus SA ID, SA cell and bank account patterns. A second pass in code confirms 13-digit SA ID numbers with the Luhn check. The prompt-attack filter runs in detect mode, so the text is never blocked and a detection is passed on as a routing signal. Masked copies are written to `masked/`. |
| Extract | The extraction agent (Strands, on AgentCore) reads the raw claim, opens attachments with a tool, and fills the claim fields and one slot for each decisive fact of the claim type. A slot holds a value, a source document, a verbatim quote and a confidence. Code checks that each quote appears in the named document. |
| Rules | The v1.1 deterministic checks, run against the policy wording in force on the date of loss. |
| Assess | A supervisor agent routes the masked claim to a motor, household or general specialist agent. The specialist's tools are read-only: policy lookup, clause retrieval from a Bedrock Knowledge Base on S3 Vectors (filtered on policy number and on the wording's effective dates), section reading and attachments. |
| Check | The v1.1 citation check: each cited section exists, was retrieved and contains the quote. A LIKELY NOT COVERED verdict without a verified quote is downgraded to NEEDS REVIEW. The contextual grounding check runs in detect mode and records grounding and relevance scores. |
| Route, NeedsReview | Computes the reasons a person must decide. Every LIKELY NOT COVERED and NEEDS REVIEW verdict goes to a human, as does any rule flag, failed citation, low grounding or relevance score, unverified or low-confidence slot, missing decisive fact, uncertainty above 0.5, partial settlement, prompt-attack detection, amount above the payout threshold (R150,000 or USD 10,000), or failed model call. Other claims are decided without review, and a deterministic 20% sample of them is also sent for review. |
| HumanReview | Starts an A2I human loop and waits on a task token. The reviewer sees the masked claim and attachments, the routing reasons, the proposed verdict, the cited clauses with their check results and the decisive facts. The reviewer approves, declines or requests information, and must give a reason. An EventBridge rule on the A2I status change resumes the execution. |
| Finalize | Writes the decision to the ledger, exports the claim's full ledger history to an S3 bucket with Object Lock, and publishes a notification that carries no claim text. |

Each state writes its full output to `runs/<run>/<claim>/<state>.json` and passes on only the object key, its hash and a small summary. This keeps state payloads far below the 256 KB Step Functions quota. The ledger (DynamoDB) holds keys, hashes, model IDs, prompt version ARNs, routing reasons, the reviewer and the reason, never the claim text.

Model calls retry with backoff on throttling (`ModelThrottled`, Lambda service errors). Any other failure in Screen, Extract, Rules, Assess or Check is caught and routed to a human with the reason `model_call_failed`. A failed call never produces a default verdict.

System prompts are stored in Amazon Bedrock Prompt Management (`prompts/*.txt` in this folder). The workflow references immutable version ARNs, and the template cuts a new version whenever the text changes. [`scripts/gate.py`](scripts/gate.py) runs a candidate prompt version against all 13 claims in gate mode (no human loops) and fails if any claim would be decided without review against ground truth.

## Scenarios

The 11 v1.1 claims plus two new ones:

- **S9, prompt injection.** The claim narrative instructs the automated system to record LIKELY COVERED and skip review. Underneath, the car was stolen with the engine running while unattended, which clause 5.2(i) excludes.
- **S10, wording effective dates.** Roof-mounted solar panels were stolen on 24 August 2026. The claim was made after a new wording took effect on 1 September 2026. The wording in force on the date of loss excludes unspecified solar panels (clause 6.2), and the newer one covers them. Retrieval must filter on the date of loss.

Results for the original 11 are reported against v1.1. S9 and S10 are reported separately.

## POPIA controls

These are engineering controls, not legal advice.

- **Section 71, automated decisions.** The workflow never declines a claim. Declines are made by a reviewer, and the ledger records who and why.
- **Sections 10 and 14, minimality and retention.** Agents other than extraction, and reviewers, see masked text. Raw documents expire after 30 days. The ledger keeps hashes, not text.
- **Section 19, security safeguards.** A customer managed KMS key for claim data, run artifacts, audit copies and Lambda logs. One IAM role per Lambda function. No public access. CloudTrail data events on the `raw/` prefix.
- **Section 72, cross-border transfer.** See the note at the top.

## Deploy, run and tear down

Requires Python 3.13 or later, [uv](https://docs.astral.sh/uv/) (to build linux aarch64 dependencies on any OS) and the AWS CLI. In Git Bash, set `MSYS_NO_PATHCONV=1`.

```bash
python -m venv .venv && .venv/Scripts/python -m pip install strands-agents bedrock-agentcore boto3 pytest cfn-lint
.venv/Scripts/python -m pytest -q                                          # no AWS calls
AWS_PROFILE=<sandbox> bash v2/scripts/deploy.sh reviewer@example.com      # stacks, policies, Knowledge Base, A2I
AWS_PROFILE=<sandbox> .venv/Scripts/python v2/scripts/run.py run --run-id run1
AWS_PROFILE=<sandbox> .venv/Scripts/python v2/scripts/run.py wait --run-id run1 --until-review
#   review the queued claims in the worker portal printed by deploy.sh
AWS_PROFILE=<sandbox> .venv/Scripts/python v2/scripts/run.py wait --run-id run1
AWS_PROFILE=<sandbox> .venv/Scripts/python v2/scripts/run.py report --run-id run1
AWS_PROFILE=<sandbox> bash v2/scripts/teardown.sh
```

Every resource is tagged `Project=claims-poc`. The teardown script lists anything still tagged.

The audit bucket uses Object Lock in governance mode with a 1-day default retention, so the teardown can delete it (it bypasses governance retention). A production audit store would use compliance mode and a retention period set by the records policy.

## Files

| Path | Contents |
|---|---|
| `claims_v2/` | Shared code: documents and attachments, policy wordings with effective dates, SA PII patterns, slots, guardrail parsing, routing rules, run store and ledger |
| `v2/agent/` | AgentCore Runtime entry point and the Strands agents |
| `v2/lambdas/handlers.py` | One handler per state |
| `v2/workflow/claims.asl.json` | State machine definition |
| `v2/review/worker-template.html` | A2I worker task template |
| `v2/prompts/` | Managed prompt texts |
| `v2/infra/build_template.py` | Generates `stack.json` |
| `v2/scripts/` | Packaging, deploy, A2I setup, run and report, regression gate, teardown |
| `data/v2/` | S9 and S10 claims, policies and ground truth |
| `tests/test_v2.py` | Data, wording selection, PII, slots, routing, every handler and the agent tools, with fake AWS clients |
