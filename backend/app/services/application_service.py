"""Database operations for operator-scoped saved applications."""

from __future__ import annotations

from secrets import token_urlsafe
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Operator, SavedApplication

_PROFILE_FIELDS = (
    "declared_residence_state",
    "document_residence_state",
    "confirmed_residence_state",
    "district",
    "course_level",
    "qualifying_exam_board",
    "qualifying_marks_percent",
    "qualifying_exam_year",
    "no_year_gap",
    "annual_family_income_inr",
    "post_matric_study",
    "recognized_course",
    "social_category",
    "nsp_otr_complete",
)
_DOCUMENT_TYPES = (
    "domicile_proof",
    "latest_qualifying_marksheet",
    "family_income_certificate",
    "bank_passbook",
    "caste_certificate",
    "tribe_certificate",
    "nsp_otr",
)


def calculate_completion(form_data: dict[str, object]) -> int:
    completed = sum(
        1
        for field in _PROFILE_FIELDS
        if form_data.get(field) not in (None, "")
    )
    documents = form_data.get("documents")
    if isinstance(documents, dict):
        completed += sum(
            1
            for document_type in _DOCUMENT_TYPES
            if documents.get(document_type) not in (None, "")
        )
    return round(completed * 100 / (len(_PROFILE_FIELDS) + len(_DOCUMENT_TYPES)))


def create_operator(db: Session, display_name: str) -> Operator:
    operator = Operator(
        id=str(uuid4()),
        display_name=display_name,
        access_token=token_urlsafe(32),
    )
    db.add(operator)
    db.commit()
    db.refresh(operator)
    return operator


def get_operator_by_token(db: Session, access_token: str) -> Operator | None:
    return db.scalar(select(Operator).where(Operator.access_token == access_token))


def create_application(
    db: Session,
    operator: Operator,
    title: str,
    form_data: dict[str, object],
) -> SavedApplication:
    application = SavedApplication(
        id=str(uuid4()),
        operator_id=operator.id,
        title=title,
        form_data=form_data,
        completion_percentage=calculate_completion(form_data),
        status="draft",
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


def list_applications(db: Session, operator: Operator) -> list[SavedApplication]:
    return list(
        db.scalars(
            select(SavedApplication)
            .where(SavedApplication.operator_id == operator.id)
            .order_by(SavedApplication.updated_at.desc())
        )
    )


def get_application(
    db: Session, operator: Operator, application_id: str
) -> SavedApplication | None:
    return db.scalar(
        select(SavedApplication).where(
            SavedApplication.id == application_id,
            SavedApplication.operator_id == operator.id,
        )
    )


def update_application(
    db: Session,
    application: SavedApplication,
    *,
    title: str | None,
    form_data: dict[str, object] | None,
    status: str | None,
) -> SavedApplication:
    if title is not None:
        application.title = title
    if form_data is not None:
        application.form_data = form_data
        application.completion_percentage = calculate_completion(form_data)
    if status is not None:
        application.status = status
    db.commit()
    db.refresh(application)
    return application
