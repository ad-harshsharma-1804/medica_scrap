import csv
import sys
from urllib.parse import urlparse, unquote
from pathlib import Path
from playwright.sync_api import sync_playwright

from store_assets_scripts.failure_logger import log_failed_asset

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, ICON_DIR, STORAGE_FILE, FAILED_ASSETS_CSV

TIMEOUT = 60_000
ASSET_TYPE = "icon"
SCRIPT_NAME = "store_icons"


def icon_filename_from_url(url: str) -> str:
    parsed = urlparse(url)
    return Path(unquote(parsed.path)).name or "icon"


def save_icons():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        urls = [row["Asset URL"] for row in reader if row.get("Asset Type") == ASSET_TYPE]

    if not urls:
        print("ℹ️ No icon assets found")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(storage_state=STORAGE_FILE)
        page = context.new_page()

        for url in urls:
            parsed = urlparse(url)
            folder = Path(parsed.path.lstrip("/")).parent
            filename = icon_filename_from_url(url)
            save_path = Path(ICON_DIR) / folder / filename

            if save_path.exists():
                continue

            save_path.parent.mkdir(parents=True, exist_ok=True)

            print(f"\n🧩 Fetching icon:\n{url}")

            try:
                response = page.goto(url, timeout=TIMEOUT, wait_until="domcontentloaded")

                if not response or response.status != 200:
                    raise RuntimeError(f"http_{response.status if response else 'no response'}")

                save_path.write_bytes(response.body())
                print(f"✅ Icon saved: {save_path}")

            except Exception as e:
                log_failed_asset(
                    FAILED_ASSETS_CSV, url, ASSET_TYPE, str(e), SCRIPT_NAME
                )

        browser.close()


if __name__ == "__main__":
    save_icons()
