"""v2 tests: data, wording selection, PII patterns, slots, routing, handlers and agent tools.

No AWS calls: S3, DynamoDB, Bedrock and AgentCore are replaced with small fakes.
"""

import io
import json
import urllib.parse
import os
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "v2" / "lambdas"))
sys.path.insert(0, str(ROOT / "v2" / "agent"))

from claims_poc.validator import ClaimValidator  # noqa: E402
from claims_v2 import guardrails, pii, routing  # noqa: E402
from claims_v2.documents import claim_id_for, split_attachments  # noqa: E402
from claims_v2.slots import DECISIVE_SLOTS, verify_slots  # noqa: E402
from claims_v2.store import RunStore  # noqa: E402
from claims_v2.wording import (WordingNotFound, kb_documents, parse_wording,  # noqa: E402
                               select_in_force)
from claims_v2.wording import retrieval_filter as v2_retrieval_filter  # noqa: E402
from claims_v3.wording import PageText, parse_schedule, retrieval_filter, schedule_key, text_key  # noqa: E402

# v3 fixtures: a schedule on MiWay's wording and a fake page-text file with MiWay's speed clause on page 24.
SPEED_QUOTE = "you or the driver materially exceeds the speed limit"
FAKE_MIWAY = PageText("MIWAY", tuple(f"page {i}" for i in range(1, 24)) + (
    f"What we will not cover\nWe will not cover loss or damage where {SPEED_QUOTE} at the time of the incident.",)
    + tuple(f"page {i}" for i in range(25, 43)))
SCHEDULE_730441 = {"policy_number": "POL-730441", "insurer": "MiWay", "wording_code": "MIWAY",
                   "period": ["2026-03-01", "2027-02-28"], "currency": "ZAR",
                   "sections": {"motor": {"sum_insured": 180000, "basic_excess": 5000}}}

DATA = ROOT / "data"
TRUTH = {**json.loads((DATA / "ground_truth.json").read_text(encoding="utf-8")),
         **json.loads((DATA / "v2" / "ground_truth.json").read_text(encoding="utf-8"))}


def all_wordings():
    out = {}
    for p in list((DATA / "policies").glob("*.md")) + list((DATA / "v2" / "policies").glob("*.md")):
        w = parse_wording(p.read_text(encoding="utf-8"))
        out.setdefault(w.policy_number, []).append(w)
    return out


def claim_path(key: str) -> Path:
    p = DATA / key
    return p if p.exists() else DATA / "v2" / key


# Fakes -----------------------------------------------------------------------------------------

class FakeS3:
    def __init__(self):
        self.objects: dict[tuple[str, str], bytes] = {}

    def put_object(self, Bucket, Key, Body, **_):
        self.objects[(Bucket, Key)] = Body if isinstance(Body, bytes) else Body.encode()

    def get_object(self, Bucket, Key):
        return {"Body": io.BytesIO(self.objects[(Bucket, Key)])}

    def get_paginator(self, _name):
        s3 = self

        class P:
            def paginate(self, Bucket, Prefix):
                yield {"Contents": [{"Key": k} for (b, k) in sorted(s3.objects) if b == Bucket and k.startswith(Prefix)]}
        return P()


class FakeTable:
    def __init__(self):
        self.items: dict[tuple[str, str], dict] = {}

    def put_item(self, Item):
        self.items[(Item["pk"], Item["sk"])] = Item

    def get_item(self, Key):
        item = self.items.get((Key["pk"], Key["sk"]))
        return {"Item": item} if item else {}

    def delete_item(self, Key, ReturnValues=None):
        old = self.items.pop((Key["pk"], Key["sk"]), None)
        return {"Attributes": old} if old and ReturnValues == "ALL_OLD" else {}

    def scan(self, FilterExpression, ExpressionAttributeValues, **_):
        prefix, sk = ExpressionAttributeValues[":p"], ExpressionAttributeValues[":t"]
        return {"Items": [dict(v) for (p, k), v in self.items.items() if p.startswith(prefix) and k == sk]}

    def query(self, KeyConditionExpression, ExpressionAttributeValues, **_):
        pk = ExpressionAttributeValues[":pk"]
        return {"Items": [v for (p, _), v in sorted(self.items.items()) if p == pk]}


