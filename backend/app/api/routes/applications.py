"""Operator-scoped saved application APIs."""

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Operator
from app.schemas.application import (
    OperatorCreate,
    OperatorResponse,
    SavedApplicationCreate,
    SavedApplicationResponse,
    SavedApplicationUpdate,
)
from app.services.application_service import (
    create_application,
    create_operator,
    get_application,
    get_operator_by_token,
    list_applications,
    update_application,
)

router = APIRouter(prefix="/api", tags=["saved applications"])


def require_operator(
    x_operator_token: str = Header(..., alias="X-Operator-Token"),
    db: Session = Depends(get_db),
) -> Operator:
    operator = get_operator_by_token(db, x_operator_token)
    if operator is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid operator session.")
    return operator


@router.post("/operators", response_model=OperatorResponse, status_code=201)
def register_operator(
    payload: OperatorCreate, db: Session = Depends(get_db)
) -> Operator:
    return create_operator(db, payload.display_name)


@router.get("/operators/me", response_model=OperatorResponse)
def current_operator(operator: Operator = Depends(require_operator)) -> Operator:
    return operator


@router.post(
    "/applications",
    response_model=SavedApplicationResponse,
    status_code=201,
)
def save_application(
    payload: SavedApplicationCreate,
    operator: Operator = Depends(require_operator),
    db: Session = Depends(get_db),
) -> SavedApplicationResponse:
    application = create_application(
        db, operator, payload.title, payload.form_data
    )
    return SavedApplicationResponse.model_validate(application)


@router.get("/applications", response_model=list[SavedApplicationResponse])
def saved_applications(
    operator: Operator = Depends(require_operator),
    db: Session = Depends(get_db),
) -> list[SavedApplicationResponse]:
    return [
        SavedApplicationResponse.model_validate(application)
        for application in list_applications(db, operator)
    ]


@router.get("/applications/{application_id}", response_model=SavedApplicationResponse)
def saved_application(
    application_id: str,
    operator: Operator = Depends(require_operator),
    db: Session = Depends(get_db),
) -> SavedApplicationResponse:
    application = get_application(db, operator, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Saved application not found.")
    return SavedApplicationResponse.model_validate(application)


@router.patch("/applications/{application_id}", response_model=SavedApplicationResponse)
def update_saved_application(
    application_id: str,
    payload: SavedApplicationUpdate,
    operator: Operator = Depends(require_operator),
    db: Session = Depends(get_db),
) -> SavedApplicationResponse:
    application = get_application(db, operator, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Saved application not found.")
    updated = update_application(
        db,
        application,
        title=payload.title,
        form_data=payload.form_data,
        status=payload.status,
    )
    return SavedApplicationResponse.model_validate(updated)
