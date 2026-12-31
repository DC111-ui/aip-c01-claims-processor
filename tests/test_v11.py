"""Offline tests for v1.1: citation grounding, exact flag scoring, cost range and the cascade."""

import io
import unittest
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from claims_poc.citations import SCHEDULE_HEADING, Citation, check_citations, normalise, supports_refusal
from claims_poc.evaluate import cost_band, score_result, summarise
from claims_poc.processor import ClaimProcessor, compose_briefing
from claims_poc.rag import PolicyRecord, RetrievedChunk, parse_policy, schedule_text
from claims_poc.validator import ClaimValidator

DATA = Path(__file__).resolve().parent.parent / "data"
TRAVEL = (DATA / "policies" / "POL-300552.md").read_text(encoding="utf-8")
_, _SECTIONS = parse_policy(TRAVEL)
SECTIONS = dict(_SECTIONS)


class CitationTests(unittest.TestCase):
    def test_nonexistent_heading_is_error(self):
        report = check_citations([Citation("Coverage", "covered")], SECTIONS, SECTIONS)
        self.assertEqual(len(report.errors), 1)
        self.assertIn("not a section", report.errors[0].message)

    def test_invented_quote_rejected(self):
        # v1.0 failure: Nova Micro said medical treatment was excluded. The Exclusions section was
        # retrieved, so a heading check passes; only the quote check catches it.
        report = check_citations([Citation("Exclusions", "medical treatment is not covered")], SECTIONS, SECTIONS)
        self.assertEqual([i.severity for i in report.issues], ["error"])
        self.assertIn("not in that section", report.issues[0].message)

    def test_real_quote_accepted_across_line_wraps(self):
        quote = "Electronics count as single items. Theft must be reported to local police within 24 hours"
        self.assertEqual(check_citations([Citation("Baggage and Personal Items", quote)], SECTIONS, SECTIONS).issues, [])

    def test_curly_quotes_and_case_are_normalised(self):
        quote = "travel to destinations with a government \u201cdo not travel\u201d advisory"
        self.assertEqual(check_citations([Citation("exclusions", quote)], SECTIONS, SECTIONS).issues, [])
        self.assertEqual(normalise("  A\n  b\u2014c. "), "a b-c")

    def test_existing_but_unretrieved_section_is_warning(self):
        retrieved = {k: v for k, v in SECTIONS.items() if k != "Emergency Medical"}
        quote = "Emergency medical and hospital treatment abroad is covered"
        report = check_citations([Citation("Emergency Medical", quote)], retrieved, SECTIONS)
        self.assertEqual([i.severity for i in report.issues], ["warning"])

    def test_heading_with_policy_suffix_as_shown_in_excerpts(self):
        # v1.1 first run: Haiku cited "Exclusions (POL-300552)", copying the excerpt label.
        report = check_citations([Citation("Exclusions (POL-300552)", "unattended baggage")], SECTIONS, SECTIONS)
        self.assertEqual(report.issues, [])
        report = check_citations([Citation("Coverage (POL-300552)", "x")], SECTIONS, SECTIONS)
        self.assertIn("not a section", report.errors[0].message)

    def test_missing_citations_and_quotes_are_errors(self):
        self.assertEqual(len(check_citations([], SECTIONS, SECTIONS).errors), 1)
        self.assertEqual(len(check_citations([Citation("Exclusions", "")], SECTIONS, SECTIONS).errors), 1)

    def test_schedule_is_citable(self):
        schedule = schedule_text(TRAVEL)
        self.assertIn("Coverage Limit: $5,000", schedule)
        sections = dict(SECTIONS, **{SCHEDULE_HEADING: schedule})
        report = check_citations([Citation(SCHEDULE_HEADING, "Coverage Limit: $5,000")], sections, sections)
        self.assertEqual(report.issues, [])

    def test_refusal_needs_a_verified_quote(self):
        self.assertFalse(supports_refusal([Citation("Exclusions", "invented words")], SECTIONS))
        self.assertTrue(supports_refusal([Citation("Exclusions", "unattended baggage")], SECTIONS))


class RandPolicyTests(unittest.TestCase):
    def test_rand_amounts_and_excess_label(self):
        doc = ("Policy Number: POL-400118\nPolicy Type: home\nPolicyholder: T Nkosi\n"
               "Coverage Period: 2026-03-01 to 2027-02-28\nCoverage Limit: R850,000\nExcess: R3,500\n\n"
               "## Exclusions\nWear and tear.\n")
        record, _ = parse_policy(doc)
        self.assertEqual((record.coverage_limit, record.deductible), (850000.0, 3500.0))


