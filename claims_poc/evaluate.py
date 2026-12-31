"""Model comparison (Step 4): run every sample claim through every model and score the results.

Metrics per model:
- field accuracy: extracted fields compared with hand-labelled ground truth
- verdict agreement: the briefing's coverage verdict compared with the expected verdict, overall
  and on the "hard" claims (claims that pass every rule check but still need judgment)
- rule flags: which fields the deterministic checks flagged, scored by exact match, with
  precision and recall micro-averaged over all claims. The rules are deterministic, so these
  mostly measure extraction correctness.
- citations: how many briefings cite only clauses that exist, were retrieved and contain the quote
- latency, tokens and cost, all reported by the Converse API itself
- cost range: cost per claim at escalation rates from 0% to 100%, from measured endpoints
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any

SCORED_FIELDS = ("claimant_name", "policy_number", "incident_date", "claim_amount", "claim_type")
ESCALATION_RATES = (0.0, 0.1, 0.25, 0.5, 0.75, 1.0)


def field_matches(name: str, expected: Any, actual: Any) -> bool:
    if actual is None:
        return False
    if name == "claim_amount":
        try:
            return abs(float(actual) - float(expected)) < 0.01
        except (TypeError, ValueError):
            return False
    return str(actual).strip().casefold() == str(expected).strip().casefold()


def score_result(result: dict[str, Any], truth: dict[str, Any]) -> dict[str, Any]:
    fields = result.get("fields") or {}
    matches = {f: field_matches(f, truth["fields"][f], fields.get(f)) for f in SCORED_FIELDS}
    flagged = {i["field"] for i in result.get("extraction_issues", [])}
    expected = set(truth.get("expected_flags", []))
    citation_errors = [i for i in result.get("citation_issues", []) if i.get("severity") == "error"]
    retrieved = {s["heading"] for s in result.get("retrieved_sections", [])}
    required = set(truth.get("required_sections", []))
    return {
        "field_accuracy": sum(matches.values()) / len(matches),
        "field_misses": [f for f, ok in matches.items() if not ok],
        "verdict_ok": result.get("verdict") == truth["expected_verdict"],
        # Exact match: a flag on a field the truth does not expect is a false positive, not a pass.
        "flags_ok": flagged == expected,
        "flag_tp": len(flagged & expected),
        "flag_fp": len(flagged - expected),
        "flag_fn": len(expected - flagged),
        "hard": bool(truth.get("hard", False)),
        "citations_ok": not citation_errors,
        "fabricated_citations": len(citation_errors),
        "retrieval_ok": required <= retrieved,
    }


def _ratio(num: int, den: int) -> float | None:
    return num / den if den else None


def summarise(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_model: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_model.setdefault(row["model"], []).append(row)
    table = []
    for model, items in by_model.items():
        n = len(items)
        scores = [r["score"] for r in items]
        tp, fp, fn = (sum(s[k] for s in scores) for k in ("flag_tp", "flag_fp", "flag_fn"))
        hard = [s for s in scores if s["hard"]]
        cost_per_claim = statistics.mean(r["cost_usd"] for r in items)
        table.append({
            "model": model,
            "claims": n,
            "field_accuracy": statistics.mean(s["field_accuracy"] for s in scores),
            "verdict_agreement": sum(s["verdict_ok"] for s in scores) / n,
            "hard_claims": len(hard),
            "hard_verdict_agreement": _ratio(sum(s["verdict_ok"] for s in hard), len(hard)),
            "flags_exact": sum(s["flags_ok"] for s in scores) / n,
            "flag_precision": _ratio(tp, tp + fp),
            "flag_recall": _ratio(tp, tp + fn),
            "citations_valid": sum(s["citations_ok"] for s in scores) / n,
            "summary_checks_passed": sum(not any(i["severity"] == "error" for i in r["summary_issues"])
                                         for r in items) / n,
            "escalation_rate": sum(bool(r.get("escalated")) for r in items) / n,
            "mean_latency_ms": round(statistics.mean(r["latency_ms"] for r in items)),
            "mean_tokens": round(statistics.mean(r["input_tokens"] + r["output_tokens"] for r in items)),
            "cost_per_claim_usd": cost_per_claim,
            "cost_per_10k_claims_usd": cost_per_claim * 10_000,
        })
    return sorted(table, key=lambda t: (-t["verdict_agreement"], -t["field_accuracy"], t["cost_per_claim_usd"]))


def cost_band(rows: list[dict[str, Any]], cheap: str, escalate_to: str,
              rates: tuple[float, ...] = ESCALATION_RATES) -> dict[str, Any] | None:
    """Cost per claim of a cheap -> strong cascade at each escalation rate.

    Both ends are measured, not assumed: 0% is the cheap model run alone on every claim, and 100%
    is the cascade with every claim forced to the strong model. Points in between are linear in
    the escalation rate, because each claim costs either one end or the other.
    """
    def mean_cost(label: str) -> float | None:
        costs = [r["cost_usd"] for r in rows if r["model"] == label]
        return statistics.mean(costs) if costs else None

    low = mean_cost(cheap)
    high = mean_cost(f"{cheap} -> {escalate_to} (all)")
    reference = mean_cost(escalate_to)
    if low is None or high is None:
        return None
    cascade = [r for r in rows if r["model"] == f"{cheap} -> {escalate_to}"]
    points = []
    for p in rates:
        cost = low + p * (high - low)
        points.append({
            "escalation_rate": p,
            "cost_per_claim_usd": cost,
            "cost_per_10k_claims_usd": cost * 10_000,
            "saving_vs_strong_only": None if not reference else 1 - cost / reference,
        })
    return {
        "cheap": cheap,
        "escalate_to": escalate_to,
        "measured_0pct_usd": low,
        "measured_100pct_usd": high,
        "strong_only_usd": reference,
        "observed_escalation_rate": _ratio(sum(bool(r.get("escalated")) for r in cascade), len(cascade)),
        "points": points,
    }


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.0%}"


def write_report(rows: list[dict[str, Any]], out_dir: Path,
                 bands: list[dict[str, Any]] | None = None) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    table = summarise(rows)
    bands = [b for b in (bands or []) if b]
    (out_dir / "comparison.json").write_text(
        json.dumps({"summary": table, "cost_bands": bands, "runs": rows}, indent=2), encoding="utf-8")

    lines = [
        "# Model comparison",
        "",
        "| Model | Field accuracy | Verdict agreement | Hard-claim verdicts | Flags exact | Flag precision | "
        "Flag recall | Citations valid | Escalated | Mean latency | Cost / claim | Cost / 10k claims |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for t in table:
        hard = "n/a" if not t["hard_claims"] else f"{_pct(t['hard_verdict_agreement'])} of {t['hard_claims']}"
        lines.append(
            f"| {t['model']} | {t['field_accuracy']:.0%} | {t['verdict_agreement']:.0%} | {hard} | "
            f"{t['flags_exact']:.0%} | {_pct(t['flag_precision'])} | {_pct(t['flag_recall'])} | "
            f"{t['citations_valid']:.0%} | {t['escalation_rate']:.0%} | {t['mean_latency_ms']:,} ms | "
            f"${t['cost_per_claim_usd']:.5f} | ${t['cost_per_10k_claims_usd']:.2f} |"
        )
    for b in bands:
        lines += ["", f"## Cost range: {b['cheap']} escalating to {b['escalate_to']}", "",
                  "Both ends are measured on every claim. Observed escalation rate in the cascade: "
                  f"{_pct(b['observed_escalation_rate'])}.", "",
                  "| Escalation rate | Cost / claim | Cost / 10k claims | Saving vs strong model only |",
                  "|---|---|---|---|"]
        for p in b["points"]:
            lines.append(f"| {p['escalation_rate']:.0%} | ${p['cost_per_claim_usd']:.5f} | "
                         f"${p['cost_per_10k_claims_usd']:.2f} | {_pct(p['saving_vs_strong_only'])} |")
    lines += ["", "## Per-claim results", ""]
    for r in rows:
        s = r["score"]
        misses = ", ".join(s["field_misses"]) or "none"
        lines.append(f"### {r['model']} - `{r['document_key']}`")
        lines.append("")
        escalation = f"; escalated ({r['escalation_reason']})" if r.get("escalated") else ""
        override = "; verdict downgraded by the guard" if r.get("verdict_overridden") else ""
        lines.append(f"- Field misses: {misses}; verdict: {r['verdict']} "
                     f"({'matches' if s['verdict_ok'] else 'differs from'} expected){escalation}{override}; "
                     f"guardrail: {r['guardrail_action']} {r['pii_masked'] or ''}")
        issues = r["extraction_issues"] + r.get("citation_issues", []) + r["summary_issues"]
        if issues:
            lines.append("- Validation: " + "; ".join(f"[{i['severity']}] {i['field']}: {i['message']}" for i in issues))
        lines += ["", "> " + r["summary"].replace("\n", "\n> "), ""]
    path = out_dir / "comparison.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
