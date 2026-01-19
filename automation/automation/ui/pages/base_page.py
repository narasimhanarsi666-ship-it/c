
"""
Base Page Object with explicit waits only (no sleep).
"""
from __future__ import annotations

from typing import Tuple
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


DEFAULT_TIMEOUT = 15


class BasePage:
    def __init__(self, driver: WebDriver, base_url: str):
        self.driver = driver
        self.base_url = base_url.rstrip("/")

    def open(self, path: str = "/"):
        self.driver.get(self.base_url + path)

    def wait_visible(self, locator: Tuple[str, str], timeout: int = DEFAULT_TIMEOUT):
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_clickable(self, locator: Tuple[str, str], timeout: int = DEFAULT_TIMEOUT):
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(locator)
        )

    def find(self, locator: Tuple[str, str]):
        return self.driver.find_element(*locator)

    def type(self, locator: Tuple[str, str], text: str):
        el = self.wait_visible(locator)
        el.clear()
        el.send_keys(text)

    def click(self, locator: Tuple[str, str]):
        el = self.wait_clickable(locator)
        el.click()

    def text_of(self, locator: Tuple[str, str], timeout: int = DEFAULT_TIMEOUT) -> str:
        el = self.wait_visible(locator, timeout=timeout)
        return el.text.strip()
