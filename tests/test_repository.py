import sqlite3

import pytest

from app.database import Database
from app.repository import UnitRepository


@pytest.fixture
def repository(tmp_path):
    database = Database(tmp_path / "kanban.sqlite3")
    database.initialize()
    return UnitRepository(database), database


def test_repository_create_list_get_and_delete(repository):
    unit_repository, _ = repository

    created = unit_repository.create_unit(
        "Add order status summaries",
        "Feature",
        "Alex",
        "Intent Capture",
    )

    assert created["id"]
    assert created["title"] == "Add order status summaries"
    assert created["currentStage"] == "Intent Capture"
    assert created["approvalStatus"] == "Normal"
    assert unit_repository.get_unit(created["id"]) == created
    assert unit_repository.list_units() == [created]
    assert unit_repository.delete_unit(created["id"]) is True
    assert unit_repository.get_unit(created["id"]) is None
    assert unit_repository.list_units() == []
    assert unit_repository.delete_unit(created["id"]) is False


def test_repository_returns_history_in_recorded_order(repository):
    unit_repository, database = repository
    created = unit_repository.create_unit(
        "Improve customer search",
        "Feature",
        "Priya",
        "Intent Capture",
    )

    with database.transaction() as connection:
        connection.executemany(
            """
            INSERT INTO transition_history
                (id, unit_id, from_stage, to_stage, transition_type, recorded_at)
            VALUES (?, ?, ?, ?, 'Move', ?)
            """,
            [
                (
                    "later",
                    created["id"],
                    "Domain Design",
                    "Code Generation",
                    "2026-03-02T10:00:00+00:00",
                ),
                (
                    "earlier",
                    created["id"],
                    "Intent Capture",
                    "Scope Definition",
                    "2026-03-01T10:00:00+00:00",
                ),
            ],
        )

    history = unit_repository.list_history(created["id"])
    assert [entry["id"] for entry in history] == ["earlier", "later"]


def test_failed_repository_write_rolls_back_without_creating_a_unit(repository):
    unit_repository, database = repository
    with database.transaction() as connection:
        connection.execute(
            """
            CREATE TRIGGER reject_unit_insert
            BEFORE INSERT ON work_units
            BEGIN
                SELECT RAISE(ABORT, 'simulated storage constraint failure');
            END
            """
        )

    with pytest.raises(sqlite3.IntegrityError):
        unit_repository.create_unit(
            "Create must roll back",
            "Feature",
            "Morgan",
            "Intent Capture",
        )

    assert unit_repository.list_units() == []


def test_repository_surfaces_an_unavailable_sqlite_store(tmp_path):
    database = Database(tmp_path / "kanban.sqlite3")
    database.initialize()
    unit_repository = UnitRepository(database)
    database.path = str(tmp_path / "missing-parent" / "unavailable.sqlite3")

    with pytest.raises(sqlite3.OperationalError):
        unit_repository.list_units()
