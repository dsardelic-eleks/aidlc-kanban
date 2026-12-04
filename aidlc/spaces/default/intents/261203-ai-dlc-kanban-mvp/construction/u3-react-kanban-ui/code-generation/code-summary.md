# U3 Code Summary

## What Was Implemented

- Vite React 18 and TypeScript application under `frontend/`, with responsive lifecycle phases, stage columns, unit cards, and stable test IDs for interactive controls.
- Typed API client operations for board and unit reads, create/delete, transitions, approvals, and history, including surfaced API failures and bounded retries for read timeouts/503 responses.
- Type-specific create-stage choices, drag-and-drop requests validated by the backend, deletion, approval/rejection controls, and visible approval/change-request states.
- Loading, empty-board, operation feedback, and API error/reload states.
- FastAPI `GET /api/board` response using the existing board phase constants and persisted unit list. The approved contract named this endpoint, but it was missing from the existing API; an endpoint regression test was added without changing existing U1/U2 behavior.
- Focused Vitest/React Testing Library coverage for the seeded board, create/delete, valid and invalid moves, approval/rejection, and loading/empty/error behavior.

## Local Development

Install and start the backend from the workspace root:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

In another terminal, from `frontend/`, install and start Vite:

```powershell
npm.cmd install
npm.cmd run dev
```

Vite proxies `/api` calls to `http://127.0.0.1:8000`. Configure `VITE_API_BASE_URL` when the API is hosted elsewhere. See `frontend/README.md` for test, build, and preview commands.

## Verification

- Frontend tests: `npm.cmd test -- --run` — 9 passed.
- Frontend production build: `npm.cmd run build` — passed; Vite emits `frontend/dist/` (HTML, CSS, and JavaScript bundles).
- Backend regression suite: `python -m pytest tests -q` — 40 passed.
- Frontend dependency audit: `npm.cmd audit` — 0 vulnerabilities.