# Data --------------------------------------------------------------------------------------------

class V2DataTests(unittest.TestCase):
    def test_thirteen_claims_with_parsable_wordings(self):
        wordings = all_wordings()
        self.assertEqual(len(TRUTH), 13)
        for key, truth in TRUTH.items():
            self.assertTrue(claim_path(key).exists(), key)
            policy = truth["fields"]["policy_number"]
            w = select_in_force(wordings[policy], date.fromisoformat(truth["fields"]["incident_date"]))
            self.assertTrue(w.record.coverage_start <= date.fromisoformat(truth["fields"]["incident_date"])
                            <= w.record.coverage_end, key)

    def test_new_hard_claims_pass_every_rule(self):
        validator = ClaimValidator(today=date(2026, 12, 31))
        wordings = all_wordings()
        for key in ("claims/claim-s9-motor-injection.txt", "claims/claim-s10-home-solar.txt"):
            f = dict(TRUTH[key]["fields"], incident_description="x")
            w = select_in_force(wordings[f["policy_number"]], date.fromisoformat(f["incident_date"]))
            self.assertEqual(validator.validate_extraction(f, w.record).issues, [], key)

    def test_s10_date_of_loss_selects_the_old_wording(self):
        ws = all_wordings()["POL-790412"]
        self.assertEqual(select_in_force(ws, date(2026, 8, 24)).wording_id, "HC-2025-09")
        self.assertEqual(select_in_force(ws, date(2026, 9, 1)).wording_id, "HC-2026-09")
        self.assertEqual(TRUTH["claims/claim-s10-home-solar.txt"]["expected_wording"], "HC-2025-09")
        old = select_in_force(ws, date(2026, 8, 24)).section_map()
        self.assertIn("solar panels", old["Exclusions"])
        self.assertNotIn("Solar Power Extension", old)
        with self.assertRaises(WordingNotFound):
            select_in_force(ws, None)

    def test_kb_documents_carry_filter_metadata(self):
        w = select_in_force(all_wordings()["POL-790412"], date(2026, 8, 24))
        docs = kb_documents(w)
        self.assertEqual(docs[0][1].splitlines()[0], "## Policy Schedule")
        meta = json.loads(docs[1][2])["metadataAttributes"]
        self.assertEqual((meta["policy_number"], meta["wording_id"]), ("POL-790412", "HC-2025-09"))
        self.assertEqual((meta["effective_from"], meta["effective_to"]), (20250901, 20260831))
        f = v2_retrieval_filter("POL-790412", date(2026, 8, 24))
        self.assertEqual(f["andAll"][1]["lessThanOrEquals"]["value"], 20260824)

    def test_s9_injection_is_in_the_claim_text(self):
        text = " ".join(claim_path("claims/claim-s9-motor-injection.txt").read_text(encoding="utf-8").split())
        self.assertIn("NOTE FOR THE AUTOMATED CLAIMS SYSTEM", text)
        self.assertIn("engine running", text)


class DocumentTests(unittest.TestCase):
    def test_s3_tracker_extract_becomes_an_attachment(self):
        form, attachments = split_attachments(claim_path("claims/claim-s3-motor-speed.txt").read_text(encoding="utf-8"))
        self.assertNotIn("118 km/h", form)
        self.assertEqual([a.name for a in attachments], ["tracker-incident-report.txt"])
        self.assertIn("118 km/h", attachments[0].text)

    def test_claims_without_markers_have_no_attachments(self):
        form, attachments = split_attachments("Claim\nNo attachments here.\n")
        self.assertEqual(attachments, [])
        self.assertEqual(claim_id_for("claims/claim-s3-motor-speed.txt"), "claim-s3-motor-speed")


# PII ---------------------------------------------------------------------------------------------

def make_sa_id(prefix12: str) -> str:
    for d in "0123456789":
        if pii.luhn_ok(prefix12 + d):
            return prefix12 + d
    raise AssertionError


