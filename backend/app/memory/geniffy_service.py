"""Server-only Geniffy integration for authorized synthetic cases."""

from __future__ import annotations

import logging
import re
from functools import lru_cache
from typing import Callable, TypeVar
from uuid import uuid4

from geniffy import AuthenticationError, Geniffy, GeniffyError

from app.schemas.case import CaseRecord, ConfirmedCheckpoint

logger = logging.getLogger(__name__)
_CASE_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_T = TypeVar("_T")

EMPTY_BRIEFING = "No prior confirmed case progress is known."


class MemoryIntegrationError(Exception):
    """Safe-to-display integration failure; never contains an API key."""

    def __init__(self, detail: str, request_id: str | None = None) -> None:
        super().__init__(detail)
        self.detail = detail
        self.request_id = request_id or uuid4().hex


class CheckpointLearningError(MemoryIntegrationError):
    """A checkpoint was not confirmed as learned by Geniffy."""


def _space_name(case: CaseRecord) -> str:
    case_id = case.case_id
    if not _CASE_ID_PATTERN.fullmatch(case_id):
        raise ValueError("The authorized case has an invalid opaque identifier.")
    return f"case_{case_id}"


def checkpoint_note(checkpoint: ConfirmedCheckpoint) -> str:
    """Serialize only allow-listed, operator-confirmed workflow metadata."""
    present = ", ".join(checkpoint.documents_present) or "none confirmed"
    missing = ", ".join(checkpoint.documents_missing) or "none reported"
    revisit = checkpoint.revisit_date.isoformat() if checkpoint.revisit_date else "not set"
    return (
        f"Confirmed workflow stage: {checkpoint.workflow_stage}. "
        f"Language: {checkpoint.language}. "
        f"Document types present: {present}. "
        f"Document types missing: {missing}. "
        f"Last confirmed action: {checkpoint.last_confirmed_action}. "
        f"Next action: {checkpoint.next_action}. "
        f"Revisit date: {revisit}. "
        "Historical checkpoint; reconfirm details with the operator before acting."
    )


class GeniffyMemoryService:
    """Use one server-side Geniffy client, binding every operation to a loaded case."""

    def __init__(self, client: Geniffy) -> None:
        self._client = client

    @staticmethod
    def _run(operation: Callable[[], _T]) -> _T:
        try:
            return operation()
        except GeniffyError as exc:
            detail = (
                "Geniffy credentials are missing or invalid."
                if isinstance(exc, AuthenticationError)
                else "Geniffy is temporarily unavailable. Retry or continue without remembered progress."
            )
            logger.error(
                "Geniffy operation failed",
                extra={
                    "request_id": exc.request_id or "unavailable",
                    "error_type": type(exc).__name__,
                },
            )
            raise MemoryIntegrationError(detail, exc.request_id) from exc

    def briefing(self, case: CaseRecord, cue: str) -> tuple[str, bool]:
        notes = self._run(
            lambda: self._client.space(_space_name(case)).briefing(cue=cue)
        )
        return (notes, True) if notes and notes.strip() else (EMPTY_BRIEFING, False)

    def list_memories(
        self, case: CaseRecord
    ) -> tuple[list[dict[str, str | int]], str]:
        briefing, _ = self.briefing(case, "Review saved case progress and controls")
        page = self._run(
            lambda: self._client.space(_space_name(case)).memories.list()
        )
        memories = [
            {
                "id": item.id,
                "text": item.text,
                "kind": item.kind,
                "status": item.status,
            }
            for item in page.memories
        ]
        return memories, briefing

    def save_checkpoint(
        self, case: CaseRecord, checkpoint: ConfirmedCheckpoint
    ) -> tuple[str, str]:
        briefing, _ = self.briefing(case, "Save the operator-confirmed case checkpoint")
        note = checkpoint_note(checkpoint)
        space = self._client.space(_space_name(case))

        def add_and_wait() -> str:
            source = space.memories.add(
                note,
                title="Operator-confirmed case checkpoint",
                external_id=f"sahayak-checkpoint-{case.case_id}",
            )
            learned = space.sources.wait(source.id)
            if learned.status != "learned":
                raise CheckpointLearningError(
                    "Geniffy has not finished learning this checkpoint. Retry before relying on it."
                )
            return learned.status

        return self._run(add_and_wait), briefing

    def correct_checkpoint(
        self, case: CaseRecord, memory_id: int, replacement: ConfirmedCheckpoint
    ) -> str:
        briefing, _ = self.briefing(case, "Correct an operator-confirmed case checkpoint")
        note = checkpoint_note(replacement)
        self._run(
            lambda: self._client.space(_space_name(case)).memories.correct(memory_id, note)
        )
        return briefing

    def forget_case(self, case: CaseRecord) -> str:
        briefing, _ = self.briefing(case, "Forget this case's Geniffy memory")
        space_name = _space_name(case)
        self._run(lambda: self._client.forget_space(space_name))
        return briefing


@lru_cache(maxsize=1)
def get_memory_service() -> GeniffyMemoryService:
    """Create one SDK client per process, on first use; the key stays server-side."""
    try:
        return GeniffyMemoryService(Geniffy())
    except AuthenticationError as exc:
        logger.error(
            "Geniffy client configuration failed",
            extra={
                "request_id": exc.request_id or "unavailable",
                "error_type": type(exc).__name__,
            },
        )
        raise MemoryIntegrationError(
            "Geniffy credentials are missing or invalid.", exc.request_id
        ) from exc
