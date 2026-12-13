"""Validated case and Geniffy API request/response models."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DocumentType = Literal[
    "domicile_proof",
    "student_identity_proof",
    "enrollment_proof",
    "madhyamik_marksheet",
    "latest_qualifying_marksheet",
    "admission_receipt",
    "family_income_certificate",
    "bank_passbook",
    "caste_certificate",
    "income_certificate",
    "aadhaar_proof",
    "aadhaar_seeded_bank_account",
    "active_mobile_number",
    "admission_proof",
    "tribe_certificate",
    "nsp_otr",
    "active_bank_account",
]
WorkflowStage = Literal["intake", "document_review", "rule_review", "handoff"]
ConfirmedAction = Literal[
    "review_case",
    "confirm_field_mismatch",
    "verify_domicile_issuing_office",
    "collect_missing_document",
    "revisit_case",
]


class CaseRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    synthetic: Literal[True]
    program_area: str
    workflow_stage: str
    fields: dict[str, str | int | float | bool | None]
    documents: dict[str, str]
    review_flags: list[dict[str, str]]


class RuleConditionResult(BaseModel):
    field: str
    label: str
    result: Literal["met", "not_met", "unknown"]
    observed_value: str | int | float | bool | None = None


class SchemeMatch(BaseModel):
    id: str
    name: str
    district_scope: str
    source_url: str
    documents_source_url: str
    current_cycle_source_url: str
    checked_on: date
    version: str
    required_documents: list[str]
    document_status: dict[str, Literal["present", "missing", "not_checked"]]
    conditions: list[RuleConditionResult]
    status: Literal["possible_match", "not_match_on_known_fields", "needs_operator_input"]
    notice: str


class SchemeMatchesResponse(BaseModel):
    case_id: str
    matches: list[SchemeMatch]


class BriefingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cue: str = Field(min_length=1, max_length=500)


class BriefingResponse(BaseModel):
    case_id: str
    notes: str
    has_memory: bool


class ConfirmedCheckpoint(BaseModel):
    """Only allow-listed workflow facts can be written to Geniffy."""

    model_config = ConfigDict(extra="forbid")

    consent_confirmed: Literal[True]
    operator_confirmed: Literal[True]
    workflow_stage: WorkflowStage
    language: Literal["en", "bn"]
    documents_present: list[DocumentType] = Field(default_factory=list, max_length=8)
    documents_missing: list[DocumentType] = Field(default_factory=list, max_length=8)
    last_confirmed_action: ConfirmedAction
    next_action: ConfirmedAction
    revisit_date: date | None = None


class CheckpointResponse(BaseModel):
    status: Literal["saved", "corrected"]
    learning_status: str | None = None
    briefing_notes: str


class MemoryItem(BaseModel):
    id: int
    text: str
    kind: str
    status: str


class MemoryListResponse(BaseModel):
    memories: list[MemoryItem]
    briefing_notes: str


class ForgetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    confirm_forget: Literal[True]


class ForgetResponse(BaseModel):
    status: Literal["forgotten"]
    briefing_notes: str
