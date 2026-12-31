"""Policy wordings with effective dates.

A policy can have more than one wording over its life: an insurer changes the wording mid-term
and the version in force on the date of loss decides the claim (scenario S10). Each wording file
is a v1.1 policy document with two optional header lines:

    Wording: HC-2025-09
    Wording Effective: 2025-09-01 to 2026-08-31

Without them the wording is "base" and is treated as in force on every date. The coverage period
check stays in the rules step, as in v1.1.

In AWS the wordings are stored at wordings/<policy_number>/<wording_id>.md, and each section is
also written as one Knowledge Base document with metadata for filtering:
policy_number, wording_id, heading, effective_from and effective_to (as YYYYMMDD numbers).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date

from claims_poc.citations import SCHEDULE_HEADING
from claims_poc.rag import PolicyRecord, parse_policy, schedule_text

OPEN_START = date(2000, 1, 1)
OPEN_END = date(2099, 12, 31)

_WORDING_ID = re.compile(r"^Wording:\s*(\S+)\s*$", re.MULTILINE)
_EFFECTIVE = re.compile(r"^Wording Effective:\s*(\d{4}-\d{2}-\d{2})\s+to\s+(\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Wording:
    wording_id: str
    effective_from: date
    effective_to: date
    record: PolicyRecord
    sections: tuple[tuple[str, str], ...]
    schedule: str
    markdown: str

    @property
    def policy_number(self) -> str:
        return self.record.policy_number

    def in_force(self, on: date) -> bool:
        return self.effective_from <= on <= self.effective_to

    def section_map(self) -> dict[str, str]:
        """Heading -> text for the citation check, with the schedule header lines as their own
        citable section and folded into an SA "Schedule" section (same rule as v1.1)."""
        sections = dict(self.sections)
        if self.schedule:
            sections[SCHEDULE_HEADING] = self.schedule
            if "Schedule" in sections:
                sections["Schedule"] = f"{self.schedule}\n{sections['Schedule']}"
        return sections


def parse_wording(markdown: str) -> Wording:
    record, sections = parse_policy(markdown)
    wid = _WORDING_ID.search(markdown)
    eff = _EFFECTIVE.search(markdown)
    start, end = (date.fromisoformat(eff.group(1)), date.fromisoformat(eff.group(2))) if eff \
        else (OPEN_START, OPEN_END)
    if start > end:
        raise ValueError(f"{record.policy_number}: wording effective dates are reversed")
    return Wording(
        wording_id=wid.group(1) if wid else "base",
        effective_from=start,
        effective_to=end,
        record=record,
        sections=tuple(sections),
        schedule=schedule_text(markdown),
        markdown=markdown,
    )


class WordingNotFound(LookupError):
    pass


def select_in_force(wordings: list[Wording], on: date | None) -> Wording:
    """The one wording in force on the date of loss. Overlaps or gaps are data errors."""
    if not wordings:
        raise WordingNotFound("No wording for this policy")
    if on is None:
        if len(wordings) == 1:
            return wordings[0]
        raise WordingNotFound("The date of loss is needed to choose between wordings")
    matches = [w for w in wordings if w.in_force(on)]
    if len(matches) != 1:
        ids = ", ".join(w.wording_id for w in matches) or "none"
        raise WordingNotFound(f"{len(matches)} wordings in force on {on} ({ids})")
    return matches[0]


def yyyymmdd(d: date) -> int:
    return d.year * 10_000 + d.month * 100 + d.day


def wording_key(w: Wording) -> str:
    return f"wordings/{w.policy_number}/{w.wording_id}.md"


def kb_documents(w: Wording) -> list[tuple[str, str, str]]:
    """(key, body, metadata json) for each section: one Knowledge Base document per section, so
    the data source uses no chunking and a clause is never split across chunks."""
    docs = []
    sections = [(SCHEDULE_HEADING, w.schedule)] + list(w.sections)
    for i, (heading, text) in enumerate(sections):
        key = f"kb/{w.policy_number}/{w.wording_id}/{i:02d}-{re.sub(r'[^a-z0-9]+', '-', heading.casefold()).strip('-')}.md"
        body = f"## {heading}\n{text}\n"
        meta = {"metadataAttributes": {
            "policy_number": w.policy_number,
            "wording_id": w.wording_id,
            "heading": heading,
            "effective_from": yyyymmdd(w.effective_from),
            "effective_to": yyyymmdd(w.effective_to),
        }}
        docs.append((key, body, json.dumps(meta)))
    return docs


def retrieval_filter(policy_number: str, on: date) -> dict:
    """Knowledge Base metadata filter: this policy, and the wording in force on the date of loss."""
    day = yyyymmdd(on)
    return {"andAll": [
        {"equals": {"key": "policy_number", "value": policy_number}},
        {"lessThanOrEquals": {"key": "effective_from", "value": day}},
        {"greaterThanOrEquals": {"key": "effective_to", "value": day}},
    ]}
