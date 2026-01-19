
"""
Pydantic schemas for request/response models.
"""
from __future__ import annotations

from typing import Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class CartItemIn(BaseModel):
    sku: str
    name: str
    price: float
    quantity: int

    @field_validator("price")
    @classmethod
    def positive_price(cls, v: float):
        if v <= 0:
            raise ValueError("Price must be > 0")
        return round(v, 2)

    @field_validator("quantity")
    @classmethod
    def positive_qty(cls, v: int):
        if v <= 0:
            raise ValueError("Quantity must be > 0")
        return v


class CartItem(BaseModel):
    id: str
    sku: str
    name: str
    price: float
    quantity: int


class Cart(BaseModel):
    items: Dict[str, CartItem] = Field(default_factory=dict)
    coupon: Optional[str] = None


class CouponIn(BaseModel):
    code: str


class Pricing(BaseModel):
    subtotal: float
    discount: float
    tax: float
    shipping: float
    total: float


class CheckoutSummary(BaseModel):
    cart: Cart
    pricing: Pricing


class PaymentIn(BaseModel):
    card_last4: str
    cardholder: str
    exp_month: int
    exp_year: int
    cvv: str

    @field_validator("card_last4")
    @classmethod
    def last4_is_digits(cls, v: str):
        if len(v) != 4 or not v.isdigit():
            raise ValueError("card_last4 must be 4 digits")
        return v


class OrderOut(BaseModel):
    order_id: str
    status: str
    amount: float
