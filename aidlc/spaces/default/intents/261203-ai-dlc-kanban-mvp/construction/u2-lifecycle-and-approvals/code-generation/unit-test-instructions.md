# Unit Test Instructions

## Framework

- Python: pytest
- FastAPI: TestClient
- Persistence: temporary SQLite database per test

## Exact Unit-Scoped Command

Run from the workspace root:

```text
"C:\Users\dino.sardelic\AppData\Local\Programs\Python\Python312\python.exe" -m pytest tests -q
```

## Test Scope

- Feature and Bug workflow happy-path tests.
- Invalid transition 409 tests.
- Gate blocking and approval/rejection tests.
- Rejection without feedback 422 tests.
- History ordering and atomic rollback tests.
- Existing U1 CRUD tests must remain green.
