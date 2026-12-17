"""Sahayak assistant API."""

from fastapi import APIRouter

from app.schemas.case import (
    AssistantRequest,
    AssistantResponse,
    AssistantSchemesResponse,
)
from app.services.assistant import answer_assistant, list_assistant_schemes

router = APIRouter(prefix="/api/assistant", tags=["assistant"])


@router.get("/schemes", response_model=AssistantSchemesResponse)
def assistant_schemes() -> AssistantSchemesResponse:
    return list_assistant_schemes()


@router.post("/chat", response_model=AssistantResponse)
def assistant_chat(payload: AssistantRequest) -> AssistantResponse:
    return answer_assistant(payload)
