
"""
Environment-based configuration for backend.
"""
from __future__ import annotations

import os
import logging
from pydantic import BaseModel


class Settings(BaseModel):
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "8000"))
    BACKEND_LOG_LEVEL: int = getattr(
        logging, os.getenv("BACKEND_LOG_LEVEL", "INFO").upper(), logging.INFO
    )
    BACKEND_ALLOWED_ORIGINS: str = os.getenv("BACKEND_ALLOWED_ORIGINS", "*")


settings = Settings()
