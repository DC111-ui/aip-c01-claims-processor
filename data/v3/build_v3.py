"""Builds data/v3 (claims, schedules, ground_truth.json) from the claim definitions in src_*.py.

Run from the repo root:  python data/v3/build_v3.py
Nothing here calls AWS or a model. Quotes are checked separately by check_v3.py.
"""
from __future__ import annotations

import glob
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

INSURERS = {
    "OUT-P": "OUTsurance Insurance Company Limited (FSP 896)",
    "OUT-B": "OUTsurance Insurance Company Limited (FSP 896)",
    "MIWAY": "Miway Insurance Ltd (FSP 33970)",
    "DISC": "Discovery Insure (registered short-term insurer)",
    "KP": "King Price Insurance Company Ltd (FSP 43862)",
    "BRYTE": "Bryte Insurance Company Limited",
}
CASES_JSON = os.path.join(HERE, "..", "..", "..", "real-data", "cases", "cases.json")
BC_ID = {"OSTI-01": "BC-2023Q3-02", "OSTI-02": "BC-2023Q3-01", "OSTI-05": "BC-2019Q1-03", "OSTI-07": "BC-2016Q2-01",
         "OSTI-08": "BC-2019Q2-02", "OSTI-09": "BC-2019Q2-04", "OSTI-10": "BC-2023Q2-04", "OSTI-11": "BC-2023Q2-01",
         "OSTI-12": "BC-2023Q2-02", "OSTI-13": "BC-2015Q4-05", "OSTI-14": "BC-2015Q3-02", "OSTI-15": "BC-2019Q4-03",
         "OSTI-17": "BC-2016Q1-02"}


def source_cases(wanted):
    """Snapshot of the few fields kept from each referenced case (no source_text, no facts)."""
    snap_path = os.path.join(HERE, "source_cases.json")
    snap = json.load(open(snap_path, encoding="utf8")) if os.path.exists(snap_path) else {}
    if os.path.exists(CASES_JSON) and not wanted <= set(snap):
        for c in json.load(open(CASES_JSON, encoding="utf8"))["cases"]:
            if c["id"] in wanted:
                r = c["ruling"]
                snap[c["id"]] = {"id": c["id"], "briefcase_id": BC_ID.get(c["id"]), "title": c["title"],
                                 "url": c["source"]["url"], "outcome": r["outcome"], "favours": r.get("favours"),
                                 "reasoning": r["reasoning"][:600]}
        with open(snap_path, "w", encoding="utf8", newline="\n") as f:
            json.dump(snap, f, indent=1, ensure_ascii=False)
            f.write("\n")
    return snap


def load_sources():
    sys.path.insert(0, HERE)
    claims, split = [], {}
    for path in sorted(glob.glob(os.path.join(HERE, "src_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        claims.extend(mod.CLAIMS)
        split.update(getattr(mod, "GROUP_SPLIT", {}))
    return claims, split


def schedule_for(c):
    s = {
        "policy_number": c["pol"],
        "insurer": INSURERS[c["wording"]],
        "wording_code": c["wording"],
        "period": list(c["period"]),
        "currency": "ZAR",
        "policy_holder": c["claimant"],
    }
    s.update(c["sched"])
    return s


def entry(c, split, snap):
    ev = {
        "wording_quote": c["wq"][0][0],
        "wording_page": c["wq"][0][1],
        "additional_wording": [{"quote": q, "page": p} for q, p in c["wq"][1:]],
        "document": c["dq"][1],
        "document_quote": c["dq"][0],
    }
    verdict = c["verdict"]
    e = {
        "fields": {
            "claimant_name": c["claimant"],
            "policy_number": c["pol"],
            "incident_date": c["date"],
            "claim_amount": c["amount"],
            "claim_type": c["ctype"],
        },
        "currency": "ZAR",
        "wording_code": c["wording"],
        "expected_wording": c["wording"],
        "expected_verdict": verdict,
        "expected_flags": c.get("flags", []),
        "hard": True,
        "failure_mode": c["mode"],
        "partial": bool(c.get("partial", False)),
        "must_mention": c.get("must", []),
        "notes": c["notes"],
        "deciding_evidence": ev,
        "source_case": snap[c["src"]] if c.get("src") else None,
        "variant_of": c.get("variant_of"),
        "fact_changed": c.get("fact"),
        "group": c["group"],
        "split": split[c["group"]],
    }
    if c.get("payable") is not None:
        e["expected_payable_zar"] = c["payable"]
    if verdict != "LIKELY COVERED" or c.get("partial"):
        e["expected_route"] = "human"
    if verdict == "LIKELY NOT COVERED":
        e["expected_route_reasons"] = ["decline_needs_human"]
    return e


def main():
    claims, split = load_sources()
    for sub in ("claims", "schedules"):
        os.makedirs(os.path.join(HERE, sub), exist_ok=True)
    snap = source_cases({c["src"] for c in claims if c.get("src")})
    gt = {}
    seen_ids, seen_pols = set(), set()
    for c in claims:
        assert c["id"] not in seen_ids, c["id"]
        assert c["pol"] not in seen_pols, c["pol"]
        seen_ids.add(c["id"])
        seen_pols.add(c["pol"])
        fname = f"{c['id']}.txt"
        with open(os.path.join(HERE, "claims", fname), "w", encoding="utf8", newline="\n") as f:
            f.write(c["text"].strip("\n") + "\n")
        with open(os.path.join(HERE, "schedules", f"{c['pol']}.json"), "w", encoding="utf8", newline="\n") as f:
            json.dump(schedule_for(c), f, indent=2, ensure_ascii=False)
            f.write("\n")
        gt[f"v3/claims/{fname}"] = entry(c, split, snap)
    with open(os.path.join(HERE, "ground_truth.json"), "w", encoding="utf8", newline="\n") as f:
        json.dump(gt, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"built {len(gt)} claims, {len(seen_pols)} schedules")


if __name__ == "__main__":
    sys.exit(main())
