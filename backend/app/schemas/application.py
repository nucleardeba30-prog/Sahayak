"""Operator and saved-application API schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class OperatorCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str = Field(min_length=1, max_length=100)


class OperatorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    display_name: str
    access_token: str | None = None
    created_at: datetime


class SavedApplicationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(default="Synthetic profile", min_length=1, max_length=200)
    form_data: dict[str, Any] = Field(default_factory=dict)
    status: Literal["draft"] = "draft"


class SavedApplicationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    form_data: dict[str, Any] | None = None
    status: Literal["draft"] | None = None


class SavedApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    operator_id: str
    title: str
    form_data: dict[str, Any]
    completion_percentage: int
    status: Literal["draft"]
    created_at: datetime
    updated_at: datetime
