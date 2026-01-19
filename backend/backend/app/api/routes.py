
"""
API routes for the backend.

Endpoints:
- /api/cart
- /api/cart/items
- /api/cart/apply-coupon
- /api/checkout
- /api/payment
- /api/order

All logic is delegated to the service layer.
"""
from __future__ import annotations

import logging
from fastapi import APIRouter, HTTPException
from ..models.schemas import (
    CartItemIn,
    CouponIn,
    PaymentIn,
    CheckoutSummary,
    OrderOut,
)
from ..services.service import EcomService

router = APIRouter()
log = logging.getLogger("backend.api")
svc = EcomService()


@router.get("/cart", tags=["cart"])
def get_cart():
    log.info("GET /api/cart")
    return svc.get_cart()


@router.post("/cart/items", tags=["cart"])
def add_cart_item(item: CartItemIn):
    log.info("POST /api/cart/items")
    try:
        return svc.add_item(item)
    except ValueError as ex:
        log.exception("Validation error adding item.")
        raise HTTPException(status_code=400, detail=str(ex)) from ex


@router.delete("/cart", tags=["cart"])
def clear_cart():
    log.info("DELETE /api/cart")
    return svc.clear_cart()


@router.post("/cart/apply-coupon", tags=["cart"])
def apply_coupon(payload: CouponIn):
    log.info("POST /api/cart/apply-coupon")
    return svc.apply_coupon(payload.code)


@router.post("/checkout", response_model=CheckoutSummary, tags=["checkout"])
def checkout():
    log.info("POST /api/checkout")
    return svc.checkout_summary()


@router.post("/payment", tags=["payment"])
def payment(payload: PaymentIn):
    log.info("POST /api/payment")
    try:
        return svc.authorize_payment(payload)
    except ValueError as ex:
        log.exception("Payment error.")
        raise HTTPException(status_code=400, detail=str(ex)) from ex


@router.post("/order", response_model=OrderOut, tags=["order"])
def place_order():
    log.info("POST /api/order")
    try:
        return svc.place_order()
    except ValueError as ex:
        log.exception("Order error.")
        raise HTTPException(status_code=400, detail=str(ex)) from ex
