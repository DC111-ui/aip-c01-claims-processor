"""v3 tests: page text, citations against the real PDFs, schedules, KB filters and page mapping.

The real-PDF tests run only where the PDFs are on disk (REAL_DATA, default ../real-data); the PDFs
are not in the repository.
"""

import json
import os
import unittest
from datetime import date
from pathlib import Path

from claims_v3.wording import (Citation, PageText, ScheduleError, build_page_text, check_citations,
                               parse_citations, parse_schedule, pdf_page, retrieval_filter,
                               supports_refusal, tokens)

ROOT = Path(__file__).resolve().parent.parent
REAL = Path(os.environ.get("REAL_DATA", ROOT.parent / "real-data"))

TEXT = PageText("TEST", (
    "Section A\nWhat is not covered\n8\nUnroadworthy vehicle\nWhere the vehicle is involved in an acci-\ndent and it does not meet the roadworthy requirements.",
    "Theft\nYou must report the theft to the police immediately, if possible, but no later than 24 hours\nafter",
    "you discover it.",
))

SCHEDULE = {"policy_number": "POL-KP-0001", "insurer": "King Price", "wording_code": "KP",
            "period": ["2026-03-01", "2027-02-28"], "currency": "ZAR",
            "sections": {"motor": {"sum_insured": 250000, "basic_excess": 5000}}}


class Tokens(unittest.TestCase):
    def test_markers_glyphs_hyphenation_and_punctuation(self):
        self.assertEqual(tokens("[NOT COVERED] Unroadworthy  vehicle"), "unroadworthy vehicle")
        self.assertEqual(tokens("acci-\ndent"), "accident")
        self.assertEqual(tokens("“Fixtures” – and ﬁttings"), "fixtures and fittings")


class Find(unittest.TestCase):
    def test_finds_page_from_one(self):
        self.assertEqual(TEXT.find("does not meet the roadworthy requirements"), [1])

    def test_quote_across_a_page_break_is_found_where_it_starts(self):
        self.assertEqual(TEXT.find("no later than 24 hours after you discover it"), [2])

    def test_missing_quote(self):
        self.assertEqual(TEXT.find("we pay for wear and tear"), [])

    def test_read_labels_pages(self):
        self.assertIn("[PDF page 2]", TEXT.read(2, 9))


class Citations(unittest.TestCase):
    def test_verified_on_cited_page(self):
        report, res = check_citations([Citation(1, "it does not meet the roadworthy requirements")], TEXT, [1])
        self.assertTrue(report.valid)
        self.assertEqual(report.warnings, [])
        self.assertTrue(supports_refusal(res))

    def test_wrong_page_is_a_warning_with_the_real_page(self):
        report, res = check_citations([Citation(3, "it does not meet the roadworthy requirements")], TEXT, [1])
        self.assertTrue(report.valid)
        self.assertIn("PDF page 1", report.warnings[0].message)
        self.assertEqual(res[0].found_on, (1,))

    def test_invented_quote_is_an_error(self):
        report, res = check_citations([Citation(1, "we do not cover vehicles over ten years old")], TEXT, [1])
        self.assertFalse(report.valid)
        self.assertFalse(supports_refusal(res))

    def test_short_quote_is_an_error(self):
        report, _ = check_citations([Citation(1, "Unroadworthy vehicle")], TEXT, [1])
        self.assertFalse(report.valid)

    def test_quote_from_unretrieved_page_warns(self):
        report, _ = check_citations([Citation(2, "report the theft to the police immediately")], TEXT, [3])
        self.assertTrue(report.valid)
        self.assertIn("not retrieved", report.warnings[0].message)

    def test_no_citations(self):
        report, _ = check_citations([], TEXT)
        self.assertFalse(report.valid)

    def test_parse_citations_tolerates_bad_pages(self):
        cs = parse_citations([{"page": "12", "quote": "x"}, {"page": "p12", "quote": "y"}, {}])
        self.assertEqual(cs, [Citation(12, "x"), Citation(None, "y")])


class Schedules(unittest.TestCase):
    def test_parse(self):
        s = parse_schedule(SCHEDULE)
        self.assertEqual(s.wording_code, "KP")
        self.assertTrue(s.in_period(date(2026, 6, 1)))
        self.assertFalse(s.in_period(date(2027, 3, 1)))

    def test_rejects_unknown_wording_and_missing_fields(self):
        with self.assertRaises(ScheduleError):
            parse_schedule({**SCHEDULE, "wording_code": "SANTAM"})
        with self.assertRaises(ScheduleError):
            parse_schedule({k: v for k, v in SCHEDULE.items() if k != "period"})


class KnowledgeBase(unittest.TestCase):
    def test_filter_is_data_source_and_wording(self):
        f = retrieval_filter("DS1", "KP")
        self.assertEqual({c["equals"]["key"] for c in f["andAll"]}, {"x-amz-bedrock-kb-data-source-id", "wording_code"})

    def test_pdf_page_counts_kb_pages_from_zero(self):
        # Verified in AWS: a clause on page 5 of a part starting at PDF page 13 came back as 4.
        self.assertEqual(pdf_page({"page_offset": 12.0, "x-amz-bedrock-kb-document-page-number": 4.0}), 17)
        self.assertIsNone(pdf_page({"page_offset": 12.0}))


@unittest.skipUnless((REAL / "wordings" / "manifest.json").exists(), "real PDFs not on this machine")
class RealPdfs(unittest.TestCase):
    """Every clause quote K4 recorded is found by the v3 check on the page K4 gives."""

    @classmethod
    def setUpClass(cls):
        manifest = json.loads((REAL / "wordings" / "manifest.json").read_text(encoding="utf-8"))["wordings"]
        cls.texts = {w["code"]: build_page_text(w["code"], str(REAL / "wordings" / w["file"])) for w in manifest}
        cls.cases = json.loads((REAL / "cases" / "cases.json").read_text(encoding="utf-8"))["cases"]

    def test_k4_quotes_verify_on_their_pages(self):
        checked, wrong = 0, []
        for case in self.cases:
            for cl in case["wording_fit"].get("clauses", []):
                if not cl.get("quote") or cl["wording"] not in self.texts:
                    continue
                checked += 1
                found = self.texts[cl["wording"]].find(cl["quote"])
                if not set(found) & {cl["pdf_page"], *cl.get("also_on_pdf_pages", [])}:
                    wrong.append((case["id"], cl["wording"], cl["pdf_page"], found))
        self.assertGreater(checked, 200)
        self.assertEqual(wrong, [])

    def test_outsurance_wingdings_cross_does_not_break_a_quote(self):
        # Smoke run 1: the agent quoted across a Wingdings cross that the text layer holds as "8".
        quote = ("Accidental breakage of television sets, mirrors or glass forming part of any furniture. "
                 "There is no cover for accidental breakage to any other items.")
        self.assertIn(38, self.texts["OUT-P"].find(quote))
        self.assertIn("[NOT COVERED]", self.texts["OUT-P"].pages[37])

    def test_a_heading_stitched_to_a_later_bullet_is_not_a_quote(self):
        self.assertEqual(self.texts["OUT-P"].find(
            "Wear-and-tear and breakdown: mechanical-, electrical- or electronic breakdown, defect or failure"), [])


if __name__ == "__main__":
    unittest.main()
