
"""
Home page POM for the frontend.
"""
from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class HomePage(BasePage):
    # Locators
    TITLE = (By.ID, "pageTitle")

    SKU = (By.ID, "sku")
    NAME = (By.ID, "name")
    PRICE = (By.ID, "price")
    QTY = (By.ID, "quantity")
    ADD_BTN = (By.ID, "addBtn")

    COUPON = (By.ID, "coupon")
    APPLY_COUPON_BTN = (By.ID, "applyCouponBtn")

    TOTAL = (By.ID, "totalAmount")
    FLASH_OK = (By.ID, "flashSuccess")
    FLASH_ERR = (By.ID, "flashError")
    BACKEND_ERR = (By.ID, "backendError")

    def open_home(self):
        self.open("/")
        self.wait_visible(self.TITLE)

    def add_item(self, sku: str, name: str, price: str, qty: str):
        self.type(self.SKU, sku)
        self.type(self.NAME, name)
        self.type(self.PRICE, price)
        self.type(self.QTY, qty)
        self.click(self.ADD_BTN)

    def apply_coupon(self, coupon: str):
        self.type(self.COUPON, coupon)
        self.click(self.APPLY_COUPON_BTN)

    def total_text(self) -> str:
        return self.text_of(self.TOTAL)