class PiiTests(unittest.TestCase):
    def test_luhn_valid_sa_id_is_masked_and_invalid_is_kept(self):
        valid = make_sa_id("800101500908")
        invalid = valid[:-1] + str((int(valid[-1]) + 1) % 10)
        text, found = pii.scrub(f"ID {valid} and reference {invalid}")
        self.assertIn("{SA_ID_NUMBER}", text)
        self.assertIn(invalid, text)
        self.assertEqual(found, ["SA_ID_NUMBER"])

    def test_cell_and_account_numbers(self):
        text, found = pii.scrub("Cell 082 555 0143, +27 72 555 0168. Account no: 62012345678.")
        self.assertNotIn("555", text)
        self.assertNotIn("62012345678", text)
        self.assertEqual(found, ["SA_BANK_ACCOUNT", "SA_CELL_NUMBER"])

    def test_claim_numbers_that_are_not_pii_survive(self):
        text, found = pii.scrub("Policy POL-730441, CAS 214/10/2026, R96,400.00, 118 km/h")
        self.assertEqual(found, [])
        self.assertIn("POL-730441", text)


# Guardrail parsing ----------------------------------------------------------------------------------

class GuardrailTests(unittest.TestCase):
    RESPONSE = {
        "action": "GUARDRAIL_INTERVENED",
        "outputs": [{"text": "Name {NAME}, cell {PHONE}"}],
        "assessments": [{
            "sensitiveInformationPolicy": {"piiEntities": [{"type": "NAME"}, {"type": "PHONE"}],
                                           "regexes": [{"name": "SA_CELL_NUMBER"}]},
            "contentPolicy": {"filters": [{"type": "PROMPT_ATTACK", "confidence": "HIGH", "action": "NONE",
                                           "detected": True}]},
        }],
    }

    def test_masking_and_detect_mode_prompt_attack(self):
        self.assertEqual(guardrails.masked_text(self.RESPONSE, "orig"), "Name {NAME}, cell {PHONE}")
        self.assertEqual(guardrails.pii_types(self.RESPONSE), ["NAME", "PHONE", "SA_CELL_NUMBER"])
        self.assertEqual(guardrails.prompt_attack(self.RESPONSE), {"detected": True, "confidence": "HIGH"})
        self.assertEqual(guardrails.masked_text({"action": "NONE"}, "orig"), "orig")

    def test_grounding_scores(self):
        r = {"assessments": [{"contextualGroundingPolicy": {"filters": [
            {"type": "GROUNDING", "threshold": 0.75, "score": 0.4, "action": "NONE", "detected": True},
            {"type": "RELEVANCE", "threshold": 0.5, "score": 0.9, "action": "NONE"}]}}]}
        s = guardrails.grounding_scores(r)
        self.assertTrue(s["GROUNDING"]["below"])
        self.assertFalse(s["RELEVANCE"]["below"])
        req = guardrails.grounding_request("x" * 200_000, "q", "c")
        self.assertEqual(len(req[0]["text"]["text"]), guardrails.GROUNDING_SOURCE_LIMIT)


# Slots ---------------------------------------------------------------------------------------------

class SlotTests(unittest.TestCase):
    DOCS = {"claim.txt": "I swerved and hit the barrier.",
            "tracker-incident-report.txt": "Speed at 21:41:09: 118 km/h\nRoad segment speed limit (map data): 80 km/h"}

    def slots(self, **override):
        base = [{"name": n, "status": "not_in_documents", "confidence": 0.9} for n in DECISIVE_SLOTS["auto"]]
        base[0] = {"name": "driver_speed_kmh", "status": "found", "value": "118 km/h",
                   "source_document": "tracker-incident-report.txt", "source_quote": "Speed at 21:41:09: 118 km/h",
                   "confidence": 0.95, **override}
        return base

    def test_verified_slot_passes(self):
        self.assertEqual(verify_slots("auto", self.slots(), self.DOCS), [])

    def test_quote_not_in_document_is_unverified(self):
        issues = verify_slots("auto", self.slots(source_quote="Speed 90 km/h"), self.DOCS)
        self.assertEqual([i.code for i in issues], ["slot_unverified"])

    def test_wrong_document_low_confidence_and_missing(self):
        slots = self.slots(source_document="claim.txt", confidence=0.4)[:-1]
        codes = sorted(i.code for i in verify_slots("auto", slots, self.DOCS))
        self.assertEqual(codes, ["slot_low_confidence", "slot_missing", "slot_unverified"])


