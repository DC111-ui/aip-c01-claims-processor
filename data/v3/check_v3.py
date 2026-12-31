"""Checks the v3 claim set.

Run from the repo root:  python data/v3/check_v3.py [--wordings DIR]

For every claim it checks:
  * each wording quote is found on its stated PDF page by claims_v3.wording.PageText.find
    (page text is built from the PDF with build_page_text, as the lab does; a cache in
    data/v3/.cache is used when present and is only a speed-up);
  * each claim-document quote is in the claim file (whitespace-normalised, case-sensitive);
  * the schedule file exists, parses with parse_schedule, names the claim's wording, has a unique
    POL-nnnnnn number, and the date of loss is inside its period;
  * the policy number, claimant name and claimed amount appear in the claim text;
  * split rules (dev/heldout, variants share the base's split) and variant links;
  * no real-looking contact data (only example.com emails).
Exit code 1 if anything fails.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)

from claims_v3.wording import PageText, build_page_text, parse_schedule, WORDING_CODES  # noqa: E402

FILES = {"OUT-P": "outsurance-personal.pdf", "OUT-B": "outsurance-buildings.pdf", "MIWAY": "miway-personal.pdf",
         "DISC": "discovery-insure-plan-guide.pdf", "KP": "kingprice-policy.pdf", "BRYTE": "bryte-personal-howdie.pdf"}
VERDICTS = {"LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED"}


def ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def amount_forms(a):
    a = float(a)
    whole = f"{a:,.0f}"
    forms = {whole, whole.replace(",", " "), whole.replace(",", ""), f"{a:,.2f}", f"{a:,.2f}".replace(",", " ")}
    return forms


def load_text(code, wdir, cache={}):
    if code in cache:
        return cache[code]
    cp = os.path.join(HERE, ".cache", f"{code}.json")
    if os.path.exists(cp):
        pt = PageText.from_json(open(cp, encoding="utf8").read())
    else:
        pt = build_page_text(code, os.path.join(wdir, FILES[code]))
    cache[code] = pt
    return pt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wordings", default=os.path.join(os.path.dirname(REPO), "real-data", "wordings"))
    args = ap.parse_args()
    gt = json.load(open(os.path.join(HERE, "ground_truth.json"), encoding="utf8"))
    errors, notes = [], []
    pols = {}
    stats = {"wording_quotes": 0, "doc_quotes": 0}
    files_on_disk = {f for f in os.listdir(os.path.join(HERE, "claims")) if f.endswith(".txt")}
    in_gt = {k.split("/")[-1] for k in gt}
    if files_on_disk != in_gt:
        errors.append(f"claim files and ground truth differ: {sorted(files_on_disk ^ in_gt)}")
    sched_files = {f[:-5] for f in os.listdir(os.path.join(HERE, "schedules")) if f.endswith(".json")}

    for key, e in gt.items():
        fn = key.split("/")[-1]
        tag = fn
        text = open(os.path.join(HERE, "claims", fn), encoding="utf8").read()
        f = e["fields"]
        code = e["wording_code"]
        if code not in WORDING_CODES:
            errors.append(f"{tag}: bad wording code {code}")
            continue
        if e["expected_verdict"] not in VERDICTS:
            errors.append(f"{tag}: bad verdict")
        # wording quotes
        pt = load_text(code, args.wordings)
        ev = e["deciding_evidence"]
        quotes = [(ev["wording_quote"], ev["wording_page"])] + [(a["quote"], a["page"]) for a in ev.get("additional_wording", [])]
        for q, pg in quotes:
            stats["wording_quotes"] += 1
            found = pt.find(q)
            if pg not in found:
                errors.append(f"{tag}: wording quote not on PDF page {pg} of {code} (found on {found}): {q[:70]!r}")
            if len(q.split()) < 5:
                errors.append(f"{tag}: wording quote under 5 words: {q!r}")
        # document quote
        stats["doc_quotes"] += 1
        if ws(ev["document_quote"]) not in ws(text):
            errors.append(f"{tag}: claim-document quote not in file: {ev['document_quote'][:70]!r}")
        # schedule
        pol = f["policy_number"]
        if not re.fullmatch(r"POL-\d{6}", pol):
            errors.append(f"{tag}: bad policy number {pol}")
        if pol in pols:
            errors.append(f"{tag}: policy number {pol} also used by {pols[pol]}")
        pols[pol] = tag
        sp = os.path.join(HERE, "schedules", f"{pol}.json")
        if not os.path.exists(sp):
            errors.append(f"{tag}: schedule {pol}.json missing")
        else:
            raw = json.load(open(sp, encoding="utf8"))
            try:
                s = parse_schedule(raw)
                if s.wording_code != code:
                    errors.append(f"{tag}: schedule wording {s.wording_code} != {code}")
                if s.policy_number != pol:
                    errors.append(f"{tag}: schedule policy number mismatch")
                if not s.in_period(date.fromisoformat(f["incident_date"])):
                    errors.append(f"{tag}: date of loss {f['incident_date']} outside period")
                if s.currency != "ZAR":
                    errors.append(f"{tag}: currency")
            except Exception as ex:  # noqa: BLE001
                errors.append(f"{tag}: schedule invalid: {ex}")
        # claim text
        if pol not in text:
            errors.append(f"{tag}: policy number not in claim text")
        if f["claimant_name"] not in text:
            errors.append(f"{tag}: claimant name not in claim text")
        if not any(a in text for a in amount_forms(f["claim_amount"])):
            errors.append(f"{tag}: claimed amount {f['claim_amount']} not in text")
        for m in re.findall(r"[\w.+-]+@[\w.-]+", text):
            if not m.endswith("@example.com"):
                errors.append(f"{tag}: non-example.com email {m}")
        # split and variants
        if e["split"] not in ("dev", "heldout"):
            errors.append(f"{tag}: split")
        if e.get("variant_of"):
            base = gt.get(f"v3/claims/{e['variant_of']}.txt")
            if base is None:
                errors.append(f"{tag}: variant_of {e['variant_of']} not found")
            else:
                if base["split"] != e["split"]:
                    errors.append(f"{tag}: split differs from base {e['variant_of']}")
                if not e.get("fact_changed"):
                    errors.append(f"{tag}: variant without fact_changed")
        if e.get("source_case"):
            sc = e["source_case"]
            for k in ("id", "url", "outcome", "reasoning"):
                if not sc.get(k):
                    errors.append(f"{tag}: source_case missing {k}")
    extra = sched_files - set(pols)
    if extra:
        errors.append(f"schedules without a claim: {sorted(extra)}")
    n = len(gt)
    held = sum(1 for e in gt.values() if e["split"] == "heldout")
    print(f"claims: {n}; heldout {held} ({held / n:.0%}); policy numbers: {len(pols)}")
    print(f"wording quotes checked: {stats['wording_quotes']}; claim-document quotes checked: {stats['doc_quotes']}")
    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for x in errors:
            print(" -", x)
        return 1
    print("OK: every wording quote is on its PDF page, every document quote is in its claim, all schedules parse.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
