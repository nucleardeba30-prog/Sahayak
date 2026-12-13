"""Case loading and the demo's synthetic-case access boundary."""

import json
from functools import lru_cache
from pathlib import Path

from fastapi import HTTPException

from app.schemas.case import CaseRecord

_CASE_FILE = Path(__file__).resolve().parents[1] / "data" / "synthetic_cases.json"


@lru_cache(maxsize=1)
def _load_cases() -> tuple[CaseRecord, ...]:
    records = json.loads(_CASE_FILE.read_text(encoding="utf-8"))
    return tuple(CaseRecord.model_validate(record) for record in records)


def list_cases() -> list[CaseRecord]:
    return list(_load_cases())


def get_authorized_case(case_id: str) -> CaseRecord:
    """Resolve only a seeded synthetic case before any memory space is derived."""
    for case in _load_cases():
        if case.case_id == case_id:
            return case
    raise HTTPException(status_code=404, detail="Case not found.")