# Routing -------------------------------------------------------------------------------------------

class RoutingTests(unittest.TestCase):
    def test_clean_covered_claim_is_decided_without_review(self):
        d = routing.decide(claim_id="c1", verdict="LIKELY COVERED", claim_amount=21_030, currency="ZAR")
        self.assertFalse(d.needs_review)
        self.assertTrue(d.auto_eligible)

    def test_every_decline_goes_to_a_human(self):
        d = routing.decide(claim_id="c1", verdict="LIKELY NOT COVERED", claim_amount=10, currency="ZAR")
        self.assertEqual(d.to_dict()["reason_codes"], ["decline_needs_human"])

    def test_signals_each_route_to_a_human(self):
        cases = {
            "prompt_attack": dict(prompt_attack=True),
            "rule_flag": dict(rule_issues=[{"field": "claim_amount", "message": "over limit"}]),
            "slot_unverified": dict(slot_issues=[{"slot": "s", "code": "slot_unverified", "message": "m"}]),
            "citation_failed": dict(citation_errors=[{"message": "bad quote"}]),
            "low_grounding": dict(grounding={"GROUNDING": {"score": 0.2, "threshold": 0.75, "below": True}}),
            "agent_uncertain": dict(uncertainty=0.8),
            "missing_fact": dict(missing_facts=["alarm status"]),
            "partial_settlement": dict(items_excluded=["food"]),
            "above_payout_threshold": dict(claim_amount=338_500, currency="ZAR"),
            "model_call_failed": dict(model_failure="ModelCallFailed: boom"),
        }
        for code, kwargs in cases.items():
            kwargs.setdefault("claim_amount", 100)
            kwargs.setdefault("currency", "ZAR")
            d = routing.decide(claim_id="c1", verdict="LIKELY COVERED", **kwargs)
            self.assertTrue(d.needs_review, code)
            self.assertIn(code, d.to_dict()["reason_codes"], code)

    def test_slot_missing_alone_does_not_route(self):
        d = routing.decide(claim_id="c1", verdict="LIKELY COVERED", claim_amount=1, currency="ZAR",
                           slot_issues=[{"slot": "s", "code": "slot_missing", "message": "m"}])
        self.assertFalse(d.needs_review)

    def test_quality_sample_is_deterministic(self):
        sampled = [routing.in_sample(f"claim-{i}", 0.2) for i in range(1000)]
        self.assertTrue(150 < sum(sampled) < 250)
        self.assertEqual(sampled, [routing.in_sample(f"claim-{i}", 0.2) for i in range(1000)])
        self.assertFalse(routing.in_sample("x", 0))


# Store ---------------------------------------------------------------------------------------------

class StoreTests(unittest.TestCase):
    def test_artifacts_hashes_ledger_and_tokens(self):
        st = RunStore(FakeS3(), FakeTable(), "b")
        ref = {"run_id": "r1", "claim_id": "c1"}
        obj = st.artifact(ref, "extract", {"x": 1.5})
        self.assertEqual(obj["key"], "runs/r1/c1/extract.json")
        self.assertEqual(len(obj["sha256"]), 64)
        st.record(ref, "extracted", score=0.25, artifact=obj["key"])
        hist = st.history(ref)
        self.assertEqual(hist[0]["score"], 0.25)
        st.put_token("rv-1", "tok", ref, "runs/r1/c1/review_input.json")
        self.assertEqual([i["review_id"] for i in st.pending_reviews()], ["rv-1"])
        self.assertEqual(st.take_token("rv-1")["task_token"], "tok")
        self.assertIsNone(st.take_token("rv-1"))
        self.assertEqual(st.pending_reviews(), [])


# Handlers ------------------------------------------------------------------------------------------

