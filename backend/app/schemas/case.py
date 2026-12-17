"""Validated case and Geniffy API request/response models."""

from __future__ import annotations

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
DocumentStatus = Literal["present", "missing", "not_checked"]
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
    source_url: str
    source_section: str
    exceptions: str | None = None
    next_step: str | None = None


class SchemeMatch(BaseModel):
    id: str
    name: str
    district_scope: str
    source_url: str
    documents_source_url: str
    current_cycle_source_url: str
    checked_on: date
    version: str
    benefit_summary: str
    application_url: str
    cycle_status: Literal["current", "unverified", "expired"]
    active_cycle: str
    active_from: date | None = None
    active_until: date | None = None
    next_review_due: date
    reviewer: str
    required_documents: list[str]
    document_status: dict[str, Literal["present", "missing", "not_checked"]]
    conditions: list[RuleConditionResult]
    status: Literal[
        "possible_match",
        "needs_more_information",
        "does_not_match_known_answers",
    ]
    operator_review_required: bool
    notice: str


class SchemeMatchesResponse(BaseModel):
    case_id: str
    matches: list[SchemeMatch]


class AssistantScheme(BaseModel):
    id: str
    name: str


class AssistantSchemesResponse(BaseModel):
    schemes: list[AssistantScheme]


class AssistantCitation(BaseModel):
    label: str
    url: str


class AssistantRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=1, max_length=500)
    scheme_id: str | None = None
    profile: "ProfilePreviewRequest | None" = None


class AssistantResponse(BaseModel):
    answer: str
    scheme_id: str | None = None
    scheme_name: str | None = None
    citations: list[AssistantCitation] = Field(default_factory=list)
    needs_profile: bool = False
    needs_scheme: bool = False


class ProfilePreviewRequest(BaseModel):
    """A transient, synthetic profile. No profile facts are persisted."""

    model_config = ConfigDict(extra="forbid")

    declared_residence_state: Literal["West Bengal"] | None = None
    document_residence_state: Literal["West Bengal", "Demo State"] | None = None
    confirmed_residence_state: Literal["West Bengal"] | None = None
    district: Literal["Howrah"] | None = None
    course_level: Literal["UG", "PG", "HS", "Diploma", "Other"] | None = None
    qualifying_exam_board: Literal[
        "WBCHSE",
        "Madrasa",
        "WBBSE",
        "ICSE",
        "ISE",
        "WBSCT&VE&SD",
        "Other",
    ] | None = None
    qualifying_marks_percent: float | None = Field(
        default=None, ge=0, le=100, strict=True
    )
    qualifying_exam_year: int | None = Field(
        default=None, ge=2000, le=2100, strict=True
    )
    no_year_gap: bool | None = Field(default=None, strict=True)
    annual_family_income_inr: int | None = Field(
        default=None, ge=0, le=10_000_000, strict=True
    )
    post_matric_study: bool | None = Field(default=None, strict=True)
    recognized_course: bool | None = Field(default=None, strict=True)
    social_category: Literal["SC", "ST", "Other"] | None = None
    nsp_otr_complete: bool | None = Field(default=None, strict=True)
    documents: dict[DocumentType, DocumentStatus] = Field(default_factory=dict)

    def profile_fields(self) -> dict[str, str | int | float | bool | None]:
        return {
            "declared_residence_state": self.declared_residence_state,
            "document_residence_state": self.document_residence_state,
            "residence_state": self.confirmed_residence_state,
            "district": self.district,
            "course_level": self.course_level,
            "qualifying_exam_board": self.qualifying_exam_board,
            "qualifying_marks_percent": self.qualifying_marks_percent,
            "qualifying_exam_year": self.qualifying_exam_year,
            "no_year_gap": self.no_year_gap,
            "annual_family_income_inr": self.annual_family_income_inr,
            "post_matric_study": self.post_matric_study,
            "recognized_course": self.recognized_course,
            "social_category": self.social_category,
            "nsp_otr_complete": self.nsp_otr_complete,
        }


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