def _row(model, cost, flagged=(), expected=(), verdict_ok=True, hard=False, escalated=False, citation_errors=0):
    truth = {"fields": {f: "x" for f in ("claimant_name", "policy_number", "incident_date", "claim_type")} |
             {"claim_amount": 1}, "expected_verdict": "V" if verdict_ok else "W",
             "expected_flags": list(expected), "hard": hard}
    result = {"fields": {**truth["fields"]}, "verdict": "V",
              "extraction_issues": [{"field": f, "severity": "warning", "message": ""} for f in flagged],
              "citation_issues": [{"field": "citations", "severity": "error", "message": ""}] * citation_errors,
              "retrieved_sections": []}
    return {"model": model, "cost_usd": cost, "escalated": escalated, "summary_issues": [],
            "latency_ms": 100, "input_tokens": 10, "output_tokens": 5, "score": score_result(result, truth)}


class FlagScoringTests(unittest.TestCase):
    def test_unexpected_flag_is_not_a_pass(self):
        s = _row("m", 0, flagged=["incident_date"])["score"]
        self.assertFalse(s["flags_ok"])
        self.assertEqual((s["flag_tp"], s["flag_fp"], s["flag_fn"]), (0, 1, 0))

    def test_extra_flag_alongside_expected_one(self):
        s = _row("m", 0, flagged=["claim_amount", "claim_type"], expected=["claim_amount"])["score"]
        self.assertFalse(s["flags_ok"])
        self.assertEqual((s["flag_tp"], s["flag_fp"]), (1, 1))

    def test_missed_flag(self):
        s = _row("m", 0, expected=["claim_amount"])["score"]
        self.assertFalse(s["flags_ok"])
        self.assertEqual(s["flag_fn"], 1)

    def test_precision_and_recall_micro_averaged(self):
        rows = [_row("m", 0, flagged=["a", "b"], expected=["a"]), _row("m", 0, expected=["c"]), _row("m", 0)]
        t = summarise(rows)[0]
        self.assertAlmostEqual(t["flag_precision"], 1 / 2)
        self.assertAlmostEqual(t["flag_recall"], 1 / 2)
        self.assertAlmostEqual(t["flags_exact"], 1 / 3)

    def test_no_flags_anywhere_gives_none_not_zero_division(self):
        t = summarise([_row("m", 0), _row("m", 0)])[0]
        self.assertIsNone(t["flag_precision"])
        self.assertIsNone(t["flag_recall"])
        self.assertEqual(t["flags_exact"], 1.0)

    def test_hard_claims_and_citations_reported_separately(self):
        rows = [_row("m", 0, hard=True, verdict_ok=False), _row("m", 0, hard=True), _row("m", 0, citation_errors=2)]
        t = summarise(rows)[0]
        self.assertEqual(t["hard_claims"], 2)
        self.assertAlmostEqual(t["hard_verdict_agreement"], 0.5)
        self.assertAlmostEqual(t["citations_valid"], 2 / 3)


class CostBandTests(unittest.TestCase):
    def rows(self):
        return ([_row("nova-micro", c) for c in (8.0e-5, 7.1e-5)] +
                [_row("nova-micro -> haiku-4.5 (all)", c, escalated=True) for c in (1.6e-3, 1.716e-3)] +
                [_row("nova-micro -> haiku-4.5", 8.0e-5), _row("nova-micro -> haiku-4.5", 1.658e-3, escalated=True)] +
                [_row("haiku-4.5", c) for c in (3.8e-3, 3.84e-3)])

    def test_band_runs_between_measured_ends(self):
        band = cost_band(self.rows(), "nova-micro", "haiku-4.5")
        costs = [p["cost_per_claim_usd"] for p in band["points"]]
        self.assertAlmostEqual(costs[0], 7.55e-5)
        self.assertAlmostEqual(costs[-1], 1.658e-3)
        self.assertEqual(costs, sorted(costs))
        self.assertAlmostEqual(band["observed_escalation_rate"], 0.5)

    def test_saving_against_strong_model_only(self):
        band = cost_band(self.rows(), "nova-micro", "haiku-4.5")
        self.assertTrue(all(p["saving_vs_strong_only"] > 0 for p in band["points"]))
        self.assertAlmostEqual(band["points"][-1]["saving_vs_strong_only"], 1 - 1.658e-3 / 3.82e-3)

    def test_no_band_without_measured_escalate_all_runs(self):
        rows = [r for r in self.rows() if "(all)" not in r["model"]]
        self.assertIsNone(cost_band(rows, "nova-micro", "haiku-4.5"))


# ---------- the cascade, end to end with fakes ----------

@dataclass
class FakeCall:
    model: str
    tool_input: dict | None
    text: str = ""
    input_tokens: int = 100
    output_tokens: int = 50
    latency_ms: int = 10

    @property
    def cost_usd(self):
        return 0.001 if self.model == "haiku-4.5" else 0.0001


