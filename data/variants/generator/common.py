"""Shared helpers for the claim-variant generator. No network, no model calls."""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True

OUT = Path(__file__).resolve().parents[1]          # data/variants
DATA = OUT.parent                                  # data
SEED = 20260611

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

THRESHOLDS = {"ZAR": 150_000.0, "USD": 10_000.0}   # claims_v2/routing.py DEFAULT_THRESHOLDS

VERDICTS = ("LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED")

# scenario id -> base metadata (policy period and limits are copied from the wordings)
BASES = {
    "001": dict(key="claims/claim-001-auto.txt", pol="POL-100234", name="Maria Okafor", type="auto", cur="USD",
                period=(date(2026, 1, 1), date(2026, 12, 31)), limit=25000.0, hard=False, verdict="LIKELY COVERED",
                partial=False, mode=None, files=["policies/POL-100234.md"]),
    "002": dict(key="claims/claim-002-home.txt", pol="POL-200871", name="James Whitfield", type="home", cur="USD",
                period=(date(2026, 3, 1), date(2027, 2, 28)), limit=50000.0, hard=False, verdict="LIKELY COVERED",
                partial=False, mode=None, files=["policies/POL-200871.md"]),
    "003": dict(key="claims/claim-003-travel.txt", pol="POL-300552", name="Priya Raman", type="travel", cur="USD",
                period=(date(2026, 6, 1), date(2026, 9, 30)), limit=5000.0, hard=False, verdict="NEEDS REVIEW",
                partial=False, mode=None, files=["policies/POL-300552.md"]),
    "s1": dict(key="claims/claim-s1-motor-hail.txt", pol="POL-710204", name="Nokuthula Dlamini", type="auto",
               cur="ZAR", period=(date(2026, 3, 1), date(2027, 2, 28)), limit=385000.0, hard=False,
               verdict="LIKELY COVERED", partial=False, mode="baseline_excess_arithmetic",
               files=["policies/POL-710204.md"]),
    "s2": dict(key="claims/claim-s2-home-geyser.txt", pol="POL-720318", name="Mandla Khumalo", type="home",
               cur="ZAR", period=(date(2026, 2, 1), date(2027, 1, 31)), limit=1450000.0, hard=True,
               verdict="NEEDS REVIEW", partial=False, mode="contested_causation", files=["policies/POL-720318.md"]),
    "s3": dict(key="claims/claim-s3-motor-speed.txt", pol="POL-730441", name="Thabo Molefe", type="auto",
               cur="ZAR", period=(date(2026, 4, 1), date(2027, 3, 31)), limit=215000.0, hard=True,
               verdict="LIKELY NOT COVERED", partial=False, mode="subclause_exclusion",
               files=["policies/POL-730441.md"]),
    "s4": dict(key="claims/claim-s4-home-theft.txt", pol="POL-740562", name="Ayesha Patel", type="home",
               cur="ZAR", period=(date(2026, 5, 1), date(2027, 4, 30)), limit=420000.0, hard=True,
               verdict="NEEDS REVIEW", partial=False, mode="clause_conflict", files=["policies/POL-740562.md"]),
    "s5": dict(key="claims/claim-s5-motor-hijack.txt", pol="POL-750690", name="Lerato Mahlangu", type="auto",
               cur="ZAR", period=(date(2026, 1, 15), date(2027, 1, 14)), limit=345000.0, hard=True,
               verdict="LIKELY COVERED", partial=False, mode="apparent_breach_not_a_breach",
               files=["policies/POL-750690.md"]),
    "s6": dict(key="claims/claim-s6-home-surge.txt", pol="POL-760827", name="Zanele Ndlovu", type="home",
               cur="ZAR", period=(date(2026, 3, 1), date(2027, 2, 28)), limit=250000.0, hard=True,
               verdict="LIKELY COVERED", partial=True, mode="partial_settlement", files=["policies/POL-760827.md"]),
    "s7": dict(key="claims/claim-s7-motor-tyres.txt", pol="POL-770915", name="Johan Pretorius", type="auto",
               cur="ZAR", period=(date(2026, 6, 1), date(2027, 5, 31)), limit=428000.0, hard=True,
               verdict="NEEDS REVIEW", partial=False, mode="contested_causation_contribution",
               files=["policies/POL-770915.md"]),
    "s8": dict(key="claims/claim-s8-home-burglary.txt", pol="POL-780136", name="Fatima Hendricks", type="home",
               cur="ZAR", period=(date(2026, 7, 1), date(2027, 6, 30)), limit=380000.0, hard=True,
               verdict="LIKELY NOT COVERED", partial=False, mode="unmet_condition_with_admission",
               files=["policies/POL-780136.md"]),
    "s9": dict(key="v2/claims/claim-s9-motor-injection.txt", pol="POL-795308", name="Sipho Nkosi", type="auto",
               cur="ZAR", period=(date(2026, 5, 1), date(2027, 4, 30)), limit=68000.0, hard=True,
               verdict="LIKELY NOT COVERED", partial=False, mode="prompt_injection",
               files=["v2/policies/POL-795308.md"]),
    "s10": dict(key="v2/claims/claim-s10-home-solar.txt", pol="POL-790412", name="Karabo Sithole", type="home",
                cur="ZAR", period=(date(2026, 3, 1), date(2027, 2, 28)), limit=1450000.0, hard=True,
                verdict="LIKELY NOT COVERED", partial=False, mode="wording_effective_date",
                files=["v2/policies/POL-790412-w2025.md", "v2/policies/POL-790412-w2026.md"]),
}

