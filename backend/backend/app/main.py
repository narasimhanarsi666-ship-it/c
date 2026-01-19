
"""
Main entrypoint for the FastAPI backend.

- Wires routes
- Configures CORS
- Configures structured logging to console and file
- Exposes /health endpoint

Run:
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
Environment:
    BACKEND_HOST=0.0.0.0
    BACKEND_PORT=8000
    BACKEND_LOG_LEVEL=INFO
    BACKEND_ALLOWED_ORIGINS=*
"""
from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import router as api_router
from .core.config import settings


def _configure_logging() -> logging.Logger:
    """Configure logging to console and file with rotation."""
    logger = logging.getLogger("backend")
    if logger.handlers:
        # Already configured (avoid duplicate handlers in reload)
        return logger

    logger.setLevel(settings.BACKEND_LOG_LEVEL)

    log_dir = Path(__file__).resolve().parent
    log_file = log_dir / "backend.log"

    formatter = logging.Formatter(
        fmt="[%(asctime)s] %(levelname)s %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(settings.BACKEND_LOG_LEVEL)
    ch.setFormatter(formatter)

    # File handler (rotating)
    fh = RotatingFileHandler(
        filename=str(log_file), maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    fh.setLevel(settings.BACKEND_LOG_LEVEL)
    fh.setFormatter(formatter)

    logger.addHandler(ch)
    logger.addHandler(fh)

    logger.debug("Backend logging configured.")
    return logger


logger = _configure_logging()

app = FastAPI(
    title="E-commerce Backend",
    version="1.0.0",
    description="FastAPI backend exposing cart, checkout, payment, and order endpoints.",
)

# CORS
allow_origins = [o.strip() for o in settings.BACKEND_ALLOWED_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
logger.info("CORS configured with allowed origins: %s", allow_origins or ["*"])

# Routers
app.include_router(api_router, prefix="/api")

@app.get("/health", tags=["system"])
def health():
    """Simple health endpoint."""
    logger.debug("Health check called.")
    return {"status": "ok"}


# Helpful for `uvicorn app.main:app`
if __name__ == "__main__":
    import uvicorn

    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", "8000"))
    uvicorn.run("app.main:app", host=host, port=port, reload=True)