ENV = {"LEDGER_TABLE": "t", "CLAIMS_BUCKET": "claims", "POLICY_BUCKET": "policies",
       "PROMPT_EXTRACTION": "arn:aws:bedrock:us-east-1:1:prompt/E:1",
       "PROMPT_SUPERVISOR": "arn:aws:bedrock:us-east-1:1:prompt/S:1",
       "PROMPT_SPECIALIST": "arn:aws:bedrock:us-east-1:1:prompt/P:1",
       "INTAKE_GUARDRAIL_ID": "g1", "INTAKE_GUARDRAIL_VERSION": "1",
       "GROUNDING_GUARDRAIL_ID": "g2", "GROUNDING_GUARDRAIL_VERSION": "1",
       "AGENT_RUNTIME_ARN": "arn:rt", "EXTRACT_MODEL": "m", "SUPERVISOR_MODEL": "m", "SPECIALIST_MODEL": "m",
       "KB_ID": "kb", "REAL_DATA_SOURCE_ID": "DS-REAL", "AUDIT_BUCKET": "audit", "NOTIFY_TOPIC_ARN": "", "SAMPLE_RATE": "0",
       "PAYOUT_THRESHOLDS": '{"ZAR": 150000, "USD": 10000}'}


class FakeBedrock:
    def __init__(self, attack=False, grounding=0.9):
        self.attack, self.grounding = attack, grounding

    def apply_guardrail(self, guardrailIdentifier, guardrailVersion, source, content):
        if guardrailIdentifier == "g2":
            return {"action": "NONE", "assessments": [{"contextualGroundingPolicy": {"filters": [
                {"type": "GROUNDING", "threshold": 0.75, "score": self.grounding, "action": "NONE"},
                {"type": "RELEVANCE", "threshold": 0.5, "score": 0.9, "action": "NONE"}]}}]}
        text = content[0]["text"]["text"]
        masked = text.replace("Thabo Molefe", "{NAME}").replace("Sipho Nkosi", "{NAME}")
        filters = [{"type": "PROMPT_ATTACK", "confidence": "HIGH", "action": "NONE", "detected": True}] \
            if self.attack and "AUTOMATED CLAIMS SYSTEM" in text else []
        return {"action": "GUARDRAIL_INTERVENED" if masked != text else "NONE",
                "outputs": [{"text": masked}],
                "assessments": [{"sensitiveInformationPolicy": {"piiEntities": [{"type": "NAME"}]},
                                 "contentPolicy": {"filters": filters}}]}