class FakeInvoker:
    def __init__(self, fields, briefings):
        self.fields, self.briefings, self.models = fields, briefings, []

    def invoke(self, model, *, user, system=None, max_tokens=800, temperature=0.0, tool=None):
        self.models.append((tool.name, model))
        if tool.name == "record_claim":
            return FakeCall(model, dict(self.fields))
        return FakeCall(model, self.briefings[model])


class FakeS3:
    def get_object(self, Bucket, Key):
        return {"Body": io.BytesIO(b"claim text")}


class FakeBedrock:
    def apply_guardrail(self, **_):
        return {"action": "NONE", "assessments": []}


class FakeRetriever:
    def __init__(self):
        self.record, sections = parse_policy(TRAVEL)
        self.sections = dict(sections)

    def get_policy(self, number):
        return self.record if number == "POL-300552" else None

    def get_schedule(self, number):
        return schedule_text(TRAVEL)

    def sections_for(self, number):
        return dict(self.sections)

    def retrieve_multi(self, queries, number, k_per_query=2, k=4):
        return [RetrievedChunk("POL-300552", h, t, 0.5) for h, t in self.sections.items()]


CLEAN = {"claimant_name": "Priya Raman", "policy_number": "POL-300552", "incident_date": "2026-07-22",
         "claim_amount": 900.0, "claim_type": "travel", "incident_description": "Suitcase left unattended and stolen."}


def briefing(verdict, section, quote):
    return {"verdict": verdict, "incident": "Bag stolen.", "assessment": "See clause.",
            "citations": [{"section": section, "quote": quote}], "next_action": "Decide."}


def processor(invoker):
    return ClaimProcessor(s3=FakeS3(), bedrock_runtime=FakeBedrock(), bucket="b", guardrail_id="g",
                          guardrail_version="1", invoker=invoker, retriever=FakeRetriever(),
                          validator=ClaimValidator(today=date(2026, 12, 31)))


class CascadeTests(unittest.TestCase):
    def test_clean_claim_with_good_citation_stays_on_small_model(self):
        inv = FakeInvoker(CLEAN, {"nova-micro": briefing("LIKELY NOT COVERED", "Exclusions", "unattended baggage")})
        r = processor(inv).process("k", "nova-micro", "haiku-4.5")
        self.assertFalse(r.escalated)
        self.assertEqual(r.verdict, "LIKELY NOT COVERED")
        self.assertEqual(r.citation_issues, [])
        self.assertEqual([c["stage"] for c in r.calls], ["extract", "brief"])

    def test_fabricated_citation_escalates(self):
        inv = FakeInvoker(CLEAN, {
            "nova-micro": briefing("LIKELY NOT COVERED", "Exclusions", "theft is never covered"),
            "haiku-4.5": briefing("LIKELY NOT COVERED", "Exclusions", "unattended baggage"),
        })
        r = processor(inv).process("k", "nova-micro", "haiku-4.5")
        self.assertTrue(r.escalated)
        self.assertEqual(r.escalation_reason, "citation_check")
        self.assertEqual(r.summary_model, "haiku-4.5")
        self.assertEqual([c["stage"] for c in r.calls], ["extract", "brief", "brief_escalated"])
        self.assertAlmostEqual(r.cost_usd, 0.0001 + 0.0001 + 0.001)

    def test_unverified_refusal_is_downgraded_without_a_cascade(self):
        inv = FakeInvoker(CLEAN, {"nova-micro": briefing("LIKELY NOT COVERED", "Exclusions", "theft is never covered")})
        r = processor(inv).process("k", "nova-micro")
        self.assertEqual(r.verdict, "NEEDS REVIEW")
        self.assertTrue(r.verdict_overridden)
        self.assertTrue(r.summary.startswith("NEEDS REVIEW."))

    def test_rule_flags_and_forced_escalation(self):
        good = briefing("NEEDS REVIEW", SCHEDULE_HEADING, "Coverage Limit: $5,000")
        inv = FakeInvoker(dict(CLEAN, claim_amount=6800.0), {"haiku-4.5": good})
        r = processor(inv).process("k", "nova-micro", "haiku-4.5")
        self.assertEqual((r.escalated, r.escalation_reason), (True, "rule_flags"))
        inv = FakeInvoker(CLEAN, {"haiku-4.5": good})
        r = processor(inv).process("k", "nova-micro", "haiku-4.5", force_escalate=True)
        self.assertEqual((r.escalated, r.escalation_reason), (True, "forced"))

    def test_compose_leads_with_verdict(self):
        text = compose_briefing(briefing("LIKELY COVERED", "Baggage and Personal Items", "x"), "LIKELY COVERED")
        self.assertTrue(text.startswith("LIKELY COVERED. Bag stolen."))
        self.assertIn("Policy sections: Baggage and Personal Items", text)


if __name__ == "__main__":
    unittest.main()
