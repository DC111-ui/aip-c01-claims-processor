"""Checks on the sample data itself, so the evaluation cannot be confounded again (v1.1)."""

import json
import re
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

from claims_poc.rag import parse_policy
from claims_poc.validator import ClaimValidator

DATA = Path(__file__).resolve().parent.parent / "data"
TRUTH = json.loads((DATA / "ground_truth.json").read_text(encoding="utf-8"))
POLICIES = {p.stem: parse_policy(p.read_text(encoding="utf-8")) for p in (DATA / "policies").glob("*.md")}
SA_ID = re.compile(r"\b\d{13}\b")


def rands(text: str) -> list[float]:
    """Line-item amounts written the SA way: 'R21 350,00' or 'R78,900.00'."""
    out = []
    for raw in re.findall(r"R\s?(\d{1,3}(?:[ ,]\d{3})*(?:[.,]\d{2})?)", text):
        if re.search(r",\d{2}$", raw):           # decimal comma, space thousands
            raw = raw.replace(" ", "").replace(",", ".")
        else:
            raw = raw.replace(",", "").replace(" ", "")
        out.append(float(raw))
    return out


class ScenarioDataTests(unittest.TestCase):
    def test_every_claim_has_a_parsable_policy(self):
        for key, truth in TRUTH.items():
            self.assertTrue((DATA / key).exists(), key)
            self.assertIn(truth["fields"]["policy_number"], POLICIES, key)

    def test_hard_claims_pass_every_rule(self):
        """A hard claim must not be catchable by the deterministic rules, or the router gets the answer free."""
        validator = ClaimValidator(today=date(2026, 12, 31))
        for key, truth in TRUTH.items():
            if not truth.get("hard"):
                continue
            record, _ = POLICIES[truth["fields"]["policy_number"]]
            fields = dict(truth["fields"], incident_description="x")
            self.assertEqual(validator.validate_extraction(fields, record).issues, [], key)
            self.assertEqual(truth["expected_flags"], [], key)

    def test_evaluation_not_confounded(self):
        hard_unflagged = [k for k, t in TRUTH.items() if t.get("hard") and not t["expected_flags"]]
        self.assertGreaterEqual(len(hard_unflagged), 5)
        labels = Counter(t["expected_verdict"] for t in TRUTH.values())
        self.assertEqual(set(labels), {"LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED"})
        self.assertLessEqual(max(labels.values()) / len(TRUTH), 0.5, labels)

    def test_claimed_totals_add_up(self):
        """The stated total equals the truth's claim amount, and the line items just before it sum to it."""
        for key, truth in TRUTH.items():
            if truth.get("currency") != "ZAR":
                continue
            text = (DATA / key).read_text(encoding="utf-8")
            match = re.search(r"total[^\n]{0,80}?(R\s?\d[\d ,.]*\d)", text, re.I)
            if match is None:  # a single-amount claim (e.g. a vehicle total loss) has no itemised total
                self.assertIn(truth["fields"]["claim_amount"], rands(text), key)
                continue
            total = rands(match.group(1))[0]
            self.assertAlmostEqual(total, truth["fields"]["claim_amount"], places=2, msg=key)
            before = rands(text[:match.start()])
            runs = [sum(before[i:]) for i in range(len(before))]
            self.assertTrue(any(abs(r - total) < 0.01 for r in runs), f"{key}: items {before} do not sum to {total}")

    def test_expected_payable_follows_from_excess(self):
        s1 = TRUTH["claims/claim-s1-motor-hail.txt"]
        self.assertAlmostEqual(s1["fields"]["claim_amount"] - POLICIES["POL-710204"][0].deductible,
                               s1["expected_payable_zar"])
        s2 = TRUTH["claims/claim-s2-home-geyser.txt"]["split_amounts_zar"]
        self.assertAlmostEqual(s2["failed_item"] + s2["resulting_damage"], 38150.0)

    def test_required_sections_exist(self):
        for key, truth in TRUTH.items():
            headings = {h for h, _ in POLICIES[truth["fields"]["policy_number"]][1]}
            self.assertLessEqual(set(truth.get("required_sections", [])), headings, key)

    def test_no_identity_numbers_in_sample_data(self):
        """Synthetic data only: a random valid-looking SA ID could belong to a real person."""
        for path in list((DATA / "claims").glob("*.txt")) + list((DATA / "policies").glob("*.md")):
            self.assertIsNone(SA_ID.search(path.read_text(encoding="utf-8")), path.name)


if __name__ == "__main__":
    unittest.main()