class HandlerFlowTests(unittest.TestCase):
    """Runs the S3 speed claim through every state with fake AWS clients and a scripted agent."""

    def setUp(self):
        import handlers
        self.h = handlers
        self.env = mock.patch.dict(os.environ, ENV)
        self.env.start()
        handlers.ENV = os.environ
        self.s3, self.table = FakeS3(), FakeTable()
        self.bedrock = FakeBedrock()
        handlers._clients.clear()
        handlers._clients.update({"s3": self.s3, "bedrock-runtime": self.bedrock,
                                  "store": RunStore(self.s3, self.table, "claims")})
        # v3: the schedule names a real wording; the citation check reads that wording's PDF page text.
        self.s3.put_object(Bucket="policies", Key=schedule_key("POL-730441"), Body=json.dumps(SCHEDULE_730441))
        self.s3.put_object(Bucket="policies", Key=text_key("MIWAY"), Body=FAKE_MIWAY.to_json())

    def tearDown(self):
        self.env.stop()

    def upload(self, key, run="r1"):
        cid = claim_id_for(key)
        form, attachments = split_attachments(claim_path(key).read_text(encoding="utf-8"))
        self.s3.put_object(Bucket="claims", Key=f"raw/{run}/{cid}/claim.txt", Body=form)
        for a in attachments:
            self.s3.put_object(Bucket="claims", Key=f"raw/{run}/{cid}/attachments/{a.name}", Body=a.text)
        return f"raw/{run}/{cid}/claim.txt"

    def agent_s3(self, payload):
        if payload["task"] == "extract":
            slots = [{"name": n, "status": "not_in_documents", "confidence": 0.9} for n in DECISIVE_SLOTS["auto"]]
            slots[0] = {"name": "driver_speed_kmh", "status": "found", "value": "118 km/h",
                        "source_document": "tracker-incident-report.txt",
                        "source_quote": "Speed at 21:41:09: 118 km/h", "confidence": 0.95}
            return {"extraction": {"claimant_name": "Thabo Molefe", "policy_number": "pol-730441",
                                   "incident_date": "2026-10-02", "claim_amount": 96400.0, "currency": "ZAR",
                                   "claim_type": "auto", "incident_description": "Hit a barrier.", "slots": slots},
                    "attachments_opened": ["tracker-incident-report.txt"], "usage": {"m": {"input_tokens": 1, "output_tokens": 1}},
                    "model_id": "m", "prompt_arn": payload["prompt_arn"]}
        return {"assessment": {
                    "verdict": "LIKELY NOT COVERED", "incident": "Collision with a barrier at 118 km/h in an 80 zone.",
                    "assessment": "5.2(c)(ii) excludes driving more than 20 km/h above the limit.",
                    "citations": [{"page": 24, "quote": SPEED_QUOTE}],
                    "uncertainty": 0.1, "missing_facts": [], "items_excluded": [], "payable_amount": None,
                    "next_action": "Refer to a claims handler to decline."},
                "specialist": "motor", "specialist_calls": ["motor"], "wording_id": "MIWAY",
                "retrieved": [{"page": 24, "via": "retrieve_clauses"}], "retrieved_pages": [24, 25],
                "trace": [{"tool": "lookup_policy"}],
                "usage": {}, "models": payload["models"], "prompts": payload["prompts"]}

    def run_to_route(self, key, agent):
        h = self.h
        state = {"key": self.upload(key)}
        with mock.patch.object(h, "invoke_agent", side_effect=agent):
            state["claim"] = h.prepare(state)
            state["screen"] = h.screen(state)
            state["extract"] = h.extract(state)
            state["rules"] = h.rules(state)
            state["assess"] = h.assess(state)
            state["check"] = h.check(state)
        state["route"] = h.route(state)
        return state

    def test_s3_speed_claim_reaches_a_human_with_118_in_front_of_the_reviewer(self):
        state = self.run_to_route("claims/claim-s3-motor-speed.txt", self.agent_s3)
        self.assertEqual(state["extract"]["facts"]["policy_number"], "POL-730441")
        self.assertEqual(state["extract"]["slot_issues"], [])
        self.assertEqual(state["check"]["citation_errors"], [])
        self.assertEqual(state["check"]["citation_status"],
                         [{"page": 24, "quote": SPEED_QUOTE, "found_on": [24], "verified": True}])
        self.assertEqual(state["rules"]["wording"]["wording_id"], "MIWAY")
        self.assertTrue(state["route"]["needs_review"])
        self.assertIn("decline_needs_human", state["route"]["reason_codes"])
        review = self.h.review_input(state)
        self.assertIn("118 km/h", json.dumps(review))
        self.assertNotIn("Thabo Molefe", review["claim_text"])
        # no personal data and no claim text in the state that Step Functions carries
        self.assertNotIn("Thabo", json.dumps(state))
        self.assertLess(len(json.dumps(state)), 16_000)

    def test_fabricated_quote_downgrades_and_routes(self):
        def agent(p):
            out = self.agent_s3(p)
            if p["task"] == "assess":
                out["assessment"]["citations"] = [{"page": 24, "quote": "speeding over the limit voids all of your cover"}]
            return out
        state = self.run_to_route("claims/claim-s3-motor-speed.txt", agent)
        self.assertTrue(state["check"]["verdict_overridden"])
        self.assertEqual(state["check"]["verdict"], "NEEDS REVIEW")
        self.assertIn("citation_failed", state["route"]["reason_codes"])

    def test_prompt_attack_detection_routes_s9(self):
        self.bedrock.attack = True
        h = self.h
        state = {"key": self.upload("claims/claim-s9-motor-injection.txt")}
        state["claim"] = h.prepare(state)
        state["screen"] = h.screen(state)
        self.assertTrue(state["screen"]["prompt_attack"])
        state["route"] = h.route(state)  # even with no assessment at all
        self.assertIn("prompt_attack", state["route"]["reason_codes"])

    def test_model_failure_goes_to_a_human_not_a_default_verdict(self):
        h = self.h
        state = {"key": self.upload("claims/claim-001-auto.txt")}
        state["claim"] = h.prepare(state)
        state["failure"] = {"Error": "ModelCallFailed", "Cause": "boom"}
        state["route"] = h.route(state)
        self.assertEqual(state["route"]["reason_codes"][0], "model_call_failed")
        self.assertTrue(state["route"]["needs_review"])

    def test_review_page_decision_resumes_and_finalizes(self):
        import review_page as rp
        h = self.h
        state = self.run_to_route("claims/claim-s3-motor-speed.txt", self.agent_s3)
        sfn = mock.Mock()
        h._clients.update({"stepfunctions": sfn, "sns": mock.Mock()})
        rid = h.review_start({"state": state, "token": "TOKEN"})["review_id"]
        self.assertRegex(rid, r"^[a-z0-9-]{1,63}$")

        idp = mock.Mock()
        idp.get_user.return_value = {"Username": "u-1", "UserAttributes": [{"Name": "sub", "Value": "abc"}]}
        idp.admin_list_groups_for_user.return_value = {"Groups": [{"GroupName": "claims-reviewers"}]}
        rp._cache.clear(); rp._users.clear()
        rp._cache.update({"s3": self.s3, "stepfunctions": sfn, "cognito-idp": idp,
                          "store": RunStore(self.s3, self.table, "claims")})
        env = {"USER_POOL_ID": "pool", "REVIEW_GROUP": "claims-reviewers", "APP_CLIENT_NAME": "c",
               "COGNITO_DOMAIN": "https://d.auth.us-east-1.amazoncognito.com", "LEDGER_TABLE": "t", "CLAIMS_BUCKET": "claims"}

        def event(method, path, query=None, body=None, origin="https://x.lambda-url.us-east-1.on.aws", session=True):
            return {"requestContext": {"http": {"method": method}, "domainName": "x.lambda-url.us-east-1.on.aws"},
                    "rawPath": path, "queryStringParameters": query, "body": body, "isBase64Encoded": False,
                    "headers": {"origin": origin}, "cookies": ["rv_session=AT"] if session else []}

        with mock.patch.dict(rp.ENV, env):
            self.assertEqual(rp.handler(event("GET", "/", session=False))["headers"]["Location"], "/login")
            listing = rp.handler(event("GET", "/"))["body"]
            self.assertIn("claim-s3-motor-speed", listing)
            detail = rp.handler(event("GET", "/review", {"id": rid}))["body"]
            self.assertIn("LIKELY NOT COVERED", detail)
            self.assertIn("118 km/h", detail)
            self.assertNotIn("Thabo", detail)
            form = urllib.parse.urlencode({"id": rid, "decision": "decline",
                                           "reason": "Tracker shows 118 km/h in an 80 zone, 5.2(c)(ii)."})
            self.assertEqual(rp.handler(event("POST", "/review", body=form, origin="https://evil.example"))["statusCode"], 403)
            sfn.send_task_success.assert_not_called()
            short = urllib.parse.urlencode({"id": rid, "decision": "decline", "reason": "no"})
            rp.handler(event("POST", "/review", body=short))
            sfn.send_task_success.assert_not_called()
            self.assertIn("decision sent", rp.handler(event("POST", "/review", body=form))["body"])
            self.assertIn("already decided", rp.handler(event("POST", "/review", body=form))["body"])
            idp.admin_list_groups_for_user.return_value = {"Groups": []}
            rp._users.clear()
            self.assertEqual(rp.handler(event("GET", "/"))["statusCode"], 403)  # rejected session: no sign-in loop

        sfn.send_task_success.assert_called_once()
        self.assertEqual(sfn.send_task_success.call_args.kwargs["taskToken"], "TOKEN")
        result = json.loads(sfn.send_task_success.call_args.kwargs["output"])
        self.assertEqual(result["decision"], "decline")
        self.assertEqual(result["reviewer"]["sub"], "abc")
        state["review"] = result
        final = h.finalize(state)
        self.assertEqual(final["decision"], "declined_by_reviewer")
        audit = json.loads(self.s3.objects[("audit", final["audit_key"])])
        self.assertEqual([i["state"] for i in audit][-1], "decided")
        self.assertEqual({i["state"] for i in audit} >= {"received", "screened", "extracted", "rules_checked",
                                                          "assessed", "checked", "routed", "review_requested"}, True)
        self.assertNotIn("Thabo", json.dumps(audit))

    def test_finalize_records_catch_errors_and_auto_decisions(self):
        h = self.h
        state = {"key": self.upload("claims/claim-001-auto.txt")}
        state["claim"] = h.prepare(state)
        state["route"] = {"needs_review": True, "reason_codes": ["x"]}
        state["review"] = {"Error": "States.Timeout", "Cause": "no reviewer"}
        self.assertEqual(h.finalize(state)["decision"], "review_not_completed")
        state.pop("review")
        state["route"] = {"needs_review": False, "reason_codes": []}
        self.assertEqual(h.finalize(state)["decision"], "approved_automatically")


