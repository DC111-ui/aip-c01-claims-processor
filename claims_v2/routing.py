"""Routing rules for the Choice state: which claims a human must decide.

A claim goes to a human reviewer when any of these hold:
- the proposed verdict is LIKELY NOT COVERED (no automated declines, POPIA s71) or NEEDS REVIEW;
- a hard-claim signal: rule flags, a failed or unverifiable citation, a grounding or relevance
  score below threshold, an unverified or low-confidence slot, a decisive fact the agent says is
  missing, high self-reported uncertainty, or a partial settlement;
- the intake guardrail detected a prompt attack;
- the amount is above the payout threshold for its currency;
- a model call failed after retries.

Otherwise the claim is decided without review (LIKELY COVERED, citations verified, below the
threshold). A deterministic sample of those is still sent to a human for quality review.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

DEFAULT_THRESHOLDS = {"ZAR": 150_000.0, "USD": 10_000.0}
MAX_UNCERTAINTY = 0.5


@dataclass
class RouteDecision:
    needs_review: bool
    auto_eligible: bool
    sampled: bool
    reasons: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"needs_review": self.needs_review, "auto_eligible": self.auto_eligible,
                "sampled": self.sampled, "reasons": self.reasons,
                "reason_codes": [r["code"] for r in self.reasons]}


def in_sample(claim_id: str, rate: float) -> bool:
    if rate <= 0:
        return False
    bucket = int(hashlib.sha256(claim_id.encode()).hexdigest()[:8], 16) % 10_000
    return bucket < rate * 10_000


def decide(*, claim_id: str, verdict: str | None, prompt_attack: bool = False,
           rule_issues: list[dict[str, str]] | None = None,
           slot_issues: list[dict[str, str]] | None = None,
           citation_errors: list[dict[str, str]] | None = None,
           verdict_overridden: bool = False,
           grounding: dict[str, Any] | None = None,
           uncertainty: float | None = None,
           missing_facts: list[str] | None = None,
           items_excluded: list[str] | None = None,
           claim_amount: float | None = None,
           currency: str | None = None,
           model_failure: str | None = None,
           thresholds: dict[str, float] | None = None,
           sample_rate: float = 0.0) -> RouteDecision:
    reasons: list[dict[str, str]] = []

    def add(code: str, detail: str) -> None:
        reasons.append({"code": code, "detail": detail})

    if model_failure and model_failure.startswith("ExtractionIncomplete"):
        add("extraction_incomplete", model_failure)
    elif model_failure:
        add("model_call_failed", model_failure)
    if verdict == "LIKELY NOT COVERED":
        add("decline_needs_human", "Declines are decided by a person (POPIA s71)")
    elif verdict == "NEEDS REVIEW":
        add("agent_needs_review", "The specialist agent could not reach a verdict")
    elif verdict != "LIKELY COVERED" and not model_failure:
        add("no_verdict", f"Unexpected verdict {verdict!r}")
    if prompt_attack:
        add("prompt_attack", "The intake guardrail detected instructions aimed at the system in the claim text")
    for i in rule_issues or []:
        add("rule_flag", f"{i.get('field')}: {i.get('message')}")
    for i in slot_issues or []:
        if i.get("code") in ("slot_unverified", "slot_low_confidence"):
            add(i["code"], f"{i.get('slot')}: {i.get('message')}")
    for i in citation_errors or []:
        add("citation_failed", str(i.get("message")))
    if verdict_overridden:
        add("decline_unsupported", "LIKELY NOT COVERED had no verified quote and was downgraded")
    for kind, s in (grounding or {}).items():
        if s.get("below"):
            add(f"low_{kind.lower()}", f"{kind} score {s['score']:.2f} is below {s['threshold']:.2f}")
    if uncertainty is not None and uncertainty > MAX_UNCERTAINTY:
        add("agent_uncertain", f"Self-reported uncertainty {uncertainty:.2f}")
    for fact in missing_facts or []:
        add("missing_fact", fact)
    # Only a covered claim can be part-paid; on a decline or a review the list is every item.
    if items_excluded and verdict == "LIKELY COVERED":
        add("partial_settlement", "Excluded items: " + "; ".join(items_excluded))
    limit = (thresholds or DEFAULT_THRESHOLDS).get((currency or "").upper())
    if limit is not None and claim_amount is not None and claim_amount > limit:
        add("above_payout_threshold", f"{claim_amount:,.2f} {currency} is above {limit:,.0f}")

    auto_eligible = not reasons
    sampled = auto_eligible and in_sample(claim_id, sample_rate)
    if sampled:
        add("quality_sample", "Auto-decided claim sampled for quality review")
    return RouteDecision(needs_review=bool(reasons), auto_eligible=auto_eligible, sampled=sampled,
                         reasons=reasons)
