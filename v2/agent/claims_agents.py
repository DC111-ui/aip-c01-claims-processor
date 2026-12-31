"""Strands agents for the v2 claims workflow, hosted on Amazon Bedrock AgentCore Runtime.

Two tasks:
- extract: the extraction agent reads the raw claim form, opens attachments with a tool and fills
  the claim fields plus one slot per decisive fact (value, source document, verbatim quote,
  confidence).
- assess: a supervisor agent routes the masked claim to one specialist agent (motor, household or
  general). The specialist has read-only tools: the policy schedule, clause retrieval from the
  Knowledge Base (filtered to the real published wording the schedule names), reading PDF pages of
  that wording, and attachments. None of the tools can change state, so an instruction injected into a claim cannot
  approve anything.

System prompts come from Amazon Bedrock Prompt Management, by immutable version ARN. The request
names the version, and the response returns it for the decision ledger.
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import boto3
from botocore.config import Config
from strands import Agent, tool
from strands.models import BedrockModel

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schemas import Assessment, Extraction  # noqa: E402

from claims_v2.slots import DECISIVE_SLOTS  # noqa: E402
from claims_v3.wording import (PageText, Schedule, parse_schedule, pdf_page, retrieval_filter,  # noqa: E402
                               schedule_key, text_key)

REGION = os.environ.get("AWS_REGION", "us-east-1")
_CONFIG = Config(retries={"mode": "adaptive", "max_attempts": 6}, read_timeout=120)
_prompt_cache: dict[str, str] = {}


class Clients:
    """boto3 clients, replaceable in tests."""

    def __init__(self) -> None:
        self.s3 = boto3.client("s3", region_name=REGION)
        self.agent = boto3.client("bedrock-agent", region_name=REGION)
        self.kb = boto3.client("bedrock-agent-runtime", region_name=REGION)


def prompt_text(clients: Clients, version_arn: str) -> str:
    """arn:aws:bedrock:<region>:<acct>:prompt/<id>:<version> -> the variant's template text."""
    if version_arn not in _prompt_cache:
        ident, _, version = version_arn.rpartition(":")
        if not version.isdigit():
            raise ValueError(f"Not a prompt version ARN: {version_arn}")
        prompt = clients.agent.get_prompt(promptIdentifier=ident, promptVersion=version)
        _prompt_cache[version_arn] = prompt["variants"][0]["templateConfiguration"]["text"]["text"]
    return _prompt_cache[version_arn]


def model(model_id: str, max_tokens: int, temperature: float = 0.0) -> BedrockModel:
    return BedrockModel(model_id=model_id, max_tokens=max_tokens, temperature=temperature,
                        region_name=REGION, boto_client_config=_CONFIG)


def usage_of(result: Any) -> dict[str, int]:
    u = getattr(result.metrics, "accumulated_usage", {}) or {}
    return {"input_tokens": int(u.get("inputTokens", 0)), "output_tokens": int(u.get("outputTokens", 0))}


def add_usage(total: dict[str, dict[str, int]], model_id: str, u: dict[str, int]) -> None:
    t = total.setdefault(model_id, {"input_tokens": 0, "output_tokens": 0})
    t["input_tokens"] += u["input_tokens"]
    t["output_tokens"] += u["output_tokens"]


def read(clients: Clients, bucket: str, key: str) -> str:
    return clients.s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8")


# Extraction ----------------------------------------------------------------------------------

def run_extract(req: dict[str, Any], clients: Clients | None = None) -> dict[str, Any]:
    clients = clients or Clients()
    bucket = req["bucket"]
    form = read(clients, bucket, req["form_key"])
    attachments = {a["name"]: a["key"] for a in req.get("attachments", [])}
    opened: list[str] = []

    @tool
    def open_attachment(name: str) -> str:
        """Open one attachment of this claim by its file name and return its text."""
        if name not in attachments:
            return f"No attachment named {name!r}. Attachments: {', '.join(attachments) or 'none'}"
        opened.append(name)
        return read(clients, bucket, attachments[name])

    slot_lines = "\n".join(
        f"- {claim_type}: " + "; ".join(f"{n} ({d})" for n, d in slots.items())
        for claim_type, slots in DECISIVE_SLOTS.items() if slots)
    system = prompt_text(clients, req["prompt_arn"])
    user = (
        f"Attachments of this claim: {', '.join(attachments) or 'none'}\n\n"
        f"Decisive-fact slots by claim type. Report every slot for the claim's type:\n{slot_lines}\n\n"
        f"<document name=\"claim.txt\">\n{form}\n</document>"
    )
    agent = Agent(model=model(req["model_id"], 2000), system_prompt=system, tools=[open_attachment],
                  callback_handler=None)
    result = agent(user, structured_output_model=Extraction)
    out: Extraction = result.structured_output
    usage: dict[str, dict[str, int]] = {}
    add_usage(usage, req["model_id"], usage_of(result))
    retried = False
    if all(getattr(out, f) is None for f in CORE_FIELDS):
        # Seen with Haiku 4.5 after tool use: the slots are filled and every claim field is null.
        # Ask once more in the same conversation; the documents are already in context.
        retried = True
        result = agent(RETRY_REQUEST, structured_output_model=Extraction)
        out = result.structured_output
        add_usage(usage, req["model_id"], usage_of(result))
    return {"extraction": out.model_dump(), "attachments_opened": opened, "usage": usage,
            "model_id": req["model_id"], "prompt_arn": req["prompt_arn"], "extraction_retried": retried}


