"""Case-scoped briefing, checkpoint, correction, and forget endpoints."""

from fastapi import APIRouter, Depends, Path

from app.memory.geniffy_service import GeniffyMemoryService, get_memory_service
from app.schemas.case import (
    BriefingRequest,
    BriefingResponse,
    CaseRecord,
    CheckpointResponse,
    ConfirmedCheckpoint,
    ForgetRequest,
    ForgetResponse,
    MemoryListResponse,
)
from app.services.case_service import get_authorized_case

router = APIRouter(prefix="/api/cases/{case_id}/memory", tags=["case memory"])


@router.post("/briefing", response_model=BriefingResponse)
def case_briefing(
    payload: BriefingRequest,
    case: CaseRecord = Depends(get_authorized_case),
    memory: GeniffyMemoryService = Depends(get_memory_service),
) -> BriefingResponse:
    notes, has_memory = memory.briefing(case, payload.cue)
    return BriefingResponse(case_id=case.case_id, notes=notes, has_memory=has_memory)


@router.get("", response_model=MemoryListResponse)
def case_memories(
    case: CaseRecord = Depends(get_authorized_case),
    memory: GeniffyMemoryService = Depends(get_memory_service),
) -> MemoryListResponse:
    memories, briefing_notes = memory.list_memories(case)
    return MemoryListResponse(memories=memories, briefing_notes=briefing_notes)


@router.post("/checkpoint", response_model=CheckpointResponse)
def save_checkpoint(
    checkpoint: ConfirmedCheckpoint,
    case: CaseRecord = Depends(get_authorized_case),
    memory: GeniffyMemoryService = Depends(get_memory_service),
) -> CheckpointResponse:
    status, briefing_notes = memory.save_checkpoint(case, checkpoint)
    return CheckpointResponse(
        status="saved", learning_status=status, briefing_notes=briefing_notes
    )


@router.patch(
    "/{memory_id}",
    response_model=CheckpointResponse,
)
def correct_checkpoint(
    checkpoint: ConfirmedCheckpoint,
    case: CaseRecord = Depends(get_authorized_case),
    memory_id: int = Path(ge=1),
    memory: GeniffyMemoryService = Depends(get_memory_service),
) -> CheckpointResponse:
    briefing_notes = memory.correct_checkpoint(case, memory_id, checkpoint)
    return CheckpointResponse(status="corrected", briefing_notes=briefing_notes)


@router.delete("", response_model=ForgetResponse)
def forget_case(
    confirmation: ForgetRequest,
    case: CaseRecord = Depends(get_authorized_case),
    memory: GeniffyMemoryService = Depends(get_memory_service),
) -> ForgetResponse:
    briefing_notes = memory.forget_case(case)
    return ForgetResponse(status="forgotten", briefing_notes=briefing_notes)
