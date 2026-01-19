
"""
Service layer implementing in-memory cart, checkout pricing, payment (mock), and order placement.

This module contains all business logic used by the API routes.
"""
from __future__ import annotations

import logging
import uuid
from typing import Dict

from ..models.schemas import (
    Cart,
    CartItem,
    CartItemIn,
    CheckoutSummary,
    PaymentIn,
    Pricing,
)

log = logging.getLogger("backend.service")


class EcomService:
    """
    A simple in-memory service suitable for demo/testing purposes.
    """

    def __init__(self):
        self._cart: Cart = Cart(items={}, coupon=None)
        self._tax_rate: float = 0.10
        self._free_ship_threshold: float = 50.0
        self._ship_fee: float = 5.0
        self._coupons: Dict[str, float] = {
            "SAVE10": 0.10,
            "SAVE20": 0.20,
            "FREESHIP": -1.0,  # sentinel meaning "waive shipping" only
        }
        log.debug("EcomService initialized with empty cart.")

    # ---- Cart ----
    def get_cart(self) -> Dict:
        log.debug("Returning current cart state.")
        return self._cart.model_dump()

    def add_item(self, item: CartItemIn) -> Dict:
        log.debug("Adding item to cart: %s", item.model_dump())
        item_id = str(uuid.uuid4())
        self._cart.items[item_id] = CartItem(
            id=item_id,
            sku=item.sku,
            name=item.name,
            price=round(item.price, 2),
            quantity=item.quantity,
        )
        return self._cart.model_dump()

    def clear_cart(self) -> Dict:
        log.debug("Clearing cart.")
        self._cart = Cart(items={}, coupon=None)
        return self._cart.model_dump()

    def apply_coupon(self, code: str) -> Dict:
        normalized = (code or "").strip().upper()
        log.debug("Applying coupon: '%s'", normalized)
        self._cart.coupon = normalized if normalized else None
        return self._cart.model_dump()

    # ---- Pricing / Checkout ----
    def _calculate_pricing(self) -> Pricing:
        items = self._cart.items.values()
        subtotal = round(sum(i.price * i.quantity for i in items), 2)

        discount = 0.0
        shipping = self._ship_fee
        if self._cart.coupon:
            if self._cart.coupon == "FREESHIP":
                discount = 0.0
                # shipping handled below
            else:
                rate = self._coupons.get(self._cart.coupon, 0.0)
                if rate > 0:
                    discount = round(subtotal * rate, 2)

        taxable = max(0.0, subtotal - discount)
        # Free shipping rule
        if self._cart.coupon == "FREESHIP" or taxable >= self._free_ship_threshold:
            shipping = 0.0

        tax = round(taxable * self._tax_rate, 2)
        total = round(taxable + tax + shipping, 2)

        pricing = Pricing(
            subtotal=subtotal,
            discount=discount,
            tax=tax,
            shipping=shipping,
            total=total,
        )
        log.debug("Calculated pricing: %s", pricing.model_dump())
        return pricing

    def checkout_summary(self) -> CheckoutSummary:
        log.debug("Building checkout summary.")
        pricing = self._calculate_pricing()
        return CheckoutSummary(cart=self._cart, pricing=pricing)

    # ---- Payment (mock) ----
    def authorize_payment(self, payload: PaymentIn) -> Dict:
        summary = self.checkout_summary()
        amount = summary.pricing.total
        if amount <= 0:
            log.warning("Attempt to charge zero or negative amount.")
            raise ValueError("Nothing to charge")

        # Simple mock rule: decline if last4 == "0000"
        if payload.card_last4 == "0000":
            log.warning("Card declined due to mock rule.")
            raise ValueError("Card declined")

        payment_id = str(uuid.uuid4())
        log.info("Payment authorized: %s for amount %.2f", payment_id, amount)
        return {"payment_id": payment_id, "status": "authorized", "amount": amount}

    # ---- Order ----
    def place_order(self) -> Dict:
        summary = self.checkout_summary()
        if not self._cart.items:
            raise ValueError("Cannot place order with empty cart")
        if summary.pricing.total <= 0:
            raise ValueError("Invalid order total")

        order_id = str(uuid.uuid4())
        amount = summary.pricing.total
        # Clear cart after order
        self.clear_cart()
        log.info("Order placed: %s amount=%.2f", order_id, amount)
        return {"order_id": order_id, "status": "placed", "amount": amount}
