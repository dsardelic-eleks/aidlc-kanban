import sqlite3

import pytest

from app.database import Database


def test_initialization_creates_shared_tables_and_required_pragmas(tmp_path):
    database = Database(tmp_path / "kanban.sqlite3")

    database.initialize()

    with database.connection() as connection:
        table_names = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert {
            "work_units",
            "workflow_paths",
            "approval_decisions",
            "transition_history",
            "seed_state",
        } <= table_names
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert connection.execute("PRAGMA busy_timeout").fetchone()[0] == 5000


def test_schema_rejects_unsupported_unit_types(tmp_path):
    database = Database(tmp_path / "kanban.sqlite3")
    database.initialize()

    with pytest.raises(sqlite3.IntegrityError):
        with database.transaction() as connection:
            connection.execute(
                """
                INSERT INTO work_units
                    (id, title, type, assignee, current_stage, approval_status)
                VALUES ('invalid', 'Invalid type', 'Epic', 'Alex',
                        'Intent Capture', 'Normal')
                """
            )

    with database.connection() as connection:
        assert connection.execute(
            "SELECT COUNT(*) FROM work_units WHERE id = 'invalid'"
        ).fetchone()[0] == 0


def test_related_records_cascade_when_a_unit_is_deleted(tmp_path):
    database = Database(tmp_path / "kanban.sqlite3")
    database.initialize()

    with database.transaction() as connection:
        connection.execute(
            """
            INSERT INTO work_units
                (id, title, type, assignee, current_stage, approval_status)
            VALUES ('unit-1', 'Support chat', 'Feature', 'Alex',
                    'Intent Capture', 'Normal')
            """
        )
        connection.execute(
            """
            INSERT INTO approval_decisions
                (id, unit_id, stage, decision, feedback, recorded_at)
            VALUES ('decision-1', 'unit-1', 'Scope Definition', 'Approve',
                    NULL, '2026-01-01T00:00:00+00:00')
            """
        )
        connection.execute(
            """
            INSERT INTO transition_history
                (id, unit_id, from_stage, to_stage, transition_type, recorded_at)
            VALUES ('history-1', 'unit-1', 'Intent Capture', 'Scope Definition',
                    'Move', '2026-01-01T00:00:00+00:00')
            """
        )

    with database.transaction() as connection:
        connection.execute("DELETE FROM work_units WHERE id = 'unit-1'")

    with database.connection() as connection:
        assert connection.execute(
            "SELECT COUNT(*) FROM approval_decisions"
        ).fetchone()[0] == 0
        assert connection.execute(
            "SELECT COUNT(*) FROM transition_history"
        ).fetchone()[0] == 0
