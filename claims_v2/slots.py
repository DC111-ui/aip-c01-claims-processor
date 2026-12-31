"""Decisive-fact slots filled by the extraction agent, and their verification in code.

v1.1 extracted five header fields. On S3 the decisive fact (118 km/h on the tracker extract) was
never extracted, so no later step could see it. In v2 the extraction agent must report a slot for
each decisive fact of the claim type: a status, a value, the document it came from, a verbatim
quote and a confidence. Code then checks that each quote is in the named document.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping

from claims_poc.citations import normalise

DECISIVE_SLOTS: dict[str, dict[str, str]] = {
    "auto": {
        "driver_speed_kmh": "Speed of the insured vehicle at the time of the loss, from any document",
        "road_speed_limit_kmh": "Legal speed limit on that road",
        "vehicle_unattended": "Whether the vehicle was unattended, unlocked, or had keys in it or the engine running",
        "roadworthiness_findings": "Assessor or repairer findings on tyres, brakes or other roadworthiness defects",
        "driver_licence_and_sobriety": "Any statement about the driver's licence, alcohol or drugs",
        "reported_to_insurer_or_tracker": "When the loss was reported to the insurer, SAPS or the tracking company",
    },
    "home": {
        "alarm_status": "Whether the alarm was armed and working when the home was left",
        "forced_entry_evidence": "Evidence of forcible or violent entry, or its absence",
        "damage_first_noticed": "When damage or a leak was first noticed, and how long it had been going on",
        "hours_unoccupied": "How long the home was unoccupied before the loss",
        "surge_protection": "Whether surge protection was fitted to the damaged appliances",
        "item_specified_in_schedule": "Whether a high-value or external item was specified in the policy schedule",
    },
    "travel": {
        "items_and_single_item_values": "Each item claimed and its value",
        "medical_or_injury_facts": "Any injury or medical treatment",
    },
    "other": {},
}

STATUSES = ("found", "not_in_documents", "not_applicable")
MIN_CONFIDENCE = 0.7


@dataclass(frozen=True)
class SlotIssue:
    slot: str
    code: str  # slot_unverified, slot_low_confidence, slot_missing
    message: str


def verify_slots(claim_type: str | None, slots: list[Mapping[str, Any]] | None,
                 documents: Mapping[str, str]) -> list[SlotIssue]:
    """documents maps file name (claim.txt or an attachment name) to its text."""
    issues: list[SlotIssue] = []
    reported = {str(s.get("name")): s for s in slots or []}
    for name in DECISIVE_SLOTS.get(claim_type or "other", {}):
        if name not in reported:
            issues.append(SlotIssue(name, "slot_missing", "The extraction agent did not report this slot"))
    for name, s in reported.items():
        if s.get("status") != "found":
            continue
        doc = str(s.get("source_document") or "")
        quote = str(s.get("source_quote") or "")
        text = documents.get(doc)
        if text is None:
            issues.append(SlotIssue(name, "slot_unverified", f"Source document {doc!r} is not part of this claim"))
        elif not quote or normalise(quote) not in normalise(text):
            issues.append(SlotIssue(name, "slot_unverified", f"Quote is not in {doc}: {quote[:80]!r}"))
        try:
            confidence = float(s.get("confidence", 0))
        except (TypeError, ValueError):
            confidence = 0.0
        if confidence < MIN_CONFIDENCE:
            issues.append(SlotIssue(name, "slot_low_confidence", f"Confidence {confidence:.2f} is below {MIN_CONFIDENCE}"))
    return issues


def issues_as_dicts(issues: list[SlotIssue]) -> list[dict[str, str]]:
    return [asdict(i) for i in issues]
