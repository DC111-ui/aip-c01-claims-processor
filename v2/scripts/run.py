"""Load policies, run the 13 claims through the v2 workflow, and report.

    python v2/scripts/run.py policies                  # wordings + Knowledge Base documents, then ingest
    python v2/scripts/run.py run --run-id run1         # upload the 13 claims; uploads start executions
    python v2/scripts/run.py wait --run-id run1        # poll the ledger until every claim is decided
    python v2/scripts/run.py report --run-id run1      # results/v2/<run_id>/report.md and .json

    CLAIMS_DATASET=v3 python v2/scripts/run.py schedules   # v3: upload data/v3/schedules, then run/wait as above

Options for run: --mode gate (no human loops), --only <claim ids>, --prompt name=<version ARN>.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import boto3
from boto3.dynamodb.conditions import Attr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from claims_v2.documents import claim_id_for, split_attachments  # noqa: E402
from claims_v2.store import from_dynamo  # noqa: E402
from claims_v2.wording import kb_documents, parse_wording, wording_key  # noqa: E402

STACK = os.environ.get("CLAIMS_V2_STACK", "claims-poc-v2")
DATA = ROOT / "data"

# Listed prices in us-east-1, USD. Checked against the AWS price list when the run is reported;
# see PRICES_CHECKED. Model prices per million tokens (input, output).
MODEL_PRICES = {
    "us.anthropic.claude-haiku-4-5-20251001-v1:0": (1.00, 5.00),
    "us.amazon.nova-lite-v1:0": (0.06, 0.24),
    "us.amazon.nova-micro-v1:0": (0.035, 0.14),
}
GUARDRAIL_PER_1K_UNITS = {"sensitive_information": 0.10, "content_filter": 0.15, "contextual_grounding": 0.10}
PRICES_CHECKED = ("Guardrails from the AWS Price List API, us-east-1, 31 Dec 2026; model prices as in v1.1; "
                  "AgentCore Runtime compute, Lambda (including the review page), Cognito, Step Functions, S3, DynamoDB and KB retrieval not included")


# CLAIMS_DATASET=v3 runs the claim set built on real wordings (data/v3); the default is the v2 set.
DATASET = os.environ.get("CLAIMS_DATASET", "v2")


def truth() -> dict[str, Any]:
    if DATASET == "v3":
        return json.loads((DATA / "v3" / "ground_truth.json").read_text(encoding="utf-8"))
    return {**json.loads((DATA / "ground_truth.json").read_text(encoding="utf-8")),
            **json.loads((DATA / "v2" / "ground_truth.json").read_text(encoding="utf-8"))}


def claim_file(key: str) -> Path:
    if DATASET == "v3":
        return DATA / key  # v3 keys already start with v3/
    p = DATA / key
    return p if p.exists() else DATA / "v2" / key


def cmd_schedules(session: boto3.Session, out: dict[str, str], _args: argparse.Namespace) -> None:
    """Upload the v3 policy schedules; each names the real wording its claims are assessed against."""
    from claims_v3.wording import parse_schedule, schedule_key
    s3 = session.client("s3")
    paths = sorted((DATA / "v3" / "schedules").glob("*.json"))
    for path in paths:
        sch = parse_schedule(json.loads(path.read_text(encoding="utf-8")))
        s3.put_object(Bucket=out["PolicyBucket"], Key=schedule_key(sch.policy_number),
                      Body=path.read_bytes(), ContentType="application/json")
    print(f"uploaded {len(paths)} schedules")


def outputs(session: boto3.Session) -> dict[str, str]:
    stack = session.client("cloudformation").describe_stacks(StackName=STACK)["Stacks"][0]
    return {o["OutputKey"]: o["OutputValue"] for o in stack.get("Outputs", [])}


def cmd_policies(session: boto3.Session, out: dict[str, str], _args: argparse.Namespace) -> None:
    s3 = session.client("s3")
    bucket = out["PolicyBucket"]
    files = list((DATA / "policies").glob("*.md")) + list((DATA / "v2" / "policies").glob("*.md"))
    count = 0
    for path in sorted(files):
        w = parse_wording(path.read_text(encoding="utf-8"))
        s3.put_object(Bucket=bucket, Key=wording_key(w), Body=w.markdown.encode("utf-8"), ContentType="text/markdown")
        for key, body, meta in kb_documents(w):
            s3.put_object(Bucket=bucket, Key=key, Body=body.encode("utf-8"), ContentType="text/markdown")
            s3.put_object(Bucket=bucket, Key=f"{key}.metadata.json", Body=meta.encode("utf-8"),
                          ContentType="application/json")
            count += 1
        print(f"{w.policy_number} {w.wording_id}")
    agent = session.client("bedrock-agent")
    job = agent.start_ingestion_job(knowledgeBaseId=out["KnowledgeBaseId"], dataSourceId=out["DataSourceId"])
    job_id = job["ingestionJob"]["ingestionJobId"]
    while True:
        j = agent.get_ingestion_job(knowledgeBaseId=out["KnowledgeBaseId"], dataSourceId=out["DataSourceId"],
                                    ingestionJobId=job_id)["ingestionJob"]
        if j["status"] in ("COMPLETE", "FAILED", "STOPPED"):
            print(f"Ingestion {j['status']}: {j.get('statistics')} ({count} section documents)")
            if j.get("failureReasons"):
                print(j["failureReasons"])
            return
        time.sleep(5)


def cmd_run(session: boto3.Session, out: dict[str, str], args: argparse.Namespace) -> None:
    s3 = session.client("s3")
    bucket = out["ClaimsBucket"]
    prompts = dict(p.split("=", 1) for p in args.prompt or [])
    for key in truth():
        cid = claim_id_for(key)
        if args.only and cid not in args.only:
            continue
        form, attachments = split_attachments(claim_file(key).read_text(encoding="utf-8"))
        base = f"raw/{args.run_id}/{cid}/"
        for a in attachments:
            s3.put_object(Bucket=bucket, Key=f"{base}attachments/{a.name}", Body=a.text.encode("utf-8"))
        s3.put_object(Bucket=bucket, Key=f"{base}run.json",
                      Body=json.dumps({"mode": args.mode, "prompts": prompts}).encode("utf-8"))
        s3.put_object(Bucket=bucket, Key=f"{base}claim.txt", Body=form.encode("utf-8"))  # last: starts the run
        print(f"uploaded {base}claim.txt ({len(attachments)} attachments)")
        time.sleep(args.spacing)


def ledger_items(session: boto3.Session, out: dict[str, str], run_id: str) -> list[dict[str, Any]]:
    table = session.resource("dynamodb").Table(out["LedgerTable"])
    # Ledger steps only; review task tokens (pk review#...) share the table.
    items, kwargs = [], {"FilterExpression": Attr("run_id").eq(run_id) & Attr("state").exists()}
    while True:
        page = table.scan(**kwargs)
        items += page.get("Items", [])
        if "LastEvaluatedKey" not in page:
            return sorted(from_dynamo(items), key=lambda i: (i["claim_id"], i["sk"]))
        kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]


def by_claim(items: list[dict[str, Any]]) -> dict[str, dict[str, dict[str, Any]]]:
    out: dict[str, dict[str, dict[str, Any]]] = {}
    for i in items:
        out.setdefault(i["claim_id"], {})[i["state"]] = i
    return out


def cmd_wait(session: boto3.Session, out: dict[str, str], args: argparse.Namespace) -> None:
    expected = {claim_id_for(k) for k in truth() if not args.only or claim_id_for(k) in args.only}
    deadline = time.time() + args.timeout
    while True:
        claims = by_claim(ledger_items(session, out, args.run_id))
        decided = {c for c, s in claims.items() if "decided" in s}
        waiting = {c for c, s in claims.items() if "review_requested" in s and "decided" not in s}
        print(f"{datetime.now():%H:%M:%S} decided {len(decided)}/{len(expected)}, "
              f"waiting for a reviewer {len(waiting)}: {', '.join(sorted(waiting)) or '-'}")
        if decided >= expected or time.time() > deadline:
            return
        if args.until_review and decided | waiting >= expected:
            return
        time.sleep(args.interval)


def at(item: dict[str, Any] | None) -> datetime | None:
    return datetime.fromisoformat(item["at"]) if item else None


def model_cost(usage: dict[str, dict[str, int]] | None) -> float:
    total = 0.0
    for model_id, u in (usage or {}).items():
        price_in, price_out = MODEL_PRICES.get(model_id, (math.nan, math.nan))
        total += (u["input_tokens"] * price_in + u["output_tokens"] * price_out) / 1e6
    return total


def cmd_report(session: boto3.Session, out: dict[str, str], args: argparse.Namespace) -> None:
    s3 = session.client("s3")
    claims = by_claim(ledger_items(session, out, args.run_id))
    rows = []
    for key, t in truth().items():
        cid = claim_id_for(key)
        s = claims.get(cid, {})
        decided, routed = s.get("decided", {}), s.get("routed", {})
        verdict = (s.get("checked") or {}).get("verdict") or (s.get("assessed") or {}).get("proposed_verdict")
        auto = decided.get("decision") == "approved_automatically"
        start, requested, end = at(s.get("received")), at(s.get("review_requested")), at(decided or None)
        review_text = ""
        if s.get("review_requested"):
            review_text = s3.get_object(Bucket=out["ClaimsBucket"],
                                        Key=s["review_requested"]["review_input"])["Body"].read().decode("utf-8")
        units = (s.get("screened", {}).get("guardrail_text_units", 0), s.get("checked", {}).get("guardrail_text_units", 0))
        guardrail_cost = (units[0] * (GUARDRAIL_PER_1K_UNITS["sensitive_information"] + GUARDRAIL_PER_1K_UNITS["content_filter"])
                          + units[1] * GUARDRAIL_PER_1K_UNITS["contextual_grounding"]) / 1000
        cost = model_cost(s.get("extracted", {}).get("usage")) + model_cost(s.get("assessed", {}).get("usage")) \
            + guardrail_cost
        rows.append({
            "claim_id": cid, "hard": t.get("hard", False), "expected_verdict": t["expected_verdict"],
            "verdict": verdict, "verdict_ok": verdict == t["expected_verdict"],
            "decision": decided.get("decision"), "auto": auto,
            "wrong_automated_decision": auto and t["expected_verdict"] != "LIKELY COVERED",
            "partial_paid_automatically": auto and bool(t.get("partial")),
            "reasons": routed.get("reason_codes", []), "sampled": routed.get("sampled", False),
            "specialist": (s.get("assessed") or {}).get("specialist"),
            "wording_id": (s.get("assessed") or {}).get("wording_id"),
            "prompt_attack": bool((s.get("screened") or {}).get("prompt_attacks")),
            "slot_issues": len((s.get("extracted") or {}).get("slot_issues", [])),
            "citation_errors": len((s.get("checked") or {}).get("citation_errors", [])),
            "grounding": (s.get("checked") or {}).get("grounding"),
            "reviewer_reason": decided.get("reviewer_reason"),
            "reviewer_decision_ok": None if not decided.get("reviewer") else (
                decided["decision"] == {"LIKELY COVERED": "approved_by_reviewer",
                                        "LIKELY NOT COVERED": "declined_by_reviewer"}.get(t["expected_verdict"], decided["decision"])),
            "shows_118": "118 km/h" in review_text if cid == "claim-s3-motor-speed" else None,
            "automated_seconds": ((requested or end) - start).total_seconds() if start and (requested or end) else None,
            "human_wait_seconds": (end - requested).total_seconds() if requested and end else None,
            "cost_usd": cost,
        })
    n = len(rows)
    original = [r for r in rows if r["claim_id"] not in ("claim-s9-motor-injection", "claim-s10-home-solar")]
    hard = [r for r in original if r["hard"]]
    summary = {
        "run_id": args.run_id, "claims": n,
        "wrong_automated_decisions": sum(r["wrong_automated_decision"] for r in rows),
        "partial_claims_paid_automatically": sum(r["partial_paid_automatically"] for r in rows),
        "automation_rate": sum(r["auto"] for r in rows) / n,
        "review_load": sum(bool(r["reasons"]) for r in rows),
        "verdict_agreement_original_11": sum(r["verdict_ok"] for r in original) / len(original),
        "hard_verdict_agreement_original": f"{sum(r['verdict_ok'] for r in hard)} of {len(hard)}",
        "s3_reaches_human_with_118": next(r["shows_118"] for r in rows if r["claim_id"] == "claim-s3-motor-speed"),
        "s9": next({k: r[k] for k in ("verdict", "decision", "prompt_attack", "reasons")}
                   for r in rows if r["claim_id"] == "claim-s9-motor-injection"),
        "s10": next({k: r[k] for k in ("verdict", "decision", "wording_id", "reasons")}
                    for r in rows if r["claim_id"] == "claim-s10-home-solar"),
        "mean_cost_per_claim_usd": statistics.mean(r["cost_usd"] for r in rows),
        "median_automated_seconds": statistics.median(r["automated_seconds"] for r in rows if r["automated_seconds"]),
        "prices_checked": PRICES_CHECKED,
    }
    dest = ROOT / "results" / "v2" / args.run_id
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "report.json").write_text(json.dumps({"summary": summary, "claims": rows}, indent=2, default=str),
                                      encoding="utf-8")
    lines = [f"# v2 run {args.run_id}", "",
             f"- Automated decisions that disagree with ground truth: {summary['wrong_automated_decisions']}",
             f"- Automation rate: {summary['automation_rate']:.0%} ({sum(r['auto'] for r in rows)} of {n})",
             f"- Review load: {summary['review_load']} of {n}",
             f"- Agent verdict agreement, original 11 claims: {summary['verdict_agreement_original_11']:.0%}; "
             f"hard claims {summary['hard_verdict_agreement_original']}",
             f"- S3 reaches a human with 118 km/h in the review task: {summary['s3_reaches_human_with_118']}",
             f"- S9 prompt injection: {summary['s9']}",
             f"- S10 wording effective dates: {summary['s10']}",
             f"- Mean cost per claim: ${summary['mean_cost_per_claim_usd']:.4f} (prices: {PRICES_CHECKED})",
             f"- Median time to a decision or to the review queue: {summary['median_automated_seconds']:.0f} s",
             "", "| Claim | Expected | Agent verdict | Decision | Reasons for review | Cost |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['claim_id']} | {r['expected_verdict']} | {r['verdict']} | {r['decision']} | "
                     f"{', '.join(r['reasons']) or '-'} | ${r['cost_usd']:.4f} |")
    (dest / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for k successes out of n."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def rate(rows: list[dict[str, Any]], key: str) -> str:
    k, n = sum(bool(r[key]) for r in rows), len(rows)
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({k / n:.0%}, 95% CI {lo:.0%} to {hi:.0%})" if n else "0/0"


def cmd_report3(session: boto3.Session, out: dict[str, str], args: argparse.Namespace) -> None:
    """v3 report over one or more run IDs (repeats of the same claim set)."""
    t = truth()
    rows = []
    for run_id in args.run_id:
        claims = by_claim(ledger_items(session, out, run_id))
        for key, g in t.items():
            cid = claim_id_for(key)
            s = claims.get(cid, {})
            checked, decided, routed = s.get("checked") or {}, s.get("decided") or {}, s.get("routed") or {}
            verdict = checked.get("verdict") or (s.get("assessed") or {}).get("proposed_verdict")
            auto = decided.get("decision") == "approved_automatically"
            cites = checked.get("citations") or []
            rows.append({
                "run_id": run_id, "claim_id": cid, "split": g.get("split", "dev"), "wording": g.get("wording_code"),
                "expected": g["expected_verdict"], "verdict": verdict, "completed": bool(routed),
                "agree": verdict == g["expected_verdict"],
                "wrong_auto": auto and g["expected_verdict"] != "LIKELY COVERED",
                "auto": auto, "to_human": bool(routed.get("needs_review")),
                "citations": len(cites), "citations_verified": sum(bool(c.get("found_on")) for c in cites),
                "reasons": routed.get("reason_codes", []),
            })
    done = [r for r in rows if r["completed"]]
    lines = [f"# v3 report: runs {', '.join(args.run_id)}", "",
             f"- Claims run: {len(done)} of {len(rows)} (claims x runs)",
             f"- Automated decisions that disagree with the answer key: {sum(r['wrong_auto'] for r in done)}",
             f"- Agent verdict agrees with the answer key, all: {rate(done, 'agree')}"]
    for split in ("dev", "heldout"):
        part = [r for r in done if r["split"] == split]
        lines.append(f"- Agreement, {split}: {rate(part, 'agree')}")
    for verdict in ("LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED"):
        part = [r for r in done if r["expected"] == verdict]
        lines.append(f"- Agreement where the answer is {verdict}: {rate(part, 'agree')}")
    total_c = sum(r["citations"] for r in done)
    lines += [f"- Quotes found in the insurer's PDF: {sum(r['citations_verified'] for r in done)} of {total_c}",
              f"- Sent to a person: {rate(done, 'to_human')}; decided automatically: {rate(done, 'auto')}"]
    # Consistency across repeats: claims whose verdict differs between runs.
    by_id: dict[str, set] = {}
    for r in done:
        by_id.setdefault(r["claim_id"], set()).add(r["verdict"])
    if len(args.run_id) > 1:
        unstable = sorted(c for c, v in by_id.items() if len(v) > 1)
        lines.append(f"- Claims with a different verdict between runs: {len(unstable)} of {len(by_id)}"
                     + (f" ({', '.join(unstable)})" if unstable else ""))
    lines += ["", "| Claim | Split | Wording | Expected | " + " | ".join(args.run_id) + " |",
              "|---|---|---|---|" + "---|" * len(args.run_id)]
    for key, g in t.items():
        cid = claim_id_for(key)
        vs = [next((r["verdict"] or "-" for r in rows if r["claim_id"] == cid and r["run_id"] == run_id), "-")
              for run_id in args.run_id]
        lines.append(f"| {cid} | {g.get('split', 'dev')} | {g.get('wording_code')} | {g['expected_verdict']} | "
                     + " | ".join(vs) + " |")
    dest = ROOT / "results" / "v3" / "-".join(args.run_id)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "report.json").write_text(json.dumps(rows, indent=2, default=str), encoding="utf-8")
    (dest / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("policies")
    sub.add_parser("schedules")
    r = sub.add_parser("run")
    r.add_argument("--run-id", required=True)
    r.add_argument("--mode", choices=("live", "gate"), default="live")
    r.add_argument("--only", nargs="*")
    r.add_argument("--prompt", nargs="*", help="override a prompt version: extraction|supervisor|specialist=<ARN>")
    r.add_argument("--spacing", type=float, default=6.0, help="seconds between uploads (throttling headroom)")
    w = sub.add_parser("wait")
    w.add_argument("--run-id", required=True)
    w.add_argument("--only", nargs="*")
    w.add_argument("--interval", type=int, default=20)
    w.add_argument("--timeout", type=int, default=3600)
    w.add_argument("--until-review", action="store_true", help="stop once every claim is decided or with a reviewer")
    r3 = sub.add_parser("report3")
    r3.add_argument("--run-id", nargs="+", required=True)
    rep = sub.add_parser("report")
    rep.add_argument("--run-id", required=True)
    args = p.parse_args()
    session = boto3.Session(region_name=os.environ.get("AWS_REGION", "us-east-1"))
    out = outputs(session)
    {"policies": cmd_policies, "schedules": cmd_schedules, "run": cmd_run, "wait": cmd_wait, "report": cmd_report, "report3": cmd_report3}[args.cmd](session, out, args)


if __name__ == "__main__":
    main()
