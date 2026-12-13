"""Synthetic case list and detail endpoints."""

from fastapi import APIRouter

from app.schemas.case import CaseRecord, SchemeMatchesResponse
from app.rules.matcher import match_schemes
from app.services.case_service import get_authorized_case, list_cases

router = APIRouter(prefix="/api/cases", tags=["cases"])


@router.get("", response_model=list[CaseRecord])
def cases_list() -> list[CaseRecord]:
    return list_cases()


@router.get("/{case_id}", response_model=CaseRecord)
def case_detail(case_id: str) -> CaseRecord:
    return get_authorized_case(case_id)


@router.get("/{case_id}/scheme-matches", response_model=SchemeMatchesResponse)
def case_scheme_matches(case_id: str) -> SchemeMatchesResponse:
    case = get_authorized_case(case_id)
    return match_schemes(case)
