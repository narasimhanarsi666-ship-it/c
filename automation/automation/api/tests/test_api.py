
"""
API tests validating backend endpoints.
"""
from __future__ import annotations

import urllib.parse


def test_health(api_base_url, http):
    r = http.get(urllib.parse.urljoin(api_base_url + "/", "health"), timeout=20)
    assert r.ok
    assert r.json().get("status") == "ok"


def test_cart_checkout_payment_order(api_base_url, http):
    # clear cart
    http.delete(urllib.parse.urljoin(api_base_url + "/", "api/cart"), timeout=20)

    # add item (25 x 2)
    payload = {"sku": "SKU-API", "name": "API Tee", "price": 25, "quantity": 2}
    r = http.post(urllib.parse.urljoin(api_base_url + "/", "api/cart/items"), json=payload, timeout=20)
    assert r.ok, r.text
    cart = r.json()
    assert cart["items"], "Expected items in cart"

    # apply coupon: SAVE10
    r = http.post(
        urllib.parse.urljoin(api_base_url + "/", "api/cart/apply-coupon"), json={"code": "SAVE10"}, timeout=20
    )
    assert r.ok

    # checkout
    r = http.post(urllib.parse.urljoin(api_base_url + "/", "api/checkout"), json={}, timeout=20)
    assert r.ok
    summary = r.json()
    assert summary["pricing"]["total"] == 49.5, f"Expected total 49.5, got {summary['pricing']['total']}"

    # payment
    pay = {"cardholder": "API User", "card_last4": "4242", "exp_month": 12, "exp_year": 2030, "cvv": "123"}
    r = http.post(urllib.parse.urljoin(api_base_url + "/", "api/payment"), json=pay, timeout=20)
    assert r.ok
    data = r.json()
    assert data["status"] == "authorized"
    assert data["amount"] == 49.5

    # order
    r = http.post(urllib.parse.urljoin(api_base_url + "/", "api/order"), json={}, timeout=20)
    assert r.ok
    order = r.json()
    assert order["status"] == "placed"
    assert order["amount"] == 49.5


import pytest

@pytest.mark.parametrize(
    "bad_last4, expected_status",
    [
        ("0000", 400),  # declined by mock rule
        ("12", 400),    # schema validation fails at API layer (4 digits required)
    ],
)
def test_payment_validation_and_decline(api_base_url, http, bad_last4, expected_status):
    # ensure something in cart
    http.delete(urllib.parse.urljoin(api_base_url + "/", "api/cart"), timeout=20)
    http.post(
        urllib.parse.urljoin(api_base_url + "/", "api/cart/items"),
        json={"sku": "X", "name": "Y", "price": 10, "quantity": 1},
        timeout=20,
    )
    pay = {"cardholder": "User", "card_last4": bad_last4, "exp_month": 12, "exp_year": 2030, "cvv": "111"}
    r = http.post(urllib.parse.urljoin(api_base_url + "/", "api/payment"), json=pay, timeout=20)
    assert r.status_code == expected_status
