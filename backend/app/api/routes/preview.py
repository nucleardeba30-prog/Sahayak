"""Transient profile preview endpoint."""

from fastapi import APIRouter

from app.rules.matcher import match_schemes
from app.schemas.case import (
    CaseRecord,
    ProfilePreviewRequest,
    SchemeMatchesResponse,
)

router = APIRouter(prefix="/api/scheme-matches", tags=["scheme preview"])


@router.post("/preview", response_model=SchemeMatchesResponse)
def profile_preview(payload: ProfilePreviewRequest) -> SchemeMatchesResponse:
    profile = CaseRecord(
        case_id="PROFILE-PREVIEW",
        synthetic=True,
        program_area="student_support",
        workflow_stage="intake",
        fields=payload.profile_fields(),
        documents=dict(payload.documents),
        review_flags=[],
    )
    return match_schemes(profile)
