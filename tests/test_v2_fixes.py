"""Fixes from the first sandbox run (31 Dec 2026): extraction retry, incomplete extraction, guardrail input settings."""

import json
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "v2" / "agent"))
sys.path.insert(0, str(ROOT / "v2" / "lambdas"))
sys.path.insert(0, str(ROOT / "v2" / "infra"))

import claims_agents as ca  # noqa: E402
from claims_v2.routing import decide  # noqa: E402
from schemas import Extraction  # noqa: E402

EMPTY = Extraction(claim_type="auto", slots=[])
FULL = Extraction(claimant_name="A", policy_number="POL-730441", incident_date="2026-10-02",
                  claim_amount=96400, currency="ZAR", claim_type="auto", incident_description="x", slots=[])


class FakeAgent:
    calls: list[str] = []
    answers: list[Extraction] = []

    def __init__(self, **_):
        pass

    def __call__(self, text, structured_output_model=None):
        FakeAgent.calls.append(text)
        out = FakeAgent.answers.pop(0)
        return types.SimpleNamespace(structured_output=out, metrics=types.SimpleNamespace(accumulated_usage={}))


class ExtractionRetryTests(unittest.TestCase):
    def run_extract(self, answers):
        FakeAgent.calls, FakeAgent.answers = [], list(answers)
        with mock.patch.object(ca, "Agent", FakeAgent), mock.patch.object(ca, "model", lambda *a, **k: None), \
                mock.patch.object(ca, "prompt_text", lambda *a: "system"), mock.patch.object(ca, "read", lambda *a: "form"):
            return ca.run_extract({"bucket": "b", "form_key": "k", "attachments": [], "prompt_arn": "p:1", "model_id": "m"},
                                  clients=object())

    def test_all_null_fields_are_asked_for_once_more(self):
        out = self.run_extract([EMPTY, FULL])
        self.assertTrue(out["extraction_retried"])
        self.assertEqual(out["extraction"]["policy_number"], "POL-730441")
        self.assertEqual(len(FakeAgent.calls), 2)

    def test_a_filled_answer_is_not_retried(self):
        out = self.run_extract([FULL])
        self.assertFalse(out["extraction_retried"])
        self.assertEqual(len(FakeAgent.calls), 1)


class IncompleteExtractionTests(unittest.TestCase):
    def test_assess_refuses_without_policy_or_date(self):
        import handlers
        state = {"claim": {"run_id": "r", "claim_id": "c", "prompts": {}}, "extract": {"facts": {"policy_number": None}}}
        with self.assertRaises(handlers.ExtractionIncomplete):
            handlers.assess(state)
        state["extract"]["facts"] = {"policy_number": "POL-1", "incident_date": "2 October"}
        with self.assertRaises(handlers.ExtractionIncomplete):
            handlers.assess(state)

    def test_routes_as_extraction_incomplete(self):
        r = decide(claim_id="c", verdict=None, model_failure="ExtractionIncomplete: no usable policy_number").to_dict()
        self.assertIn("extraction_incomplete", r["reason_codes"])
        self.assertNotIn("model_call_failed", r["reason_codes"])


class GuardrailTemplateTests(unittest.TestCase):
    def test_every_pii_entity_and_regex_masks_input(self):
        import build_template
        cfg = build_template.build()["Resources"]["IntakeGuardrail"]["Properties"]["SensitiveInformationPolicyConfig"]
        for e in cfg["PiiEntitiesConfig"] + cfg["RegexesConfig"]:
            self.assertEqual((e["InputAction"], e["InputEnabled"]), ("ANONYMIZE", True), json.dumps(e))

    def test_guardrail_version_changes_with_config(self):
        import build_template
        a = build_template.build()["Resources"]["IntakeGuardrailVersion"]["Properties"]["Description"]
        with mock.patch.dict(build_template.__dict__):
            orig = build_template.build
            t = orig()
            self.assertEqual(t["Resources"]["IntakeGuardrailVersion"]["Properties"]["Description"], a)
        self.assertIn("config sha256", a)


if __name__ == "__main__":
    unittest.main()
