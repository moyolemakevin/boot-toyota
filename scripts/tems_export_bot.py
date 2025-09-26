"""Automation script to export inventory data from TEMS."""
from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

DEFAULT_USER = "JHOLGUIN"
DEFAULT_PASSWORD = "Clave123"
LOGIN_URL = "https://tems.tde.com.ec/"
DEALER_NAME = "Automotores Carlos Larrea T. Cia. Ltda."

# Inspect the TEMS UI and adjust these selectors if the layout changes.
TRANSITO_HEADER_XPATH = "//th[contains(normalize-space(.), 'Tr') and contains(normalize-space(.), 'nsito')]"
TRANSITO_TOTAL_XPATH = "//span[contains(normalize-space(.), 'Total')]"
EXPORT_BUTTON_XPATH = "//button[contains(., 'Exportar')]"


def build_driver(download_dir: Path, headless: bool) -> webdriver.Chrome:
    """Create a Chrome WebDriver instance configured for automated downloads."""
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1440,900")
    chrome_options.add_experimental_option(
        "prefs",
        {
            "download.default_directory": str(download_dir.resolve()),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
        },
    )

    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=chrome_options)


def wait_for_download(download_dir: Path, timeout: int = 120) -> Path:
    """Poll the download directory until a non-temporary file appears."""
    end_time = time.time() + timeout
    while time.time() < end_time:
        for file_path in download_dir.iterdir():
            if file_path.suffix.lower() not in {".crdownload", ".tmp"}:
                return file_path
        time.sleep(1)
    raise TimeoutError("Download did not complete within the expected time window")


def perform_export(driver: webdriver.Chrome, wait: WebDriverWait, download_dir: Path) -> Path:
    """Navigate through the TEMS UI to trigger the export and wait for the file."""
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Inventario"))).click()

    dealer_select_element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "select#dealer")))
    Select(dealer_select_element).select_by_visible_text(DEALER_NAME)

    wait.until(EC.element_to_be_clickable((By.XPATH, TRANSITO_HEADER_XPATH))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, TRANSITO_TOTAL_XPATH))).click()

    wait.until(EC.element_to_be_clickable((By.XPATH, EXPORT_BUTTON_XPATH))).click()
    return wait_for_download(download_dir)


def run_bot(username: str, password: str, headless: bool) -> Path:
    base_dir = Path(__file__).resolve().parent.parent
    download_dir = base_dir / "data" / "exports"
    download_dir.mkdir(parents=True, exist_ok=True)

    driver = build_driver(download_dir, headless=headless)
    wait = WebDriverWait(driver, 30)

    try:
        driver.get(LOGIN_URL)

        wait.until(EC.visibility_of_element_located((By.ID, "username"))).send_keys(username)
        wait.until(EC.visibility_of_element_located((By.ID, "password"))).send_keys(password)
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))).click()

        exported_file = perform_export(driver, wait, download_dir)
        return exported_file
    finally:
        driver.quit()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export inventory data from TEMS")
    parser.add_argument("--username", default=os.getenv("TEMS_USER", DEFAULT_USER), help="TEMS username")
    parser.add_argument("--password", default=os.getenv("TEMS_PASS", DEFAULT_PASSWORD), help="TEMS password")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    exported_file = run_bot(args.username, args.password, args.headless)
    print(f"Export completed: {exported_file}")


if __name__ == "__main__":
    main()
