"""Persistence operations for work units and their ordered transition history."""

import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from app.database import Database


def _unit_from_row(row: sqlite3.Row) -> dict[str, str]:
    return {
        "id": row["id"],
        "title": row["title"],
        "type": row["type"],
        "assignee": row["assignee"],
        "currentStage": row["current_stage"],
        "approvalStatus": row["approval_status"],
    }


class UnitRepository:
    """Implements the U1 unit CRUD and history read data-access contract."""

    def __init__(self, database: Database):
        self.database = database

    def create_unit(
        self,
        title: str,
        unit_type: str,
        assignee: str,
        initial_stage: str,
    ) -> dict[str, str]:
        unit_id = str(uuid4())
        with self.database.transaction() as connection:
            connection.execute(
                """
                INSERT INTO work_units
                    (id, title, type, assignee, current_stage, approval_status)
                VALUES (?, ?, ?, ?, ?, 'Normal')
                """,
                (unit_id, title, unit_type, assignee, initial_stage),
            )
            row = connection.execute(
                "SELECT * FROM work_units WHERE id = ?",
                (unit_id,),
            ).fetchone()
            if row is None:
                raise RuntimeError("The created work unit could not be read back.")
            return _unit_from_row(row)

    def list_units(self) -> list[dict[str, str]]:
        with self.database.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM work_units ORDER BY id"
            ).fetchall()
        return [_unit_from_row(row) for row in rows]

    def get_unit(self, unit_id: str) -> dict[str, str] | None:
        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT * FROM work_units WHERE id = ?",
                (unit_id,),
            ).fetchone()
        return _unit_from_row(row) if row is not None else None

    def delete_unit(self, unit_id: str) -> bool:
        with self.database.transaction() as connection:
            result = connection.execute(
                "DELETE FROM work_units WHERE id = ?",
                (unit_id,),
            )
            return result.rowcount == 1

    def list_history(self, unit_id: str) -> list[dict[str, str]]:
        with self.database.connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    th.id,
                    th.from_stage,
                    th.to_stage,
                    th.transition_type,
                    th.recorded_at,
                    ad.feedback
                FROM transition_history th
                LEFT JOIN approval_decisions ad
                    ON ad.unit_id = th.unit_id
                    AND ad.recorded_at = th.recorded_at
                    AND ad.stage = th.from_stage
                WHERE th.unit_id = ?
                ORDER BY th.recorded_at, th.rowid
                """,
                (unit_id,),
            ).fetchall()
        return [
            {
                "id": row["id"],
                "type": row["transition_type"],
                "fromStage": row["from_stage"],
                "toStage": row["to_stage"],
                "recordedAt": row["recorded_at"],
                "feedback": row["feedback"],
            }
            for row in rows
        ]

    def move_unit(self, unit_id: str, to_stage: str) -> dict[str, str] | None:
        now = datetime.now(timezone.utc).isoformat()
        with self.database.transaction() as connection:
            row = connection.execute(
                "SELECT * FROM work_units WHERE id = ?",
                (unit_id,),
            ).fetchone()
            if row is None:
                return None
            if row["approval_status"] in ("Awaiting Approval", "Changes Requested"):
                raise ValueError("approval pending")

            from_stage = row["current_stage"]
            approval_status = "Awaiting Approval" if to_stage in (
                "Scope Definition",
                "Domain Design",
                "Build and Test",
            ) else "Normal"
            connection.execute(
                """
                UPDATE work_units
                SET current_stage = ?, approval_status = ?
                WHERE id = ?
                """,
                (to_stage, approval_status, unit_id),
            )
            connection.execute(
                """
                INSERT INTO transition_history
                    (id, unit_id, from_stage, to_stage, transition_type, recorded_at)
                VALUES (?, ?, ?, ?, 'Move', ?)
                """,
                (str(uuid4()), unit_id, from_stage, to_stage, now),
            )
            updated = connection.execute(
                "SELECT * FROM work_units WHERE id = ?",
                (unit_id,),
            ).fetchone()
            return _unit_from_row(updated)

    def decide_approval(
        self,
        unit_id: str,
        decision: str,
        feedback: str | None,
    ) -> dict[str, str] | None:
        now = datetime.now(timezone.utc).isoformat()
        with self.database.transaction() as connection:
            row = connection.execute(
                "SELECT * FROM work_units WHERE id = ?",
                (unit_id,),
            ).fetchone()
            if row is None:
                return None
            if row["approval_status"] not in (
                "Awaiting Approval",
                "Changes Requested",
            ):
                raise ValueError("approval not pending")

            gate_stage = row["current_stage"]
            if decision == "Reject":
                approval_status = "Changes Requested"
                to_stage = gate_stage
            else:
                approval_status = "Approved"
                from app.lifecycle import next_stage
                following_stage = next_stage(row["type"], gate_stage)
                to_stage = following_stage or gate_stage
                approval_status = "Approved" if following_stage is not None else "Approved"

            connection.execute(
                """
                UPDATE work_units
                SET current_stage = ?, approval_status = ?
                WHERE id = ?
                """,
                (to_stage, approval_status, unit_id),
            )
            connection.execute(
                """
                INSERT INTO approval_decisions
                    (id, unit_id, stage, decision, feedback, recorded_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (str(uuid4()), unit_id, gate_stage, decision, feedback, now),
            )
            connection.execute(
                """
                INSERT INTO transition_history
                    (id, unit_id, from_stage, to_stage, transition_type, recorded_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    str(uuid4()),
                    unit_id,
                    gate_stage,
                    to_stage,
                    decision,
                    now,
                ),
            )
            updated = connection.execute(
                "SELECT * FROM work_units WHERE id = ?",
                (unit_id,),
            ).fetchone()
            return _unit_from_row(updated)
