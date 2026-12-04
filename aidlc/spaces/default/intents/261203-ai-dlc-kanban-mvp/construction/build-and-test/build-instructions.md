# Build Instructions

## Backend

From the workspace root:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Verification:

```powershell
curl.exe -sS http://127.0.0.1:8000/health
curl.exe -sS http://127.0.0.1:8000/api/units
```

## Frontend

From `frontend/`:

```powershell
npm.cmd install
npm.cmd run build
npm.cmd run dev
```

The Vite build writes `frontend/dist/`.

## Troubleshooting

- If PowerShell cannot run `npm`, use `npm.cmd`.
- If port 8000 is occupied, stop the existing process or configure another port and update Vite's API proxy.
- If SQLite reports it cannot open the configured database, ensure the parent directory and file are writable.
