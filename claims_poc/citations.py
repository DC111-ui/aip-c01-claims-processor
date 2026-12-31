"""Citation grounding check (v1.1): every clause the briefing cites must have been retrieved.

This runs in code, with no judge model. Two levels are needed:
- heading level: the cited section exists in the claimant's policy and was in the retrieved set
- quote level: the quoted wording is actually in that section

Heading checks alone would not have caught the v1.0 failure. Nova Micro cited "Exclusions", which
was retrieved, but attributed a medical exclusion to it that the section does not contain. Only
the quote check catches that.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, Mapping

from .validator import ValidationReport

SCHEDULE_HEADING = "Policy Schedule"

_TRANSLATE = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "\u00a0": " "})


@dataclass(frozen=True)
class Citation:
    section: str
    quote: str


def normalise(text: str) -> str:
    """Casefold, map curly quotes and dashes to ASCII and collapse whitespace (policies are hard-wrapped)."""
    text = text.translate(_TRANSLATE).casefold()
    text = re.sub(r"\s+", " ", text).strip()
    return text.strip(" .\"'")


def parse_citations(raw: Iterable[Mapping[str, object]] | None) -> list[Citation]:
    citations = []
    for item in raw or []:
        section = str(item.get("section") or "").strip()
        quote = str(item.get("quote") or "").strip()
        if section or quote:
            citations.append(Citation(section, quote))
    return citations


_POLICY_SUFFIX = re.compile(r"\s*\((?:policy\s+)?POL-\d+\)\s*$", re.I)


def _lookup(heading: str, sections: Mapping[str, str]) -> str | None:
    # Excerpts are shown as "Heading (POL-123456)", and models cite them exactly as shown.
    target = normalise(_POLICY_SUFFIX.sub("", heading))
    for name in sections:
        if normalise(name) == target:
            return name
    return None


def check_citations(citations: list[Citation], retrieved: Mapping[str, str],
                    policy_sections: Mapping[str, str]) -> ValidationReport:
    """Check citations against the retrieved chunks and the claimant's full policy.

    `retrieved` and `policy_sections` map heading -> section text. The policy schedule (limit,
    excess, period) counts as retrieved, because it is always given to the summary model.
    """
    report = ValidationReport()
    if not citations:
        report.error("citations", "The briefing cites no policy clause")
        return report
    for c in citations:
        name = _lookup(c.section, policy_sections)
        if name is None:
            report.error("citations", f"Cites '{c.section}', which is not a section of this policy")
            continue
        if _lookup(c.section, retrieved) is None:
            report.warn("citations", f"Cites '{name}', which exists but was not retrieved for this claim")
        if not c.quote:
            report.error("citations", f"No quote given for '{name}'")
        elif normalise(c.quote) not in normalise(policy_sections[name]):
            report.error("citations", f"Quote attributed to '{name}' is not in that section: {c.quote[:80]!r}")
    return report


def verified_sections(citations: list[Citation], policy_sections: Mapping[str, str]) -> set[str]:
    """Headings whose quote was found verbatim (after normalising) in that section."""
    verified = set()
    for c in citations:
        name = _lookup(c.section, policy_sections)
        if name and c.quote and normalise(c.quote) in normalise(policy_sections[name]):
            verified.add(name)
    return verified


def supports_refusal(citations: list[Citation], policy_sections: Mapping[str, str]) -> bool:
    """A LIKELY NOT COVERED verdict needs at least one verified quote.

    Any section counts, not only "Exclusions": real wordings often carry an exclusion inside the
    peril's own section (for example a wear-and-tear carve-out under "Geysers and Plumbing").
    """
    return bool(verified_sections(citations, policy_sections))