CORE_FIELDS = ("claimant_name", "policy_number", "incident_date", "claim_amount", "incident_description")
RETRY_REQUEST = ("Your answer left every claim field empty: claimant_name, policy_number, incident_date, "
                 "claim_amount, currency and incident_description. Fill them from the claim form and attachments "
                 "already shown, keep the slots, and answer again. Leave a field empty only if no document states it.")


# Assessment ----------------------------------------------------------------------------------

@dataclass
class AssessContext:
    clients: Clients
    req: dict[str, Any]
    schedule: Schedule
    text: PageText
    loss_date: date
    pages: set[int] = field(default_factory=set)
    retrieved: list[dict[str, Any]] = field(default_factory=list)
    trace: list[dict[str, Any]] = field(default_factory=list)
    usage: dict[str, dict[str, int]] = field(default_factory=dict)
    assessments: list[dict[str, Any]] = field(default_factory=list)


def load_schedule(clients: Clients, bucket: str, policy_number: str) -> Schedule:
    return parse_schedule(json.loads(read(clients, bucket, schedule_key(policy_number))))


def load_text(clients: Clients, bucket: str, code: str) -> PageText:
    return PageText.from_json(read(clients, bucket, text_key(code)))


MAX_PAGES_PER_READ = 3


def specialist_tools(ctx: AssessContext) -> list[Any]:
    sch, text = ctx.schedule, ctx.text
    attachments = {a["name"]: a["key"] for a in ctx.req.get("attachments", [])}

    @tool
    def lookup_policy() -> str:
        """Return the claimant's policy schedule and which published policy wording applies to it."""
        ctx.trace.append({"tool": "lookup_policy"})
        return (f"Policy {sch.policy_number}. Insurer: {sch.insurer}. Wording: {sch.wording_code} "
                f"({len(text.pages)} PDF pages). Period: {sch.period_start} to {sch.period_end}.\n\n"
                f"Schedule (JSON):\n{sch.as_text()}")

    @tool
    def retrieve_clauses(query: str) -> str:
        """Search the policy wording for clauses relevant to the query. Each result shows the PDF page it starts on."""
        response = ctx.clients.kb.retrieve(
            knowledgeBaseId=ctx.req["kb_id"],
            retrievalQuery={"text": query[:1000]},
            retrievalConfiguration={"vectorSearchConfiguration": {
                "numberOfResults": 5,
                "filter": retrieval_filter(ctx.req["real_data_source_id"], sch.wording_code),
            }},
        )
        parts = []
        for r in response.get("retrievalResults", []):
            meta = r.get("metadata", {})
            if meta.get("wording_code") != sch.wording_code:
                continue  # the filter should prevent this; keep the guarantee in code too
            page = pdf_page(meta)
            if page:
                ctx.pages.update({page, page + 1})
            ctx.retrieved.append({"page": page, "score": r.get("score"), "via": "retrieve_clauses"})
            parts.append(f"### {sch.wording_code}, PDF page {page}\n{r['content']['text']}")
        ctx.trace.append({"tool": "retrieve_clauses", "query": query, "hits": len(parts)})
        return "\n\n".join(parts) or "No clauses found."

    @tool
    def read_pages(first_page: int, last_page: int) -> str:
        """Read the text of PDF pages of the policy wording, at most three at a time, to see a clause in full."""
        last_page = min(last_page, first_page + MAX_PAGES_PER_READ - 1)
        ctx.trace.append({"tool": "read_pages", "first": first_page, "last": last_page})
        if not 1 <= first_page <= len(text.pages):
            return f"The wording has PDF pages 1 to {len(text.pages)}."
        ctx.pages.update(range(first_page, last_page + 1))
        ctx.retrieved.append({"page": first_page, "last_page": last_page, "via": "read_pages"})
        return text.read(first_page, last_page)

    @tool
    def open_attachment(name: str) -> str:
        """Open one attachment of this claim (PII masked) by its file name."""
        ctx.trace.append({"tool": "open_attachment", "name": name})
        if name not in attachments:
            return f"No attachment named {name!r}. Attachments: {', '.join(attachments) or 'none'}"
        return read(ctx.clients, ctx.req["bucket"], attachments[name])

    return [lookup_policy, retrieve_clauses, read_pages, open_attachment]


