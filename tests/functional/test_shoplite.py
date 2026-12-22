"""Browser se user ka poora workflow test hota hai."""
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def text(driver, selector):
    return WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, selector))
    ).text


def stock(driver, product_id):
    return int(text(driver, f"#product-{product_id} .stock"))


def order(driver, product_id, quantity):
    row = driver.find_element(By.ID, f"product-{product_id}")
    box = row.find_element(By.NAME, "quantity")
    box.clear()
    box.send_keys(str(quantity))
    row.find_element(By.TAG_NAME, "button").click()
    return text(driver, "#message")


def test_home_page_lists_products(driver, base_url):
    driver.get(base_url)
    assert "ShopLite" in driver.title
    assert "NoteThere" in text(driver, "#products")


def test_order_reduces_stock_and_appears_in_orders(driver, base_url):
    driver.get(base_url)
    before = stock(driver, 1)
    assert "placed successfully" in order(driver, 1, 3)
    assert stock(driver, 1) == before - 3
    driver.find_element(By.ID, "nav-orders").click()
    assert "Notebook 3 750" in text(driver, "#orders tbody tr:first-child")


def test_order_above_stock_is_rejected(driver, base_url):
    driver.get(base_url)
    before = stock(driver, 4)
    assert "Not enough stock" in order(driver, 4, before + 1)
    assert stock(driver, 4) == before


def test_add_new_product(driver, base_url):
    driver.get(base_url)
    name = f"Test Pen {int(time.time())}"
    form = driver.find_element(By.ID, "add-product")
    for field, value in (("name", name), ("price", "50"), ("stock", "10")):
        form.find_element(By.NAME, field).send_keys(value)
    form.find_element(By.TAG_NAME, "button").click()
    assert "added" in text(driver, "#message")
    assert name in text(driver, "#products")
