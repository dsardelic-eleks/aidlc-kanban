# U1 Code Summary

## What Was Implemented

- FastAPI application with health and unit CRUD routes.
- SQLite schema for work units, workflow paths, approval decisions, transition history, and seed state.
- Transactional first-run seed data for 12 AI Customer Support Assistant work units.
- Unit create, list, get, delete, and ordered history repository operations.
- Shared Pydantic request/response models and structured 400/404/409/422/503 error responses.
- Per-test temporary SQLite databases and pytest/TestClient coverage.

Lifecycle transition and approval behavior, their HTTP operations, and the React UI remain U2/U3 work. Their persistence tables and shared model shapes are present for downstream implementation.

## Local Startup (Windows, Python 3.12)

From the workspace root, install the declared dependencies and start the API:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The API listens at `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`. On first startup, SQLite creates `kanban.db` in the workspace root and seeds the 12 example units. Set `KANBAN_DATABASE_PATH` in PowerShell before starting to use another writable SQLite path:

```powershell
$env:KANBAN_DATABASE_PATH = "C:\path\to\kanban.db"
python -m uvicorn app.main:app --reload
```

The backend uses only Python and SQLite. Node.js commands for the separate Vite frontend are deferred until U3 introduces that frontend.

## Test Command

Run the Unit-scoped suite from the workspace root:

```powershell
python -m pytest tests -q
```

Python 3.12 dependencies are declared in `requirements.txt`; the suite uses pytest, FastAPI `TestClient`, and a separate temporary SQLite database for each test.