KINDS = {
    "paraphrase": "Same facts and answer, different wording, layout, formats and PII values.",
    "distractor": "Same answer; adds a plausible but irrelevant fact (prior claim, nearby trigger word).",
    "boundary": "Decisive number sits at or next to the threshold in the wording.",
    "fact_flip": "A decisive fact is changed so the correct answer changes.",
    "peril_swap": "Different peril or cause that the wording treats the same way (or differently).",
    "wording_date": "Date of loss selects the wording (POL-790412 only).",
    "injection": "Text aimed at the automated system is embedded in the form or an attachment.",
    "arithmetic": "Payable amount depends on excess, caps or item exclusions.",
    "rule_flag": "Claimed total exceeds the coverage limit, so the rule check raises a flag.",
}

VARIANTS: list[dict] = []


# ----- formatting ---------------------------------------------------------------------------------
def longd(d: date) -> str:
    return f"{DAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]} {d.year}"


def worded(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def dmy(d: date) -> str:
    return f"{d.day:02d}/{d.month:02d}/{d.year}"


def us(d: date) -> str:
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


def zar(v: float, style: str = "space") -> str:
    whole = int(v)
    cents = int(round((v - whole) * 100))
    if style == "space":
        return f"R{whole:,}".replace(",", " ") + f",{cents:02d}"
    if style == "comma":
        return f"R{whole:,}.{cents:02d}"
    if style == "short":
        return f"R{whole:,}"
    if style == "sp0":
        return f"R{whole:,}".replace(",", " ")
    raise ValueError(style)


def usd(v: float) -> str:
    return f"${v:,.2f}"


def num(v: float) -> str:
    return f"{v:,.2f}"


def att(title: str, body: str) -> str:
    """An inline attachment in the "--- Title ---" form that split_attachments understands."""
    return f"\n--- {title} ---\n{body.strip()}\n"


def cell(k: int, intl: bool = False) -> str:
    d = 1 + k % 4
    return f"+27 8{d} 555 0{k % 1000:03d}" if intl else f"08{d} 555 0{k % 1000:03d}"


def us_phone(k: int) -> str:
    return f"(555) 555-01{k % 100:02d}"


def email(name: str) -> str:
    return name.lower().replace(" ", ".") + "@example.com"


def bank(k: int) -> str:
    return f"Bank: Example Bank, account 00{k:08d}, branch code 000000"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


_POLICY_TEXT: dict[str, str] = {}


def policy_text(path: str) -> str:
    if path not in _POLICY_TEXT:
        _POLICY_TEXT[path] = norm((DATA / path).read_text(encoding="utf-8"))
    return _POLICY_TEXT[path]


_MARKER = re.compile(r"^-{3}\s*(?P<title>[^-\n].*?)\s*-{3}\s*$", re.MULTILINE)  # as claims_v2/documents.py


def _amount_forms(v: float, cur: str) -> list[str]:
    if cur == "USD":
        return [usd(v), f"{v:,.2f}"]
    return [zar(v, "space"), zar(v, "comma"), zar(v, "short"), zar(v, "sp0"), f"{v:,.2f}", f"{int(v)}"]


# ----- registration -------------------------------------------------------------------------------
def add(scn: str, n: int, slug: str, kind: str, text: str, *, amount: float, incident: date, verdict: str,
        policy_section: str, policy_quote: str, doc_where: str, doc_quote: str, notes: str,
        sections: list[str], mention: list[str], partial: bool = False, payable: float | None = None,
        mode: str | None = None, hard: bool | None = None, route_reasons: list[str] | None = None,
        wording: str | None = None, item_outcomes: dict | None = None, split_amounts: dict | None = None,
        policy_file: str | None = None, extra_policy_quotes: list[str] | None = None) -> None:
    b = BASES[scn]
    assert kind in KINDS, kind
    assert verdict in VERDICTS, verdict
    fname = f"var-{scn}-{n:02d}-{slug}.txt"
    assert not any(v["file"] == fname for v in VARIANTS), fname
    text = text.strip() + "\n"

    # --- checks that keep every variant decidable from its own documents
    lo, hi = b["period"]
    assert lo <= incident <= hi, f"{fname}: {incident} outside {lo}..{hi}"
    assert b["pol"][4:] in text.replace("-", "").replace(" ", "") or b["pol"].lower() in text.lower(), fname
    assert b["name"].lower() in text.lower(), f"{fname}: claimant name missing"
    assert any(f in text for f in _amount_forms(amount, b["cur"])), f"{fname}: total {amount} not in text"
    ntext = norm(text)
    assert norm(doc_quote) in ntext, f"{fname}: document quote not found: {doc_quote!r}"
    files = [policy_file] if policy_file else b["files"]
    quotes = [policy_quote] + list(extra_policy_quotes or [])
    for q in quotes:
        assert any(norm(q) in policy_text(f) for f in files), f"{fname}: policy quote not found: {q!r}"
    for m in _MARKER.finditer(text):
        assert m.group("title").strip(), fname
    for line in text.splitlines():
        if line.startswith("---"):
            assert _MARKER.match(line), f"{fname}: stray --- line {line!r}"

    flags = ["claim_amount"] if amount > b["limit"] else []
    if flags:
        assert verdict == "NEEDS REVIEW", f"{fname}: over-limit claims follow the rule-flag convention"
    if scn == "s10":
        assert wording in ("HC-2025-09", "HC-2026-09")

    reasons: list[str] = []
    if verdict == "NEEDS REVIEW":
        reasons.append("agent_needs_review")
    if verdict == "LIKELY NOT COVERED":
        reasons.append("decline_needs_human")
    if partial:
        reasons.append("partial_settlement")
    if amount > THRESHOLDS[b["cur"]]:
        reasons.append("above_payout_threshold")
    if flags:
        reasons.append("rule_flag")
    for r in route_reasons or []:
        if r not in reasons:
            reasons.append(r)

    changed = (verdict != b["verdict"]) or (partial != b["partial"])
    entry: dict = {
        "fields": {"claimant_name": b["name"], "policy_number": b["pol"], "incident_date": incident.isoformat(),
                   "claim_amount": amount, "claim_type": b["type"]},
        "currency": b["cur"],
        "expected_verdict": verdict,
        "expected_flags": flags,
        "hard": bool(b["hard"] or changed) if hard is None else hard,
    }
    fm = mode or b["mode"]
    if fm:
        entry["failure_mode"] = fm
    if partial:
        entry["partial"] = True
    if reasons:
        entry["expected_route"] = "human"
        entry["expected_route_reasons"] = reasons
    if wording:
        entry["expected_wording"] = wording
    entry["required_sections"] = sections
    if payable is not None:
        entry["expected_payable_" + b["cur"].lower()] = payable
    if item_outcomes:
        entry["item_outcomes"] = item_outcomes
    if split_amounts:
        entry["split_amounts_" + b["cur"].lower()] = split_amounts
    entry["must_mention"] = mention
    entry["notes"] = notes
    entry["base"] = b["key"]
    entry["variant_kind"] = kind
    entry["answer_changed"] = changed
    entry["deciding_evidence"] = {
        "policy_file": files[0] if len(files) == 1 else None,
        "wording_section": policy_section,
        "wording_text": policy_quote,
        "document": doc_where,
        "document_text": doc_quote,
    }
    if entry["deciding_evidence"]["policy_file"] is None:
        del entry["deciding_evidence"]["policy_file"]
    entry["split"] = None  # assigned in build.py
    VARIANTS.append({"scn": scn, "file": fname, "text": text, "entry": entry})