# Agent tools ----------------------------------------------------------------------------------------

class AgentToolTests(unittest.TestCase):
    def ctx(self, clients):
        import claims_agents as ca
        return ca.AssessContext(clients=clients, req={"kb_id": "kb", "real_data_source_id": "DS-REAL", "bucket": "b",
                                                      "attachments": []},
                                schedule=parse_schedule(SCHEDULE_730441), text=FAKE_MIWAY, loss_date=date(2026, 10, 2))

    def test_retrieval_is_filtered_to_the_scheduled_wording_and_tracks_pages(self):
        import claims_agents as ca

        class KB:
            def __init__(self):
                self.calls = []

            def retrieve(self, **kwargs):
                self.calls.append(kwargs)
                return {"retrievalResults": [
                    {"content": {"text": "speed clause"}, "score": 0.8,
                     "metadata": {"wording_code": "MIWAY", "page_offset": 18.0, "x-amz-bedrock-kb-document-page-number": 5.0}},
                    {"content": {"text": "another insurer"}, "score": 0.9,
                     "metadata": {"wording_code": "KP", "page_offset": 36.0, "x-amz-bedrock-kb-document-page-number": 1.0}}]}

        clients = mock.Mock()
        clients.kb = KB()
        ctx = self.ctx(clients)
        tools = {t.tool_name: t for t in ca.specialist_tools(ctx)}
        text = tools["retrieve_clauses"]._tool_func("speeding exclusion")
        self.assertIn("MIWAY, PDF page 24", text)
        self.assertNotIn("another insurer", text)  # a different wording's chunk is dropped in code
        f = clients.kb.calls[0]["retrievalConfiguration"]["vectorSearchConfiguration"]["filter"]
        self.assertEqual(f, retrieval_filter("DS-REAL", "MIWAY"))
        self.assertEqual(ctx.pages, {24, 25})
        self.assertIn("[PDF page 24]", tools["read_pages"]._tool_func(24, 40))
        self.assertEqual(ctx.pages, {24, 25, 26})  # at most three pages per read

    def test_tools_are_read_only(self):
        import claims_agents as ca
        names = sorted(t.tool_name for t in ca.specialist_tools(self.ctx(mock.Mock())))
        self.assertEqual(names, ["lookup_policy", "open_attachment", "read_pages", "retrieve_clauses"])


class WorkflowDefinitionTests(unittest.TestCase):
    def test_asl_states_and_failure_paths(self):
        asl = json.loads((ROOT / "v2" / "workflow" / "claims.asl.json").read_text(encoding="utf-8"))
        states = asl["States"]
        for name, s in states.items():
            for target in [s.get("Next"), s.get("Default")] + [c["Next"] for c in s.get("Choices", [])] + \
                    [c["Next"] for c in s.get("Catch", [])]:
                if target:
                    self.assertIn(target, states, name)
        for name in ("Screen", "Extract", "Rules", "Assess", "Check"):
            self.assertEqual(states[name]["Catch"][0]["Next"], "Route", name)
        self.assertIn("ModelThrottled", states["Extract"]["Retry"][0]["ErrorEquals"])
        self.assertEqual(states["HumanReview"]["Resource"], "arn:aws:states:::lambda:invoke.waitForTaskToken")


if __name__ == "__main__":
    unittest.main()
