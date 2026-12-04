"""Pydantic models for the shared REST representation."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


UnitType = Literal["Feature", "Bug", "Refactoring", "Technical Task"]
Assignee = Literal["Alex", "Morgan", "Priya", "Sam"]
ApprovalStatus = Literal[
    "Normal",
    "Awaiting Approval",
    "Approved",
    "Changes Requested",
]


class UnitCreateRequest(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    title: str = Field(min_length=1)
    type: UnitType
    assignee: Assignee
    initialStage: str = Field(min_length=1)

    @field_validator("title", "initialStage")
    @classmethod
    def strip_nonblank_values(cls, value: str) -> str:
        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("This value must not be blank.")
        return normalized_value


class UnitResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    title: str
    type: UnitType
    assignee: Assignee
    currentStage: str
    approvalStatus: ApprovalStatus


class TransitionRequest(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    toStage: str = Field(min_length=1)

    @field_validator("toStage")
    @classmethod
    def strip_transition_stage(cls, value: str) -> str:
        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("This value must not be blank.")
        return normalized_value


class ApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    decision: Literal["Approve", "Reject"]
    feedback: str | None = None


class UnitHistoryEntry(BaseModel):
    id: str
    type: Literal["Move", "Approve", "Reject"]
    fromStage: str
    toStage: str
    recordedAt: datetime
    feedback: str | None = None


class UnitHistoryResponse(BaseModel):
    unitId: str
    entries: list[UnitHistoryEntry]


class BoardPhase(BaseModel):
    name: str
    stages: list[str]


class BoardResponse(BaseModel):
    phases: list[BoardPhase]
    units: list[UnitResponse]


class ErrorDetail(BaseModel):
    field: str
    reason: str


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] | None = None
