import json

from app.constants import PROJECT_NAME
from app.database import Database
from app.seed import seed_database


def test_first_run_seeds_exactly_twelve_units_and_workflow_paths(tmp_path):
    database = Database(tmp_path / "kanban.sqlite3")
    database.initialize()

    seed_database(database)

    with database.connection() as connection:
        assert connection.execute(
            "SELECT COUNT(*) FROM work_units"
        ).fetchone()[0] == 12
        assert connection.execute(
            "SELECT seeded_unit_count FROM seed_state WHERE project_name = ?",
            (PROJECT_NAME,),
        ).fetchone()[0] == 12
        assert connection.execute(
            "SELECT COUNT(*) FROM workflow_paths"
        ).fetchone()[0] == 4
        bug_path = json.loads(
            connection.execute(
                "SELECT ordered_stages FROM workflow_paths WHERE unit_type = 'Bug'"
            ).fetchone()[0]
        )
        assert bug_path == [
            "Scope Definition",
            "Domain Design",
            "Code Generation",
            "Build and Test",
        ]
        statuses = {
            row[0]
            for row in connection.execute(
                "SELECT DISTINCT approval_status FROM work_units"
            )
        }
        assert {"Normal", "Awaiting Approval", "Changes Requested"} <= statuses


def test_restarting_seed_preserves_existing_data_without_reseeding(tmp_path):
    database_path = tmp_path / "kanban.sqlite3"
    first_database = Database(database_path)
    first_database.initialize()
    seed_database(first_database)

    with first_database.transaction() as connection:
        connection.execute(
            "UPDATE work_units SET title = ? WHERE id = ?",
            ("Edited support intake title", "seed-001"),
        )
        connection.execute("DELETE FROM work_units WHERE id = 'seed-002'")

    restarted_database = Database(database_path)
    restarted_database.initialize()
    seed_database(restarted_database)

    with restarted_database.connection() as connection:
        units = connection.execute(
            "SELECT id, title FROM work_units ORDER BY id"
        ).fetchall()
        assert len(units) == 11
        assert connection.execute(
            "SELECT title FROM work_units WHERE id = 'seed-001'"
        ).fetchone()[0] == "Edited support intake title"
        assert connection.execute(
            "SELECT 1 FROM work_units WHERE id = 'seed-002'"
        ).fetchone() is None
