
"""
UI E2E test:
- Open home
- Add item 25 x 2 = 50
- Apply SAVE10 => subtotal 50, discount 5, tax 4.5, shipping 0 => total 49.5
- Validate total displays as $49.50
"""
from __future__ import annotations

import logging
import os
import urllib.parse
import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from ..pages.home_page import HomePage

log = logging.getLogger("ui.test")


@pytest.mark.e2e
def test_home_add_and_coupon(browser, ui_base_url, backend_base_url):
    # Ensure backend is ready and cart is clean
    r = requests.get(urllib.parse.urljoin(backend_base_url + "/", "health"), timeout=20)
    assert r.ok, "Backend health failed"
    requests.delete(urllib.parse.urljoin(backend_base_url + "/", "api/cart"), timeout=20)

    page = HomePage(browser, ui_base_url)
    page.open_home()

    # Add item 25 x 2
    page.add_item("SKU-TEST", "Test Tee", "25", "2")

    # Wait for redirect and success flash or updated total to appear
    WebDriverWait(browser, 15).until(EC.presence_of_element_located((By.ID, "pageTitle")))

    # Apply coupon
    page.apply_coupon("SAVE10")

    # Wait for page to reload and total update
    total = page.total_text()
    log.info("Observed total: %s", total)
    assert total.startswith("$"), "Total should be currency"
    assert total == "$49.50", f"Expected $49.50, got {total}"
