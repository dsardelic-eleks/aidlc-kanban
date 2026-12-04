"""SQLite schema and connection management for the local Kanban store."""

from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Iterator


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS work_units (
    id TEXT PRIMARY KEY NOT NULL UNIQUE,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    type TEXT NOT NULL CHECK (
        type IN ('Feature', 'Bug', 'Refactoring', 'Technical Task')
    ),
    assignee TEXT NOT NULL CHECK (assignee IN ('Alex', 'Morgan', 'Priya', 'Sam')),
    current_stage TEXT NOT NULL CHECK (current_stage IN (
        'Intent Capture', 'Scope Definition', 'Requirements Analysis',
        'Domain Design', 'Units Generation', 'Contract Design',
        'Code Generation', 'Build and Test', 'Deployment Execution',
        'Observability', 'Feedback'
    )),
    approval_status TEXT NOT NULL CHECK (approval_status IN (
        'Normal', 'Awaiting Approval', 'Approved', 'Changes Requested'
    ))
);

CREATE TABLE IF NOT EXISTS workflow_paths (
    unit_type TEXT PRIMARY KEY NOT NULL CHECK (
        unit_type IN ('Feature', 'Bug', 'Refactoring', 'Technical Task')
    ),
    ordered_stages TEXT NOT NULL,
    gate_stages TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS approval_decisions (
    id TEXT PRIMARY KEY NOT NULL UNIQUE,
    unit_id TEXT NOT NULL REFERENCES work_units(id) ON DELETE CASCADE,
    stage TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('Approve', 'Reject')),
    feedback TEXT,
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transition_history (
    id TEXT PRIMARY KEY NOT NULL UNIQUE,
    unit_id TEXT NOT NULL REFERENCES work_units(id) ON DELETE CASCADE,
    from_stage TEXT NOT NULL,
    to_stage TEXT NOT NULL,
    transition_type TEXT NOT NULL CHECK (
        transition_type IN ('Move', 'Approve', 'Reject')
    ),
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS seed_state (
    project_name TEXT PRIMARY KEY NOT NULL CHECK (
        project_name = 'AI Customer Support Assistant'
    ),
    seeded_unit_count INTEGER NOT NULL CHECK (seeded_unit_count = 12)
);

CREATE INDEX IF NOT EXISTS idx_approval_decisions_unit_id
    ON approval_decisions(unit_id);
CREATE INDEX IF NOT EXISTS idx_transition_history_unit_time
    ON transition_history(unit_id, recorded_at, id);
"""


class Database:
    """Creates short-lived SQLite connections with the required pragmas."""

    def __init__(self, path: str | Path):
        self.path = str(path)

    def open_connection(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=5.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        connection = self.open_connection()
        try:
            yield connection
        finally:
            connection.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        connection = self.open_connection()
        try:
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        """Create all shared tables and indexes if they do not already exist."""
        with self.connection() as connection:
            connection.executescript(SCHEMA_SQL)
