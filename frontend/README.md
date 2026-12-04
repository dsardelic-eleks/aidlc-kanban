# AI-DLC Kanban frontend

The React 18 + TypeScript frontend runs separately from the FastAPI backend during local development.

## Prerequisites

- Node.js 20 or newer and npm
- The FastAPI backend running at `http://127.0.0.1:8000`

## Start locally on Windows

From `frontend/`, install the declared packages and start Vite:

```powershell
npm.cmd install
npm.cmd run dev
```

Open the local URL printed by Vite (normally `http://localhost:5173`). Start the backend separately from the workspace root with `python -m uvicorn app.main:app --reload`.

Vite proxies `/api` requests to `http://127.0.0.1:8000` during development, so the browser does not need a cross-origin API policy. Set `VITE_API_BASE_URL` before starting Vite to use another backend address; for a separately hosted production API, configure that API to allow the frontend origin.

## Verify and build

Run the unit-scoped frontend tests from `frontend/`:

```powershell
npm.cmd test -- --run
```

Create the production bundle:

```powershell
npm.cmd run build
```

Vite writes the production build to `frontend/dist/`. Preview it locally with `npm.cmd run preview`.
