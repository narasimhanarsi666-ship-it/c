
"""
UI conftest:
- Provides browser fixture (headless Chrome)
- Provides ui_base_url and backend_base_url fixtures
- Uses explicit waits only in tests; here we only perform simple availability checks (single request with timeout)
- Logs to console and file
"""
from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler

import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager


def _configure_logging():
    logger = logging.getLogger("ui")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s | %(message)s")

    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)

    fh = RotatingFileHandler("ui-tests.log", maxBytes=1_000_000, backupCount=2, encoding="utf-8")
    fh.setLevel(logging.INFO)
    fh.setFormatter(fmt)

    logger.addHandler(ch)
    logger.addHandler(fh)
    return logger


_configure_logging()


@pytest.fixture(scope="session")
def ui_base_url():
    return os.getenv("FRONTEND_URL", "http://localhost:9000").rstrip("/")


@pytest.fixture(scope="session")
def backend_base_url():
    return os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")


@pytest.fixture(scope="session")
def browser(ui_base_url, backend_base_url):
    # Verify services are up (single call with timeout; no sleep)
    r = requests.get(f"{ui_base_url}/", timeout=20)
    assert r.ok, "Frontend not available"
    r = requests.get(f"{backend_base_url}/health", timeout=20)
    assert r.ok, "Backend not available"

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1366,768")

    service = ChromeService(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    yield driver
    driver.quit()
