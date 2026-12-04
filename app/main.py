"""FastAPI application exposing the U1 work-unit CRUD endpoints."""

from contextlib import asynccontextmanager
import os
from pathlib import Path
import sqlite3
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.constants import BOARD_PHASES, WORKFLOW_PATHS
from app.lifecycle import validate_transition
from app.lifecycle_service import LifecycleService
from app.database import Database
from app.models import (
    ApprovalRequest,
    BoardResponse,
    TransitionRequest,
    UnitCreateRequest,
    UnitHistoryEntry,
    UnitHistoryResponse,
    UnitResponse,
)
from app.repository import UnitRepository
from app.seed import seed_database


def _configured_database_path() -> str:
    return os.environ.get("KANBAN_DATABASE_PATH", "kanban.db")


def create_app(
    database_path: str | Path | None = None,
    *,
    seed_data: bool = True,
) -> FastAPI:
    """Build an isolated app instance; tests can supply a temporary database."""
    database = Database(database_path or _configured_database_path())
    repository = UnitRepository(database)
    lifecycle_service = LifecycleService(repository)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        database.initialize()
        if seed_data:
            seed_database(database)
        yield

    application = FastAPI(
        title="AI-DLC Kanban API",
        version="1.0.0",
        lifespan=lifespan,
    )
    application.state.database = database
    application.state.repository = repository

    @application.exception_handler(sqlite3.IntegrityError)
    async def handle_constraint_error(_, exception: sqlite3.IntegrityError):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "code": "CONSTRAINT_VIOLATION",
                "message": (
                    "The write conflicts with stored data. Check the supplied "
                    "values and retry."
                ),
            },
        )

    @application.exception_handler(sqlite3.Error)
    async def handle_store_error(_, exception: sqlite3.Error):
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "code": "STORE_UNAVAILABLE",
                "message": (
                    "SQLite is unavailable. Check that the configured database "
                    "path exists and is writable, then retry."
                ),
            },
        )

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _,
        exception: RequestValidationError,
    ):
        details = [
            {
                "field": ".".join(str(part) for part in error["loc"]),
                "reason": error["msg"],
            }
            for error in exception.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "code": "VALIDATION_FAILED",
                "message": (
                    "The request is invalid. Check required fields and "
                    "supported values."
                ),
                "details": details,
            },
        )

    @application.exception_handler(HTTPException)
    async def handle_http_error(_, exception: HTTPException):
        error_codes = {
            status.HTTP_400_BAD_REQUEST: "BAD_REQUEST",
            status.HTTP_404_NOT_FOUND: "NOT_FOUND",
            status.HTTP_409_CONFLICT: "CONFLICT",
            status.HTTP_422_UNPROCESSABLE_ENTITY: "INVALID_VALUE",
        }
        detail = exception.detail
        message = detail if isinstance(detail, str) else "The request could not be completed."
        return JSONResponse(
            status_code=exception.status_code,
            content={
                "code": error_codes.get(exception.status_code, "REQUEST_FAILED"),
                "message": message,
            },
            headers=exception.headers,
        )

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/api/units", response_model=list[UnitResponse])
    def list_units() -> list[dict[str, str]]:
        return repository.list_units()

    @application.get("/api/board", response_model=BoardResponse)
    def get_board() -> dict[str, object]:
        return {"phases": BOARD_PHASES, "units": repository.list_units()}

    @application.post(
        "/api/units",
        response_model=UnitResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_unit(
        request: UnitCreateRequest,
        response: Response,
    ) -> dict[str, str]:
        if request.initialStage not in WORKFLOW_PATHS[request.type]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="initialStage is not valid for the selected unit type.",
            )
        unit = repository.create_unit(
            request.title,
            request.type,
            request.assignee,
            request.initialStage,
        )
        response.headers["Location"] = f"/api/units/{unit['id']}"
        return unit

    @application.get("/api/units/{unit_id}", response_model=UnitResponse)
    def get_unit(unit_id: str) -> dict[str, str]:
        unit = repository.get_unit(unit_id)
        if unit is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work unit '{unit_id}' was not found.",
            )
        return unit

    @application.delete(
        "/api/units/{unit_id}",
        status_code=status.HTTP_204_NO_CONTENT,
    )
    def delete_unit(unit_id: str) -> Response:
        if not repository.delete_unit(unit_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work unit '{unit_id}' was not found.",
            )
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    @application.post(
        "/api/units/{unit_id}/transitions",
        response_model=UnitResponse,
    )
    def transition_unit(
        unit_id: str,
        request: TransitionRequest,
    ) -> dict[str, str]:
        unit = repository.get_unit(unit_id)
        if unit is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work unit '{unit_id}' was not found.",
            )
        if request.toStage not in WORKFLOW_PATHS[unit["type"]]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="toStage is not valid for the selected unit type.",
            )
        if unit["approvalStatus"] in (
            "Awaiting Approval",
            "Changes Requested",
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="The unit is awaiting approval and cannot advance.",
            )
        if not validate_transition(
            unit["type"],
            unit["currentStage"],
            request.toStage,
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="The proposed transition is not allowed by the workflow path.",
            )
        try:
            moved = lifecycle_service.move(unit_id, request.toStage)
        except ValueError as exception:
            message = str(exception)
            status_code = (
                status.HTTP_422_UNPROCESSABLE_ENTITY
                if "not allowed" in message
                else status.HTTP_409_CONFLICT
            )
            raise HTTPException(status_code=status_code, detail=message)
        if moved is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work unit '{unit_id}' was not found.",
            )
        return moved

    @application.post(
        "/api/units/{unit_id}/approvals",
        response_model=UnitResponse,
    )
    def decide_unit_approval(
        unit_id: str,
        request: ApprovalRequest,
    ) -> dict[str, str]:
        unit = repository.get_unit(unit_id)
        if unit is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work unit '{unit_id}' was not found.",
            )
        if request.decision == "Reject":
            if request.feedback is None or not request.feedback.strip():
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="feedback is required when rejecting an approval.",
                )
            feedback = request.feedback.strip()
        else:
            feedback = None
        if unit["approvalStatus"] not in (
            "Awaiting Approval",
            "Changes Requested",
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="The unit is not awaiting approval.",
            )
        try:
            decided = lifecycle_service.decide(
                unit_id,
                request.decision,
                feedback,
            )
        except ValueError as exception:
            message = str(exception)
            status_code = (
                status.HTTP_422_UNPROCESSABLE_ENTITY
                if "feedback" in message
                else status.HTTP_409_CONFLICT
            )
            raise HTTPException(status_code=status_code, detail=message)
        if decided is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work unit '{unit_id}' was not found.",
            )
        return decided

    @application.get(
        "/api/units/{unit_id}/history",
        response_model=UnitHistoryResponse,
    )
    def get_unit_history(unit_id: str) -> dict[str, object]:
        history = lifecycle_service.history(unit_id)
        if history is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work unit '{unit_id}' was not found.",
            )
        entries = [
            UnitHistoryEntry(**entry)
            for entry in history
        ]
        return {"unitId": unit_id, "entries": entries}

    return application


app = create_app()
