"""Structured outputs of the agents. Strands forces the final answer into these models."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class Slot(BaseModel):
    name: str = Field(description="Slot name exactly as listed in the request")
    status: Literal["found", "not_in_documents", "not_applicable"]
    value: Optional[str] = Field(None, description="The fact, e.g. '118 km/h'. Empty unless status is found")
    source_document: Optional[str] = Field(None, description="claim.txt or the attachment file name")
    source_quote: Optional[str] = Field(None, description="Words copied exactly from that document")
    confidence: float = Field(description="0 to 1: how sure you are that the value is right")


class Extraction(BaseModel):
    claimant_name: Optional[str] = None
    policy_number: Optional[str] = Field(None, description="e.g. POL-123456")
    incident_date: Optional[str] = Field(None, description="Date of loss, YYYY-MM-DD")
    claim_amount: Optional[float] = Field(None, description="Total amount claimed, number only")
    currency: Optional[str] = Field(None, description="ISO 4217 code, e.g. ZAR or USD")
    claim_type: Literal["auto", "home", "travel", "other"]
    incident_description: Optional[str] = Field(None, description="One or two factual sentences")
    slots: list[Slot]


class Citation(BaseModel):
    page: int = Field(description="PDF page of the policy wording the quote is on, as the tool showed it")
    quote: str = Field(description="At least one full sentence copied exactly from the policy wording")


class Assessment(BaseModel):
    verdict: Literal["LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED"]
    incident: str = Field(description="One sentence describing the incident")
    assessment: str = Field(description="Why the verdict follows from the cited clauses and the facts")
    citations: list[Citation]
    uncertainty: float = Field(description="0 to 1: how likely it is that a claims expert would disagree")
    missing_facts: list[str] = Field(default_factory=list, description="Decisive facts not in the documents")
    items_excluded: list[str] = Field(default_factory=list, description="Claimed items or amounts not covered")
    payable_amount: Optional[float] = Field(None, description="Estimated payable after excess, if covered")
    next_action: str
