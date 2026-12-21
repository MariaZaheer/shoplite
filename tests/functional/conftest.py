import os
import pathlib
import time

import pytest
import requests
from selenium import webdriver

BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")
SELENIUM_URL = os.getenv("SELENIUM_URL")  # khali ho to apna local Chrome use hota hai
REPORT_DIR = pathlib.Path(os.getenv("REPORT_DIR", "reports/functional"))


def wait_until_ok(url, seconds=120):
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            if requests.get(url, timeout=5).status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(2)
    pytest.exit(f"{url} did not become ready in {seconds}s", returncode=1)


@pytest.fixture(scope="session")
def base_url():
    wait_until_ok(BASE_URL + "/")
    wait_until_ok(BASE_URL + "/orders")
    return BASE_URL


@pytest.fixture(scope="session")
def driver(base_url):
    options = webdriver.ChromeOptions()
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--window-size=1280,900"):
        options.add_argument(arg)
    if SELENIUM_URL:
        wait_until_ok(SELENIUM_URL + "/status")
        browser = webdriver.Remote(command_executor=SELENIUM_URL, options=options)
    else:
        browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Test fail ho to screenshot save karo aur HTML report mein bhi lagao."""
    outcome = yield
    report = outcome.get_result()
    browser = item.funcargs.get("driver")
    if report.when == "call" and report.failed and browser:
        folder = REPORT_DIR / "screenshots"
        folder.mkdir(parents=True, exist_ok=True)
        browser.save_screenshot(str(folder / f"{item.name}.png"))
        from pytest_html import extras
        report.extras = getattr(report, "extras", []) + [
            extras.png(browser.get_screenshot_as_base64())
        ]
