# Unit Test Instructions

## Framework

- Python: pytest
- FastAPI: TestClient
- Persistence: temporary SQLite database per test

## Exact Unit-Scoped Command

Run from the workspace root:

```powershell
python -m pytest tests -q
```

Before the first test cycle, install the Unit dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Test Scope

Minimal test coverage for U1:

- One happy-path test for unit creation.
- One happy-path test for unit listing and retrieval.
- One happy-path test for unit deletion.
- One test for first-run seed creation with exactly 12 units.
- One test proving seed data is preserved across restart.
- One test for missing-unit 404 behavior.
- One test for invalid create input 422 behavior.
- One test for SQLite unavailable behavior 503 behavior.
- One test for repository rollback on a failed write.

## Configuration

Use `pytest.ini` or `pyproject.toml` to set `testpaths = tests` and `python_files = test_*.py`.
