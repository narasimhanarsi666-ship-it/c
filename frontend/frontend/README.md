
# Frontend (FastAPI + Jinja2)

A minimal FastAPI frontend that renders Jinja templates and consumes the backend API.

## Run

```bash
cd frontend
uvicorn app.main:app --host 0.0.0.0 --port 9000 --reload
```

## Environment

- `FRONTEND_HOST` (default: `0.0.0.0`)
- `FRONTEND_PORT` (default: `9000`)
- `FRONTEND_LOG_LEVEL` (default: `INFO`)
- `BACKEND_BASE_URL` (default: `http://localhost:8000`)
