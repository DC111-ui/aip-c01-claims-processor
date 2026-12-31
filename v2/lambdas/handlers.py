"""Lambda handlers, one per Step Functions state. Each function has its own IAM role.

Every handler takes the workflow state ($) and returns a small dict. Full outputs go to S3 through
RunStore.artifact; the ledger records each step with keys, hashes, model IDs and prompt versions.
"""

from __future__ import annotations

import json
import math
import os
import re
import uuid
from dataclasses import asdict
from datetime import date
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from claims_poc.citations import (SCHEDULE_HEADING, check_citations, parse_citations,
                                  supports_refusal, verified_sections)
from claims_poc.validator import ClaimValidator
from claims_v2 import guardrails, pii
from claims_v2.documents import sha256
from claims_v2.routing import DEFAULT_THRESHOLDS, decide
from claims_v2.slots import issues_as_dicts, verify_slots
from claims_v2.store import RunStore
from claims_v2.wording import WordingNotFound, parse_wording, select_in_force

ENV = os.environ
_clients: dict[str, Any] = {}


def client(name: str, **kwargs: Any) -> Any:
    if name not in _clients:
        kwargs.setdefault("config", Config(retries={"mode": "adaptive", "max_attempts": 6}))
        _clients[name] = boto3.client(name, **kwargs)
    return _clients[name]


def store() -> RunStore:
    if "store" not in _clients:
        table = boto3.resource("dynamodb").Table(ENV["LEDGER_TABLE"])
        _clients["store"] = RunStore(client("s3"), table, ENV["CLAIMS_BUCKET"])
    return _clients["store"]


class ModelThrottled(Exception):
    """Retried by the state machine with backoff."""


class ModelCallFailed(Exception):
    """Caught by the state machine and routed to a human. Never turned into a verdict."""


def ref_of(state: dict[str, Any]) -> dict[str, str]:
    return {"run_id": state["claim"]["run_id"], "claim_id": state["claim"]["claim_id"]}


# 1. Prepare ----------------------------------------------------------------------------------
_RAW_KEY = re.compile(r"^raw/(?P<run_id>[A-Za-z0-9._-]+)/(?P<claim_id>[A-Za-z0-9._-]+)/claim\.txt$")


