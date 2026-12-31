"""Real policy wordings: page text, schedule-driven selection, Knowledge Base filters and the citation check.

Each claim carries a policy schedule. The schedule names the insurer's published wording by its code
(OUT-P, OUT-B, MIWAY, DISC, KP, BRYTE), and that wording alone is searched and quoted. A citation
gives a PDF page and a quote. The check finds the quote in the PDF's own text layer, so a quote is
verified against the insurer's document, not against the model-parsed Knowledge Base chunks.

Page numbers are PDF page indexes counted from 1. The Knowledge Base stores each PDF as parts of a
few pages (see v2/scripts/real_wordings.py): PDF page = page_offset + document page number + 1,
because x-amz-bedrock-kb-document-page-number counts from 0.

In AWS the page text is stored at real-text/<code>.json as {"code", "pages": [...]}, built with
build_page_text() from the same PDF that was ingested.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from typing import Any, Iterable, Mapping

from claims_poc.validator import ValidationReport

TEXT_PREFIX = "real-text/"
MIN_QUOTE_WORDS = 5

# The foundation-model parser writes ticks and crosses as these markers. The PDF text layer has
# glyph digits instead (OUTsurance: 9 = covered, 8 = not covered), so the markers are not matched.
_MARKER = re.compile(r"\[(?:not\s+)?covered\]", re.I)
_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def tokens(text: str) -> str:
    """Lowercase alphanumeric words joined by single spaces. Ligatures, curly quotes, dashes,
    bullets, line breaks and two-column wrapping all reduce to the same form."""
    text = unicodedata.normalize("NFKC", _MARKER.sub(" ", text)).casefold()
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)  # words hyphenated across a line break
    return _NON_ALNUM.sub(" ", text).strip()


@dataclass(frozen=True)
class PageText:
    code: str
    pages: tuple[str, ...]

    @classmethod
    def from_json(cls, raw: str | bytes | Mapping[str, Any]) -> "PageText":
        data = json.loads(raw) if isinstance(raw, (str, bytes)) else raw
        return cls(code=data["code"], pages=tuple(data["pages"]))

    def to_json(self) -> str:
        return json.dumps({"code": self.code, "pages": list(self.pages)})

    def find(self, quote: str) -> list[int]:
        """PDF pages (from 1) whose text contains the quote. A quote running over a page break is
        found on the page where it starts."""
        q = tokens(quote)
        if not q:
            return []
        normed = [tokens(p) for p in self.pages]
        hits = [i + 1 for i, t in enumerate(normed) if q in t]
        if not hits:
            hits = [i + 1 for i in range(len(normed) - 1) if q in f"{normed[i]} {normed[i + 1]}"]
        return hits

    def read(self, first: int, last: int) -> str:
        first, last = max(1, first), min(len(self.pages), last)
        return "\n\n".join(f"[PDF page {p}]\n{self.pages[p - 1]}" for p in range(first, last + 1))


# OUTsurance draws ticks, crosses and bullets with Wingdings, so the text layer holds letters and
# digits that are not words: "8" is a cross, "9" a tick, "z" and "y" bullets. Left in, "furniture 8
# There is no cover" would stop a correct quote from matching. Other symbol fonts carry no letters.
_WINGDINGS = {"8": " [NOT COVERED] ", "9": " [COVERED] "}


def _page_text(page: Any) -> str:
    blocks = []
    for block in page.get_text("dict")["blocks"]:
        lines = []
        for line in block.get("lines", []):
            spans = []
            for span in line["spans"]:
                if span["font"].casefold().startswith("wingdings"):
                    spans.append("".join(_WINGDINGS.get(ch, " ") for ch in span["text"]))
                else:
                    spans.append(span["text"])
            lines.append("".join(spans))
        blocks.append("\n".join(lines))
    return "\n\n".join(b for b in blocks if b.strip())


def build_page_text(code: str, pdf_path: str) -> PageText:
    import pymupdf  # only needed where the text is built, not in the Lambdas

    with pymupdf.open(pdf_path) as doc:
        return PageText(code=code, pages=tuple(_page_text(page) for page in doc))


def text_key(code: str) -> str:
    return f"{TEXT_PREFIX}{code}.json"


# Schedules --------------------------------------------------------------------------------------

WORDING_CODES = ("OUT-P", "OUT-B", "MIWAY", "DISC", "KP", "BRYTE")


class ScheduleError(ValueError):
    pass


@dataclass(frozen=True)
class Schedule:
    policy_number: str
    insurer: str
    wording_code: str
    period_start: date
    period_end: date
    currency: str
    raw: Mapping[str, Any]

    def in_period(self, on: date) -> bool:
        return self.period_start <= on <= self.period_end

    def as_text(self) -> str:
        return json.dumps(self.raw, indent=2, ensure_ascii=False)


def parse_schedule(raw: Mapping[str, Any]) -> Schedule:
    """A claim's policy schedule. Only the fields the workflow relies on are required; the rest
    (insured sections, sums insured, excesses, endorsements, security conditions) is passed to the
    assessor as written."""
    missing = [k for k in ("policy_number", "insurer", "wording_code", "period", "currency") if not raw.get(k)]
    if missing:
        raise ScheduleError(f"Schedule is missing {', '.join(missing)}")
    if raw["wording_code"] not in WORDING_CODES:
        raise ScheduleError(f"Unknown wording code {raw['wording_code']!r}")
    start, end = (date.fromisoformat(d) for d in raw["period"])
    if start > end:
        raise ScheduleError("Schedule period is reversed")
    return Schedule(policy_number=raw["policy_number"], insurer=raw["insurer"], wording_code=raw["wording_code"],
                    period_start=start, period_end=end, currency=raw["currency"], raw=raw)


def schedule_key(policy_number: str) -> str:
    return f"schedules/{policy_number}.json"


# Knowledge Base ---------------------------------------------------------------------------------

def retrieval_filter(data_source_id: str, wording_code: str) -> dict:
    """Only the real-wordings data source, and only the wording the schedule names."""
    return {"andAll": [
        {"equals": {"key": "x-amz-bedrock-kb-data-source-id", "value": data_source_id}},
        {"equals": {"key": "wording_code", "value": wording_code}},
    ]}


def pdf_page(metadata: Mapping[str, Any]) -> int | None:
    """PDF page (from 1) where a retrieved chunk starts."""
    try:
        return int(float(metadata["page_offset"])) + int(float(metadata["x-amz-bedrock-kb-document-page-number"])) + 1
    except (KeyError, TypeError, ValueError):
        return None


# Citations --------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Citation:
    page: int | None
    quote: str


def parse_citations(raw: Iterable[Mapping[str, Any]] | None) -> list[Citation]:
    out = []
    for item in raw or []:
        quote = str(item.get("quote") or "").strip()
        try:
            page = int(item["page"]) if item.get("page") not in (None, "") else None
        except (TypeError, ValueError):
            page = None
        if quote or page is not None:
            out.append(Citation(page, quote))
    return out


@dataclass(frozen=True)
class CitationResult:
    page: int | None
    quote: str
    found_on: tuple[int, ...]

    @property
    def verified(self) -> bool:
        return bool(self.found_on)

    def as_dict(self) -> dict[str, Any]:
        return {"page": self.page, "quote": self.quote, "found_on": list(self.found_on), "verified": self.verified}


def check_citations(citations: list[Citation], text: PageText,
                    retrieved_pages: Iterable[int] = ()) -> tuple[ValidationReport, list[CitationResult]]:
    """Every quote must appear in the wording's PDF text. A wrong page is a warning (the quote is
    real; the page it is shown at is corrected to where it was found). A quote from a page the
    agent never retrieved or read is a warning too: it suggests a quote from memory."""
    report, results = ValidationReport(), []
    seen = set(retrieved_pages)
    if not citations:
        report.error("citations", "The assessment cites no clause of the wording")
        return report, results
    for c in citations:
        found = tuple(text.find(c.quote)) if c.quote else ()
        results.append(CitationResult(c.page, c.quote, found))
        if not c.quote:
            report.error("citations", f"No quote given for page {c.page}")
        elif len(tokens(c.quote).split()) < MIN_QUOTE_WORDS:
            report.error("citations", f"Quote too short to verify (under {MIN_QUOTE_WORDS} words): {c.quote!r}")
        elif not found:
            report.error("citations", f"Quote is not in {text.code}: {c.quote[:80]!r}")
        else:
            if c.page not in found:
                report.warn("citations", f"Quote is on PDF page {found[0]} of {text.code}, cited as page {c.page}")
            if seen and not seen.intersection(found) and not seen.intersection(p - 1 for p in found):
                report.warn("citations", f"Quote from page {found[0]}, which was not retrieved or read")
    return report, results


def supports_refusal(results: list[CitationResult]) -> bool:
    """A LIKELY NOT COVERED verdict needs at least one verified quote of a long enough clause."""
    return any(r.verified and len(tokens(r.quote).split()) >= MIN_QUOTE_WORDS for r in results)
