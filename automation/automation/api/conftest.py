
"""
API conftest:
- Provides api_base_url and http (requests.Session) fixtures
- Verifies backend availability once per test session
- Logs to console and file
"""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
import os

import pytest
import requests


def _configure_logging():
    logger = logging.getLogger("api")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s | %(message)s")

    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)

    fh = RotatingFileHandler("api-tests.log", maxBytes=1_000_000, backupCount=2, encoding="utf-8")
    fh.setLevel(logging.INFO)
    fh.setFormatter(fmt)

    logger.addHandler(ch)
    logger.addHandler(fh)
    return logger


_configure_logging()


@pytest.fixture(scope="session")
def api_base_url():
    return os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")


@pytest.fixture(scope="session")
def http(api_base_url):
    # single availability check with timeout (no sleep)
    r = requests.get(f"{api_base_url}/health", timeout=20)
    assert r.ok, "Backend not available"
    s = requests.Session()
    yield s
    s.close()
