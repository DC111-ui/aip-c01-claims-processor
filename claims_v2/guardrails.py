"""Reading ApplyGuardrail responses: masked text, PII types, prompt-attack and grounding results.

Two guardrails are used:
- the intake guardrail masks PII (built-in entities plus SA regexes) and runs the prompt-attack
  filter in detect mode (action NONE), so the text is masked, never blocked, and a detection is
  reported to the workflow;
- the grounding guardrail runs the contextual grounding check in detect mode on each specialist
  assessment. Scores are recorded; low scores route the claim to a human.
"""

from __future__ import annotations

from typing import Any

GROUNDING_SOURCE_LIMIT = 100_000
QUERY_LIMIT = 1_000
GUARD_CONTENT_LIMIT = 5_000


def masked_text(response: dict[str, Any], original: str) -> str:
    outputs = response.get("outputs") or []
    if response.get("action") == "GUARDRAIL_INTERVENED" and outputs:
        return "".join(o.get("text", "") for o in outputs)
    return original


def pii_types(response: dict[str, Any]) -> list[str]:
    found = set()
    for a in response.get("assessments", []):
        policy = a.get("sensitiveInformationPolicy", {})
        found.update(e["type"] for e in policy.get("piiEntities", []))
        found.update(r["name"] for r in policy.get("regexes", []))
    return sorted(found)


def prompt_attack(response: dict[str, Any]) -> dict[str, Any]:
    for a in response.get("assessments", []):
        for f in a.get("contentPolicy", {}).get("filters", []):
            if f.get("type") == "PROMPT_ATTACK" and f.get("detected", f.get("action") == "BLOCKED"):
                return {"detected": True, "confidence": f.get("confidence")}
    return {"detected": False, "confidence": None}


def grounding_request(sources: str, query: str, content: str) -> list[dict[str, Any]]:
    return [
        {"text": {"text": sources[:GROUNDING_SOURCE_LIMIT], "qualifiers": ["grounding_source"]}},
        {"text": {"text": query[:QUERY_LIMIT], "qualifiers": ["query"]}},
        {"text": {"text": content[:GUARD_CONTENT_LIMIT], "qualifiers": ["guard_content"]}},
    ]


def grounding_scores(response: dict[str, Any]) -> dict[str, Any]:
    """{"GROUNDING": {"score": .., "threshold": .., "below": bool}, "RELEVANCE": {...}}"""
    scores: dict[str, Any] = {}
    for a in response.get("assessments", []):
        for f in a.get("contextualGroundingPolicy", {}).get("filters", []):
            score, threshold = float(f.get("score", 0.0)), float(f.get("threshold", 0.0))
            scores[f["type"]] = {"score": score, "threshold": threshold, "below": score < threshold}
    return scores
