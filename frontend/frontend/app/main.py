
"""
Frontend FastAPI application that renders Jinja2 templates
and consumes the backend API.

Routes:
- GET /           -> Render index
- POST /add       -> Add item via backend API
- POST /coupon    -> Apply coupon via backend API
- GET  /summary   -> Ajax-friendly JSON summary passthrough (optional)

Run:
    uvicorn app.main:app --host 0.0.0.0 --port 9000 --reload

Environment:
    FRONTEND_HOST=0.0.0.0
    FRONTEND_PORT=9000
    FRONTEND_LOG_LEVEL=INFO
    BACKEND_BASE_URL=http://localhost:8000
"""
from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional, Dict, Any

import requests
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


def _configure_logging() -> logging.Logger:
    logger = logging.getLogger("frontend")
    if logger.handlers:
        return logger

    level_name = os.getenv("FRONTEND_LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logger.setLevel(level)

    log_dir = Path(__file__).resolve().parent
    log_file = log_dir / "frontend.log"

    fmt = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s | %(message)s")

    ch = logging.StreamHandler()
    ch.setLevel(level)
    ch.setFormatter(fmt)

    fh = RotatingFileHandler(str(log_file), maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    fh.setLevel(level)
    fh.setFormatter(fmt)

    logger.addHandler(ch)
    logger.addHandler(fh)
    logger.debug("Frontend logging configured.")
    return logger


log = _configure_logging()
app = FastAPI(title="E-commerce Frontend", version="1.0.0")

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Static files
static_dir = BASE_DIR / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://localhost:8000").rstrip("/")
log.info("Using BACKEND_BASE_URL = %s", BACKEND_BASE_URL)


def _backend_get(path: str) -> Dict[str, Any]:
    url = f"{BACKEND_BASE_URL}{path}"
    log.debug("GET %s", url)
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    return r.json()

def _backend_post(path: str, json: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    url = f"{BACKEND_BASE_URL}{path}"
    log.debug("POST %s -> %s", url, json)
    r = requests.post(url, json=json or {}, timeout=20)
    r.raise_for_status()
    return r.json()


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    """
    Render the home page with current cart and summary.
    """
    try:
        cart = _backend_get("/api/cart")
        summary = _backend_post("/api/checkout", {})
        message = None
        error = None
    except Exception as ex:
        cart = {"items": {}, "coupon": None}
        summary = {"cart": cart, "pricing": {"subtotal": 0, "discount": 0, "tax": 0, "shipping": 0, "total": 0}}
        message = None
        error = f"Backend unavailable: {ex}"
        log.exception("Error loading index.")
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "cart": cart, "summary": summary, "message": message, "error": error},
    )


@app.post("/add")
def add_item(
    request: Request,
    sku: str = Form(...),
    name: str = Form(...),
    price: float = Form(...),
    quantity: int = Form(...),
):
    """
    Add an item to the cart via the backend API and redirect back to index.
    """
    try:
        _backend_post("/api/cart/items", {"sku": sku.strip(), "name": name.strip(), "price": price, "quantity": quantity})
        msg = "Item added."
        log.info("Item added via frontend form: %s (%s)", name, sku)
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie("flash", msg)
        return response
    except Exception as ex:
        log.exception("Error adding item through frontend.")
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie("flash_error", f"Failed to add item: {ex}")
        return response


@app.post("/coupon")
def apply_coupon(request: Request, coupon: str = Form("")):
    """
    Apply or clear a coupon via the backend API and redirect back to index.
    """
    try:
        _backend_post("/api/cart/apply-coupon", {"code": coupon.strip()})
        msg = "Coupon applied." if coupon.strip() else "Coupon cleared."
        log.info("Coupon changed to '%s'", coupon.strip())
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie("flash", msg)
        return response
    except Exception as ex:
        log.exception("Error applying coupon through frontend.")
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie("flash_error", f"Failed to apply coupon: {ex}")
        return response


@app.get("/summary")
def json_summary():
    """
    Optional helper to fetch summary as JSON from frontend (passthrough).
    Useful for AJAX examples (not required by Selenium test).
    """
    try:
        return JSONResponse(_backend_post("/api/checkout", {}))
    except Exception as ex:
        log.exception("Error fetching summary passthrough.")
        return JSONResponse({"error": str(ex)}, status_code=502)


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("FRONTEND_HOST", "0.0.0.0")
    port = int(os.getenv("FRONTEND_PORT", "9000"))
    uvicorn.run("app.main:app", host=host, port=port, reload=True)