def specialist_request(ctx: AssessContext, form: str) -> str:
    r = ctx.req
    return (
        f"Claim facts extracted by the intake step (JSON):\n{json.dumps(r['facts'], indent=2)}\n\n"
        f"Decisive-fact slots (value and source; open the documents to read the context):\n"
        f"{json.dumps(r.get('slots', []), indent=2)}\n\n"
        f"Automated rule notes:\n{r.get('rule_notes') or '- No issues found.'}\n\n"
        f"Attachments: {', '.join(a['name'] for a in r.get('attachments', [])) or 'none'}\n\n"
        f"Date of loss: {ctx.loss_date}. Policy wording: {ctx.schedule.wording_code} ({ctx.schedule.insurer}).\n\n"
        f"<claim_document>\n{form}\n</claim_document>"
    )


def run_specialist(ctx: AssessContext, line: str, form: str) -> dict[str, Any]:
    r = ctx.req
    system = prompt_text(ctx.clients, r["prompts"]["specialist"]).replace("{{line}}", line)
    agent = Agent(model=model(r["models"]["specialist"], 2500), system_prompt=system,
                  tools=specialist_tools(ctx), callback_handler=None)
    result = agent(specialist_request(ctx, form), structured_output_model=Assessment)
    add_usage(ctx.usage, r["models"]["specialist"], usage_of(result))
    out = result.structured_output.model_dump()
    ctx.assessments.append({"specialist": line, "assessment": out})
    return out


def run_assess(req: dict[str, Any], clients: Clients | None = None) -> dict[str, Any]:
    clients = clients or Clients()
    facts = req["facts"]
    loss_date = date.fromisoformat(facts["incident_date"])
    schedule = load_schedule(clients, req["policy_bucket"], facts["policy_number"])
    text = load_text(clients, req["policy_bucket"], schedule.wording_code)
    ctx = AssessContext(clients=clients, req=req, schedule=schedule, text=text, loss_date=loss_date)
    form = read(clients, req["bucket"], req["form_key"])

    def specialist(line: str):
        def run(summary: str) -> str:
            ctx.trace.append({"tool": f"{line}_specialist", "summary": summary[:500]})
            return json.dumps(run_specialist(ctx, line, form))
        return run

    @tool
    def motor_specialist(summary: str) -> str:
        """Assess a motor vehicle claim. Pass a one-line summary of the claim."""
        return specialist("motor")(summary)

    @tool
    def household_specialist(summary: str) -> str:
        """Assess a home, buildings or household contents claim. Pass a one-line summary of the claim."""
        return specialist("household")(summary)

    @tool
    def general_specialist(summary: str) -> str:
        """Assess any other claim, such as travel. Pass a one-line summary of the claim."""
        return specialist("general")(summary)

    supervisor = Agent(model=model(req["models"]["supervisor"], 600),
                       system_prompt=prompt_text(clients, req["prompts"]["supervisor"]),
                       tools=[motor_specialist, household_specialist, general_specialist],
                       callback_handler=None)
    sup = supervisor(
        f"Claim type: {facts.get('claim_type')}. Policy {schedule.policy_number}, insurer {schedule.insurer}, "
        f"wording {schedule.wording_code}. Insured sections: {', '.join(schedule.raw.get('sections', {})) or 'see schedule'}.\n"
        f"Route this claim to one specialist.")
    add_usage(ctx.usage, req["models"]["supervisor"], usage_of(sup))
    if not ctx.assessments:
        raise RuntimeError("The supervisor did not call a specialist")
    final = ctx.assessments[-1]
    return {
        "assessment": final["assessment"],
        "specialist": final["specialist"],
        "specialist_calls": [a["specialist"] for a in ctx.assessments],
        "wording_id": schedule.wording_code,
        "retrieved": ctx.retrieved,
        "retrieved_pages": sorted(ctx.pages),
        "trace": ctx.trace,
        "usage": ctx.usage,
        "models": req["models"],
        "prompts": req["prompts"],
    }
