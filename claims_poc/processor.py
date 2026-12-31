"""End-to-end claim processing pipeline (Skill 1.1.2: proof of concept).

    S3 claim document
      -> extract fields (Converse with forced tool use, temperature 0)
      -> validate (schema, then business rules checked against the policy record)
      -> retrieve the relevant policy sections (RAG, filtered to the claimant's policy)
      -> write the briefing (Converse with a forced record_briefing tool: verdict, reasoning and
         citations, each with a verbatim quote)
      -> check citations in code: each cited section exists, was retrieved and contains the quote
         (a failed check on the small model escalates the briefing to the larger model)
      -> verdict guard: LIKELY NOT COVERED needs at least one verified quote, else NEEDS REVIEW
      -> ApplyGuardrail (mask PII in the briefing before it is shared)
      -> validate the briefing
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .citations import SCHEDULE_HEADING, check_citations, parse_citations, supports_refusal
from .invoker import InvocationResult, ModelInvoker, ToolSpec
from .prompts import PromptTemplateManager
from .rag import PolicyRetriever
from .validator import CLAIM_SCHEMA, VERDICTS, ClaimValidator, detect_verdict

EXTRACT_TOOL = ToolSpec(
    name="record_claim",
    description="Record the structured details of an insurance claim.",
    json_schema=CLAIM_SCHEMA,
)

BRIEFING_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "incident": {"type": "string", "description": "One sentence describing the incident"},
        "assessment": {"type": "string", "description": "Why the verdict follows from the cited clauses"},
        "citations": {
            "type": "array",
            "description": "Every policy clause relied on",
            "items": {
                "type": "object",
                "properties": {
                    "section": {"type": "string", "description": "Section heading exactly as given"},
                    "quote": {"type": "string", "description": "Words copied verbatim from that section"},
                },
                "required": ["section", "quote"],
            },
        },
        "next_action": {"type": "string", "description": "What the claims handler should do next"},
    },
    "required": ["verdict", "incident", "assessment", "citations", "next_action"],
}

BRIEF_TOOL = ToolSpec(
    name="record_briefing",
    description="Record the claims handler briefing with its coverage verdict and cited clauses.",
    json_schema=BRIEFING_SCHEMA,
)


@dataclass
class ClaimResult:
    document_key: str
    model: str
    summary_model: str
    fields: dict[str, Any] | None
    extraction_issues: list[dict[str, str]]
    retrieved_sections: list[dict[str, Any]]
    summary: str
    summary_issues: list[dict[str, str]]
    verdict: str | None
    guardrail_action: str
    pii_masked: list[str]
    input_tokens: int
    output_tokens: int
    latency_ms: int
    cost_usd: float
    escalated: bool = False
    escalation_reason: str | None = None
    citations: list[dict[str, str]] = field(default_factory=list)
    citation_issues: list[dict[str, str]] = field(default_factory=list)
    verdict_overridden: bool = False
    calls: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def compose_briefing(briefing: dict[str, Any] | None, verdict: str | None) -> str:
    """Turn the structured briefing into the text a handler reads. It leads with the verdict."""
    if not briefing:
        return ""
    cited = "; ".join(c.get("section", "") for c in briefing.get("citations") or [] if c.get("section"))
    parts = [
        f"{verdict or briefing.get('verdict', '')}. {briefing.get('incident', '')}".strip(),
        f"Assessment: {briefing.get('assessment', '')}".strip(),
        f"Policy sections: {cited}" if cited else "",
        f"Next action: {briefing.get('next_action', '')}".strip(),
    ]
    return "\n\n".join(p for p in parts if p)


class ClaimProcessor:
    def __init__(
        self,
        *,
        s3: Any,
        bedrock_runtime: Any,
        bucket: str,
        guardrail_id: str,
        guardrail_version: str,
        invoker: ModelInvoker,
        retriever: PolicyRetriever,
        prompts: PromptTemplateManager | None = None,
        validator: ClaimValidator | None = None,
    ) -> None:
        self._s3 = s3
        self._bedrock = bedrock_runtime
        self._bucket = bucket
        self._guardrail = (guardrail_id, guardrail_version)
        self._invoker = invoker
        self._retriever = retriever
        self._prompts = prompts or PromptTemplateManager()
        self._validator = validator or ClaimValidator()

    def upload(self, path: Path, key: str) -> str:
        self._s3.upload_file(str(path), self._bucket, key, ExtraArgs={"ContentType": "text/plain; charset=utf-8"})
        return f"s3://{self._bucket}/{key}"

    def process(self, key: str, model: str, escalate_to: str | None = None,
                force_escalate: bool = False) -> ClaimResult:
        """Process one claim.

        With escalate_to set, the briefing is handed to the stronger model when the rule checks
        raise issues, or when the small model's citations fail the grounding check (model
        cascading: cheap by default, strong when needed). force_escalate sends every claim to the
        stronger model, which measures the 100% escalation point of the cost range.
        """
        document = self._s3.get_object(Bucket=self._bucket, Key=key)["Body"].read().decode("utf-8")
        calls: list[tuple[str, InvocationResult]] = []

        # 1. Extraction: deterministic settings and schema-constrained output.
        prompt = self._prompts.render("extract_claim", document_text=document)
        extraction = self._invoker.invoke(model, user=prompt.user, system=prompt.system,
                                          max_tokens=600, temperature=0.0, tool=EXTRACT_TOOL)
        calls.append(("extract", extraction))
        fields = extraction.tool_input
        if fields and fields.get("policy_number"):
            fields["policy_number"] = str(fields["policy_number"]).strip().upper()

        # 2. Validate fields and business rules before spending tokens on a briefing.
        policy = self._retriever.get_policy((fields or {}).get("policy_number"))
        extraction_report = self._validator.validate_extraction(fields, policy)

        # 3. Retrieve the policy sections relevant to this incident.
        #    One embedding for a multi-incident description can miss sections (see README findings),
        #    so each sentence is used as its own query and the results are merged.
        claim_type = (fields or {}).get("claim_type", "")
        description = (fields or {}).get("incident_description", "")
        queries = [f"{claim_type} claim: {s}" for s in re.split(r"(?<=[.!?;])\s+|,\s+and\s+", description) if s.strip()]
        policy_number = policy.policy_number if policy else None
        sections = self._retriever.retrieve_multi(queries or [claim_type], policy_number, k_per_query=2, k=4)
        excerpts = "\n\n".join(f"### {s.heading} ({s.policy_number})\n{s.text}" for s in sections) \
            or "No policy found for this claim."
        schedule = self._retriever.get_schedule(policy_number) if policy_number else ""

        # Everything the briefing may cite: the retrieved sections plus the schedule (always given).
        retrieved = {s.heading: s.text for s in sections}
        policy_sections = self._retriever.sections_for(policy_number) if policy_number else {}
        if schedule:
            retrieved[SCHEDULE_HEADING] = schedule
            policy_sections[SCHEDULE_HEADING] = schedule
            # SA wordings have their own "Schedule" section; header facts quoted under it are real too.
            if "Schedule" in policy_sections:
                policy_sections["Schedule"] = f"{schedule}\n{policy_sections['Schedule']}"
                if "Schedule" in retrieved:
                    retrieved["Schedule"] = policy_sections["Schedule"]

        # 4. Brief, grounded in the fields, the schedule, the excerpts and the validation notes.
        prompt = self._prompts.render(
            "brief_claim",
            fields=json.dumps(fields or {}, indent=2),
            policy_schedule=schedule or "No policy found for this claim.",
            policy_excerpts=excerpts,
            validation_notes=extraction_report.as_notes(),
        )
        reason = "forced" if escalate_to and force_escalate else \
            "rule_flags" if escalate_to and extraction_report.issues else None
        summary_model = escalate_to if reason else model
        brief = self._brief(summary_model, prompt)
        calls.append(("brief", brief))
        citations = parse_citations((brief.tool_input or {}).get("citations"))
        citation_report = check_citations(citations, retrieved, policy_sections)

        # 5. A small model whose citations fail the check hands the claim to the stronger model.
        if escalate_to and summary_model != escalate_to and citation_report.errors:
            reason, summary_model = "citation_check", escalate_to
            brief = self._brief(summary_model, prompt)
            calls.append(("brief_escalated", brief))
            citations = parse_citations((brief.tool_input or {}).get("citations"))
            citation_report = check_citations(citations, retrieved, policy_sections)

        # 6. Verdict guard: a refusal must rest on a clause the code could verify.
        briefing = brief.tool_input
        verdict = (briefing or {}).get("verdict")
        if verdict not in VERDICTS:
            verdict = detect_verdict(brief.text)
        overridden = False
        if verdict == "LIKELY NOT COVERED" and not supports_refusal(citations, policy_sections):
            verdict, overridden = "NEEDS REVIEW", True
        text = compose_briefing(briefing, verdict) or brief.text

        # 7. Mask PII in the briefing before it leaves the claims system.
        guarded_text, action, masked = self._apply_guardrail(text) if text else ("", "NONE", [])
        summary_report = self._validator.validate_summary(guarded_text, extraction_report)
        if overridden:
            summary_report.warn("verdict", "LIKELY NOT COVERED had no verified quote, downgraded to NEEDS REVIEW")

        return ClaimResult(
            document_key=key,
            model=f"{extraction.model} -> {escalate_to}" if escalate_to else extraction.model,
            summary_model=brief.model,
            fields=fields,
            extraction_issues=[asdict(i) for i in extraction_report.issues],
            retrieved_sections=[{"heading": s.heading, "score": s.score} for s in sections],
            summary=guarded_text,
            summary_issues=[asdict(i) for i in summary_report.issues],
            verdict=detect_verdict(guarded_text) or verdict,
            guardrail_action=action,
            pii_masked=masked,
            input_tokens=sum(c.input_tokens for _, c in calls),
            output_tokens=sum(c.output_tokens for _, c in calls),
            latency_ms=sum(c.latency_ms for _, c in calls),
            cost_usd=round(sum(c.cost_usd for _, c in calls), 6),
            escalated=brief.model != extraction.model,
            escalation_reason=reason,
            citations=[asdict(c) for c in citations],
            citation_issues=[asdict(i) for i in citation_report.issues],
            verdict_overridden=overridden,
            calls=[{"stage": stage, "model": c.model, "input_tokens": c.input_tokens,
                    "output_tokens": c.output_tokens, "latency_ms": c.latency_ms,
                    "cost_usd": round(c.cost_usd, 6)} for stage, c in calls],
        )

    def _brief(self, model: str, prompt: Any) -> InvocationResult:
        return self._invoker.invoke(model, user=prompt.user, system=prompt.system,
                                    max_tokens=700, temperature=0.2, tool=BRIEF_TOOL)

    def _apply_guardrail(self, text: str) -> tuple[str, str, list[str]]:
        """ApplyGuardrail works on any text, including output from models outside Bedrock."""
        guardrail_id, version = self._guardrail
        response = self._bedrock.apply_guardrail(
            guardrailIdentifier=guardrail_id,
            guardrailVersion=version,
            source="OUTPUT",
            content=[{"text": {"text": text}}],
        )
        masked = sorted({
            entity["type"]
            for assessment in response.get("assessments", [])
            for entity in assessment.get("sensitiveInformationPolicy", {}).get("piiEntities", [])
        })
        if response["action"] == "GUARDRAIL_INTERVENED" and response.get("outputs"):
            return response["outputs"][0]["text"], response["action"], masked
        return text, response["action"], masked
