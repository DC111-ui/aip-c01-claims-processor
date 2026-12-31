"""Regression gate for a prompt change, run before the workflow references the new prompt.

    python v2/scripts/gate.py --prompt specialist --file new-specialist.txt [--baseline run1]

1. Creates a temporary prompt in Prompt Management with the candidate text and cuts version 1.
2. Runs the 13 claims in gate mode with that version: the full workflow, but no human loops.
3. Fails when any claim would be decided without review against ground truth, or when the agent's
   verdict agreement on the original 11 claims is below the baseline run's.
4. Deletes the temporary prompt. To adopt the text, edit v2/prompts/<name>.txt and redeploy:
   the template cuts a new immutable version, and the ledger records its ARN.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import boto3

ROOT = Path(__file__).resolve().parents[2]
RUN = [sys.executable, str(ROOT / "v2" / "scripts" / "run.py")]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--prompt", choices=("extraction", "supervisor", "specialist"), required=True)
    p.add_argument("--file", required=True, type=Path)
    p.add_argument("--baseline", help="run id whose report sets the bar for verdict agreement")
    args = p.parse_args()
    session = boto3.Session(region_name=os.environ.get("AWS_REGION", "us-east-1"))
    agent = session.client("bedrock-agent")
    run_id = f"gate-{args.prompt}-{int(time.time())}"
    text = args.file.read_text(encoding="utf-8").strip()
    variables = [{"name": "line"}] if "{{line}}" in text else []
    prompt = agent.create_prompt(
        name=run_id, description=f"Candidate {args.prompt} prompt for the regression gate",
        defaultVariant="default", tags={"Project": "claims-poc"},
        variants=[{"name": "default", "templateType": "TEXT",
                   "templateConfiguration": {"text": {"text": text, "inputVariables": variables}}}])
    try:
        version = agent.create_prompt_version(promptIdentifier=prompt["id"])["arn"]
        print(f"candidate {version}")
        subprocess.run(RUN + ["run", "--run-id", run_id, "--mode", "gate", "--prompt", f"{args.prompt}={version}"], check=True)
        subprocess.run(RUN + ["wait", "--run-id", run_id, "--timeout", "2400"], check=True)
        subprocess.run(RUN + ["report", "--run-id", run_id], check=True)
    finally:
        agent.delete_prompt(promptIdentifier=prompt["id"])
    summary = json.loads((ROOT / "results" / "v2" / run_id / "report.json").read_text())["summary"]
    failures = []
    if summary["wrong_automated_decisions"]:
        failures.append(f"{summary['wrong_automated_decisions']} wrong automated decisions")
    if args.baseline:
        base = json.loads((ROOT / "results" / "v2" / args.baseline / "report.json").read_text())["summary"]
        if summary["verdict_agreement_original_11"] < base["verdict_agreement_original_11"]:
            failures.append("verdict agreement fell below the baseline")
    print("GATE FAIL: " + "; ".join(failures) if failures else "GATE PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