def prepare(event: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    key = event["key"]
    m = _RAW_KEY.match(key)
    if not m:
        raise ValueError(f"Unexpected claim key {key!r}")
    st = store()
    ref = {"run_id": m["run_id"], "claim_id": m["claim_id"]}
    prefix = f"raw/{ref['run_id']}/{ref['claim_id']}/"
    options: dict[str, Any] = {}
    if f"{prefix}run.json" in st.list_keys(f"{prefix}run.json"):
        options = st.get_json(f"{prefix}run.json")
    attachments = [{"name": k.rsplit("/", 1)[-1], "key": k}
                   for k in st.list_keys(f"{prefix}attachments/") if k.endswith(".txt")]
    form = st.get_text(key)
    prompts = {
        "extraction": options.get("prompts", {}).get("extraction", ENV["PROMPT_EXTRACTION"]),
        "supervisor": options.get("prompts", {}).get("supervisor", ENV["PROMPT_SUPERVISOR"]),
        "specialist": options.get("prompts", {}).get("specialist", ENV["PROMPT_SPECIALIST"]),
    }
    st.record(ref, "received", raw_key=key, raw_sha256=sha256(form),
              attachments=[{"name": a["name"], "sha256": sha256(st.get_text(a["key"]))} for a in attachments],
              mode=options.get("mode", "live"), prompts=prompts)
    return {**ref, "raw_key": key, "attachments": attachments, "mode": options.get("mode", "live"),
            "prompts": prompts}


# 2. Screen: PII masking and prompt-attack detection --------------------------------------------

def text_units(*texts: str) -> int:
    """Guardrails bill per text unit of up to 1,000 characters, per policy applied."""
    return sum(max(1, math.ceil(len(t) / 1000)) for t in texts if t)


def _mask(text: str) -> tuple[str, list[str], dict[str, Any]]:
    response = client("bedrock-runtime").apply_guardrail(
        guardrailIdentifier=ENV["INTAKE_GUARDRAIL_ID"], guardrailVersion=ENV["INTAKE_GUARDRAIL_VERSION"],
        source="INPUT", content=[{"text": {"text": text}}])
    masked = guardrails.masked_text(response, text)
    masked, extra = pii.scrub(masked)
    return masked, sorted(set(guardrails.pii_types(response)) | set(extra)), guardrails.prompt_attack(response)


def screen(state: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    st, claim = store(), state["claim"]
    ref = ref_of(state)
    base = f"masked/{ref['run_id']}/{ref['claim_id']}/"
    form, types, attack = _mask(st.get_text(claim["raw_key"]))
    attacks = [{"document": "claim.txt", **attack}] if attack["detected"] else []
    form_obj = st.put_text(f"{base}claim.txt", form)
    masked_attachments = []
    for a in claim["attachments"]:
        text, t, at = _mask(st.get_text(a["key"]))
        types = sorted(set(types) | set(t))
        if at["detected"]:
            attacks.append({"document": a["name"], **at})
        obj = st.put_text(f"{base}attachments/{a['name']}", text)
        masked_attachments.append({"name": a["name"], "key": obj["key"], "sha256": obj["sha256"]})
    units = text_units(st.get_text(claim["raw_key"]), *(st.get_text(a["key"]) for a in claim["attachments"]))
    st.record(ref, "screened", masked_key=form_obj["key"], masked_sha256=form_obj["sha256"],
              pii_types=types, prompt_attacks=attacks, guardrail_text_units=units,
              guardrail=f"{ENV['INTAKE_GUARDRAIL_ID']}:{ENV['INTAKE_GUARDRAIL_VERSION']}")
    return {"form_key": form_obj["key"], "attachments": masked_attachments, "pii_types": types,
            "prompt_attack": bool(attacks), "prompt_attacks": attacks}


# Agent calls -----------------------------------------------------------------------------------

def invoke_agent(payload: dict[str, Any]) -> dict[str, Any]:
    agentcore = client("bedrock-agentcore", config=Config(read_timeout=900, retries={"max_attempts": 1}))
    try:
        response = agentcore.invoke_agent_runtime(
            agentRuntimeArn=ENV["AGENT_RUNTIME_ARN"], qualifier="DEFAULT",
            runtimeSessionId=f"claims-{uuid.uuid4().hex}",  # 39 characters; the minimum is 33
            contentType="application/json", accept="application/json",
            payload=json.dumps(payload).encode("utf-8"))
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in ("ThrottlingException", "ServiceQuotaExceededException", "ServiceUnavailableException"):
            raise ModelThrottled(code) from exc
        raise ModelCallFailed(f"{code}: {exc}") from exc
    body = json.loads(response["response"].read())
    if not body.get("ok"):
        err = body.get("error", {})
        if err.get("type") == "throttled":
            raise ModelThrottled(err.get("message", "throttled"))
        raise ModelCallFailed(f"{err.get('name', 'Error')}: {err.get('message', '')}")
    return body["result"]


# 3. Extract ----------------------------------------------------------------------------------
PUBLIC_FIELDS = ("policy_number", "incident_date", "claim_amount", "currency", "claim_type")


def extract(state: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    st, claim = store(), state["claim"]
    ref = ref_of(state)
    result = invoke_agent({
        "task": "extract", "bucket": st.bucket, "form_key": claim["raw_key"],
        "attachments": [{"name": a["name"], "key": a["key"]} for a in claim["attachments"]],
        "prompt_arn": claim["prompts"]["extraction"], "model_id": ENV["EXTRACT_MODEL"],
    })
    fields = result["extraction"]
    if fields.get("policy_number"):
        fields["policy_number"] = str(fields["policy_number"]).strip().upper()
    documents = {"claim.txt": st.get_text(claim["raw_key"])}
    documents.update({a["name"]: st.get_text(a["key"]) for a in claim["attachments"]})
    slot_issues = issues_as_dicts(verify_slots(fields.get("claim_type"), fields.get("slots"), documents))
    obj = st.artifact(ref, "extract", {**result, "slot_issues": slot_issues})
    st.record(ref, "extracted", artifact=obj["key"], artifact_sha256=obj["sha256"],
              model_id=result["model_id"], prompt_arn=result["prompt_arn"], usage=result["usage"],
              attachments_opened=result["attachments_opened"], slot_issues=slot_issues)
    slots = [{k: s.get(k) for k in ("name", "status", "value", "source_document", "confidence")}
             for s in fields.get("slots", [])]
    return {"artifact": obj, "facts": {k: fields.get(k) for k in PUBLIC_FIELDS}, "slots": slots,
            "slot_issues": slot_issues, "attachments_opened": result["attachments_opened"]}


# 4. Rules ------------------------------------------------------------------------------------

def load_wordings(policy_number: str):
    s3, bucket = client("s3"), ENV["POLICY_BUCKET"]
    out = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=f"wordings/{policy_number}/"):
        for o in page.get("Contents", []):
            out.append(parse_wording(s3.get_object(Bucket=bucket, Key=o["Key"])["Body"].read().decode("utf-8")))
    return out


def _loss_date(facts: dict[str, Any]) -> date | None:
    try:
        return date.fromisoformat(str(facts.get("incident_date")))
    except ValueError:
        return None


def rules(state: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    st = store()
    ref = ref_of(state)
    fields = st.get_json(state["extract"]["artifact"]["key"])["extraction"]
    fields = {k: v for k, v in fields.items() if k != "slots"}
    facts = state["extract"]["facts"]
    wording, record = None, None
    validator = ClaimValidator()
    try:
        if facts.get("policy_number"):
            wording = select_in_force(load_wordings(facts["policy_number"]), _loss_date(facts))
            record = wording.record
    except WordingNotFound as exc:
        report = validator.validate_extraction(fields, None)
        report.error("wording", str(exc))
    else:
        report = validator.validate_extraction(fields, record)
    issues = [asdict(i) for i in report.issues]
    w = {"wording_id": wording.wording_id, "effective_from": str(wording.effective_from),
         "effective_to": str(wording.effective_to)} if wording else None
    st.record(ref, "rules_checked", issues=issues, wording=w)
    return {"issues": issues, "notes": report.as_notes(), "wording": w, "valid": report.valid}


# 5. Assess -----------------------------------------------------------------------------------

def assess(state: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    st, claim = store(), state["claim"]
    ref = ref_of(state)
    result = invoke_agent({
        "task": "assess", "bucket": st.bucket, "policy_bucket": ENV["POLICY_BUCKET"], "kb_id": ENV["KB_ID"],
        "form_key": state["screen"]["form_key"],
        "attachments": [{"name": a["name"], "key": a["key"]} for a in state["screen"]["attachments"]],
        "facts": state["extract"]["facts"], "slots": state["extract"]["slots"],
        "rule_notes": state["rules"]["notes"],
        "prompts": {"supervisor": claim["prompts"]["supervisor"], "specialist": claim["prompts"]["specialist"]},
        "models": {"supervisor": ENV["SUPERVISOR_MODEL"], "specialist": ENV["SPECIALIST_MODEL"]},
    })
    a = result["assessment"]
    obj = st.artifact(ref, "assess", result)
    st.record(ref, "assessed", artifact=obj["key"], artifact_sha256=obj["sha256"],
              specialist=result["specialist"], specialist_calls=result["specialist_calls"],
              wording_id=result["wording_id"], models=result["models"], prompts=result["prompts"],
              usage=result["usage"], proposed_verdict=a["verdict"],
              tool_calls=[t["tool"] for t in result["trace"]])
    return {"artifact": obj, "verdict": a["verdict"], "specialist": result["specialist"],
            "uncertainty": a.get("uncertainty"), "missing_facts": a.get("missing_facts", []),
            "items_excluded": a.get("items_excluded", []), "payable_amount": a.get("payable_amount")}


# 6. Check: citations, verdict guard and contextual grounding -------------------------------------

def check(state: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    st = store()
    ref = ref_of(state)
    result = st.get_json(state["assess"]["artifact"]["key"])
    a = result["assessment"]
    facts = state["extract"]["facts"]
    wording = select_in_force(load_wordings(facts["policy_number"]), _loss_date(facts))
    sections = wording.section_map()
    retrieved = {r["heading"]: sections[r["heading"]] for r in result["retrieved"] if r["heading"] in sections}
    retrieved[SCHEDULE_HEADING] = sections.get(SCHEDULE_HEADING, "")
    citations = parse_citations(a.get("citations"))
    report = check_citations(citations, retrieved, sections)
    verdict, overridden = a["verdict"], False
    if verdict == "LIKELY NOT COVERED" and not supports_refusal(citations, sections):
        verdict, overridden = "NEEDS REVIEW", True

    form = st.get_text(state["screen"]["form_key"])
    sources = "\n\n".join(f"### {h}\n{t}" for h, t in retrieved.items()) + f"\n\n### Claim document\n{form}"
    response = client("bedrock-runtime").apply_guardrail(
        guardrailIdentifier=ENV["GROUNDING_GUARDRAIL_ID"], guardrailVersion=ENV["GROUNDING_GUARDRAIL_VERSION"],
        source="OUTPUT",
        content=guardrails.grounding_request(
            sources, "Is this insurance claim covered by the policy wording, and why?",
            f"{verdict}. {a.get('incident', '')} {a.get('assessment', '')}"))
    grounding = guardrails.grounding_scores(response)
    units = text_units(*(c["text"]["text"] for c in guardrails.grounding_request(sources, "q", a.get("assessment", ""))))
    errors = [asdict(i) for i in report.errors]
    warnings = [asdict(i) for i in report.warnings]
    status = [{"section": c.section, "verified": bool(verified_sections([c], sections))} for c in citations]
    st.record(ref, "checked", verdict=verdict, verdict_overridden=overridden, citation_errors=errors,
              citation_warnings=warnings, grounding=grounding, guardrail_text_units=units,
              citations=[{"section": c.section, "quote_sha256": sha256(c.quote)} for c in citations])
    return {"verdict": verdict, "verdict_overridden": overridden, "citation_errors": errors,
            "citation_warnings": warnings, "citation_status": status, "grounding": grounding}


# 7. Route ------------------------------------------------------------------------------------

def route(state: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    st = store()
    ref = ref_of(state)
    failure = state.get("failure")
    facts = (state.get("extract") or {}).get("facts", {})
    assessed = state.get("assess") or {}
    checked = state.get("check") or {}
    thresholds = json.loads(ENV.get("PAYOUT_THRESHOLDS", "null")) or DEFAULT_THRESHOLDS
    decision = decide(
        claim_id=ref["claim_id"],
        verdict=checked.get("verdict", assessed.get("verdict")),
        prompt_attack=bool((state.get("screen") or {}).get("prompt_attack")),
        rule_issues=(state.get("rules") or {}).get("issues"),
        slot_issues=(state.get("extract") or {}).get("slot_issues"),
        citation_errors=checked.get("citation_errors"),
        verdict_overridden=bool(checked.get("verdict_overridden")),
        grounding=checked.get("grounding"),
        uncertainty=assessed.get("uncertainty"),
        missing_facts=assessed.get("missing_facts"),
        items_excluded=assessed.get("items_excluded"),
        claim_amount=facts.get("claim_amount"),
        currency=facts.get("currency"),
        model_failure=(f"{failure.get('Error')}: {str(failure.get('Cause'))[:300]}" if failure else None),
        thresholds=thresholds,
        sample_rate=float(ENV.get("SAMPLE_RATE", "0")),
    ).to_dict()
    st.record(ref, "routed", **decision)
    return decision


# 8. Human review with Amazon A2I -----------------------------------------------------------------

def _mask_short(text: str | None) -> str | None:
    if not text:
        return text
    masked, _, _ = _mask(text)
    return masked


def review_input(state: dict[str, Any]) -> dict[str, Any]:
    st = store()
    screen_ = state.get("screen") or {}
    assessed = state.get("assess")
    a = st.get_json(assessed["artifact"]["key"])["assessment"] if assessed else {}
    checked = state.get("check") or {}
    status = checked.get("citation_status") or []
    slots = []
    if state.get("extract"):
        for s in st.get_json(state["extract"]["artifact"]["key"])["extraction"].get("slots", []):
            if s.get("status") == "found":
                slots.append({"name": s["name"], "value": _mask_short(s.get("value")),
                              "source": s.get("source_document"), "quote": _mask_short(s.get("source_quote")),
                              "confidence": s.get("confidence")})
    return {
        "claim_id": state["claim"]["claim_id"],
        "facts": (state.get("extract") or {}).get("facts", {}),
        "claim_text": st.get_text(screen_["form_key"]) if screen_ else "(intake failed: no masked text)",
        "attachments": [{"name": x["name"], "text": st.get_text(x["key"])} for x in screen_.get("attachments", [])],
        "verdict": checked.get("verdict") or (assessed or {}).get("verdict") or "NO VERDICT",
        "specialist": (assessed or {}).get("specialist"),
        "incident": a.get("incident", ""),
        "assessment": a.get("assessment", ""),
        "citations": [{"section": c.get("section"), "quote": c.get("quote"),
                       "verified": bool(status[i]["verified"]) if i < len(status) else False}
                      for i, c in enumerate(a.get("citations", []))],
        "missing_facts": a.get("missing_facts", []),
        "items_excluded": a.get("items_excluded", []),
        "payable_amount": a.get("payable_amount"),
        "slots": slots,
        "reasons": state["route"]["reasons"],
        "wording": (state.get("rules") or {}).get("wording"),
        "grounding": checked.get("grounding", {}),
    }


def loop_name(ref: dict[str, str]) -> str:
    raw = f"{ref['claim_id']}-{ref['run_id']}".lower()
    raw = re.sub(r"[^a-z0-9-]+", "-", raw).strip("-")
    return f"{raw[:50]}-{uuid.uuid4().hex[:8]}"


def review_start(event: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    state, token = event["state"], event["token"]
    st = store()
    ref = ref_of(state)
    flow = client("ssm").get_parameter(Name=ENV["FLOW_DEFINITION_PARAM"])["Parameter"]["Value"]
    name = loop_name(ref)
    payload = review_input(state)
    st.put_token(name, token, ref)
    client("sagemaker-a2i-runtime").start_human_loop(
        HumanLoopName=name, FlowDefinitionArn=flow,
        HumanLoopInput={"InputContent": json.dumps(payload)})
    obj = st.artifact(ref, "review_input", payload)
    st.record(ref, "review_requested", human_loop=name, flow_definition=flow, review_input=obj["key"],
              review_input_sha256=obj["sha256"])
    return {"human_loop": name}


def review_resume(event: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    """EventBridge: SageMaker A2I HumanLoop Status Change -> resume the waiting execution."""
    detail = event["detail"]
    name, status = detail["humanLoopName"], detail["humanLoopStatus"]
    st = store()
    item = st.take_token(name)
    if not item:
        return {"ignored": name}
    sfn = client("stepfunctions")
    if status != "Completed":
        sfn.send_task_failure(taskToken=item["task_token"], error="ReviewNotCompleted",
                              cause=f"Human loop {name} ended with status {status}")
        return {"status": status}
    uri = detail["humanLoopOutput"]["outputS3Uri"]
    bucket, _, key = uri.removeprefix("s3://").partition("/")
    output = json.loads(client("s3").get_object(Bucket=bucket, Key=key)["Body"].read())
    answer = output["humanAnswers"][0]
    content = answer.get("answerContent", {})
    identity = (answer.get("workerMetadata") or {}).get("identityData", {})
    result = {"decision": content.get("decision"), "reason": content.get("reason"),
              "reviewer": {"worker_id": answer.get("workerId"), "sub": identity.get("sub"),
                           "user_pool": identity.get("identityProviderType")},
              "submitted_at": answer.get("submissionTime"), "output_key": key, "human_loop": name}
    sfn.send_task_success(taskToken=item["task_token"], output=json.dumps(result))
    return {"status": status}


# 9. Finalize: decision record, audit export, notification -----------------------------------------
DECISIONS = {"approve": "approved_by_reviewer", "decline": "declined_by_reviewer",
             "request_info": "info_requested_by_reviewer"}


def finalize(state: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    st = store()
    ref = ref_of(state)
    routed = state.get("route") or {}
    review = state.get("review")
    verdict = (state.get("check") or {}).get("verdict") or (state.get("assess") or {}).get("verdict")
    if review and review.get("Error"):  # Catch result: {"Error": ..., "Cause": ...}
        decision, reviewer, reason = "review_not_completed", None, f"{review['Error']}: {review.get('Cause', '')}"[:500]
    elif review:
        decision = DECISIONS.get(review.get("decision"), "review_invalid")
        reviewer, reason = review.get("reviewer"), review.get("reason")
    elif routed.get("needs_review"):
        decision, reviewer, reason = "gate_would_review", None, None  # gate mode: no human loop
    else:
        decision, reviewer, reason = "approved_automatically", None, None
    st.record(ref, "decided", decision=decision, verdict=verdict, reviewer=reviewer, reviewer_reason=reason,
              route_reasons=routed.get("reason_codes"), mode=state["claim"]["mode"])
    history = st.history(ref)
    s3 = client("s3")
    audit_key = f"audit/{ref['run_id']}/{ref['claim_id']}.json"
    body = json.dumps(history, indent=2, default=str)
    s3.put_object(Bucket=ENV["AUDIT_BUCKET"], Key=audit_key, Body=body.encode("utf-8"),
                  ContentType="application/json", ChecksumAlgorithm="SHA256")
    if ENV.get("NOTIFY_TOPIC_ARN"):
        client("sns").publish(TopicArn=ENV["NOTIFY_TOPIC_ARN"], Subject=f"Claim {ref['claim_id']}: {decision}"[:100],
                              Message=json.dumps({"claim_id": ref["claim_id"], "run_id": ref["run_id"],
                                                  "decision": decision, "verdict": verdict,
                                                  "route_reasons": routed.get("reason_codes")}))
    return {"decision": decision, "verdict": verdict, "audit_key": audit_key, "audit_sha256": sha256(body)}
