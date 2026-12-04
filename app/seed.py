"""First-run project data for the AI-DLC Kanban prototype."""

import json

from app.constants import (
    GATE_STAGES,
    PROJECT_NAME,
    SEED_UNIT_COUNT,
    WORKFLOW_PATHS,
)
from app.database import Database


SEED_UNITS = (
    ("seed-001", "Map customer support intake needs", "Feature", "Alex",
     "Requirements Analysis", "Normal"),
    ("seed-002", "Define escalation policy", "Feature", "Morgan",
     "Scope Definition", "Awaiting Approval"),
    ("seed-003", "Design conversation handoff", "Feature", "Priya",
     "Domain Design", "Changes Requested"),
    ("seed-004", "Build support conversation timeline", "Feature", "Sam",
     "Code Generation", "Approved"),
    ("seed-005", "Verify refund guidance responses", "Feature", "Alex",
     "Build and Test", "Normal"),
    ("seed-006", "Release agent handoff workflow", "Feature", "Morgan",
     "Deployment Execution", "Normal"),
    ("seed-007", "Review support response quality", "Feature", "Priya",
     "Observability", "Normal"),
    ("seed-008", "Fix duplicate ticket creation", "Bug", "Sam",
     "Scope Definition", "Awaiting Approval"),
    ("seed-009", "Correct incorrect order lookup", "Bug", "Alex",
     "Code Generation", "Normal"),
    ("seed-010", "Resolve missing chat transcript", "Bug", "Morgan",
     "Build and Test", "Approved"),
    ("seed-011", "Simplify support intent matching", "Refactoring", "Priya",
     "Domain Design", "Normal"),
    ("seed-012", "Document local support data refresh", "Technical Task", "Sam",
     "Code Generation", "Normal"),
)


def seed_database(database: Database) -> None:
    """Atomically seed workflows and 12 units once per project database."""
    with database.transaction() as connection:
        seed_exists = connection.execute(
            "SELECT 1 FROM seed_state WHERE project_name = ?",
            (PROJECT_NAME,),
        ).fetchone()
        if seed_exists:
            return

        for unit_type, stages in WORKFLOW_PATHS.items():
            connection.execute(
                """
                INSERT INTO workflow_paths (unit_type, ordered_stages, gate_stages)
                VALUES (?, ?, ?)
                """,
                (
                    unit_type,
                    json.dumps(stages),
                    json.dumps(GATE_STAGES),
                ),
            )

        connection.executemany(
            """
            INSERT INTO work_units
                (id, title, type, assignee, current_stage, approval_status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            SEED_UNITS,
        )
        connection.execute(
            """
            INSERT INTO seed_state (project_name, seeded_unit_count)
            VALUES (?, ?)
            """,
            (PROJECT_NAME, SEED_UNIT_COUNT),
        )
