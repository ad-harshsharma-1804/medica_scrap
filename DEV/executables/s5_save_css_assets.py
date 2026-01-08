import csv
import sys
from urllib.parse import urlparse, unquote
from pathlib import Path
from playwright.sync_api import sync_playwright

from store_assets_scripts.failure_logger import log_failed_asset

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from config import (
    CSS_ASSET_CSV_PATH,
    STORAGE_FILE,
    ASSETS_DIR,          # base dir for all assets
    FAILED_ASSETS_CSV
)

TIMEOUT = 120000

ASSET_DIR_MAP = {
    "image": "images",
    "icon": "icons",
    "css": "css",
    "js": "js",
    "pdf": "pdfs",
    "video": "videos",
}

SCRIPT_NAME = "store_assets_playwright"


def filename_from_url(url: str, default: str) -> str:
    parsed = urlparse(url)
    name = Path(unquote(parsed.path)).name
    return name or default


def save_assets():
    with open(CSS_ASSET_CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assets = [
            (row["Asset Type"], row["Asset URL"])
            for row in reader
            if row.get("Asset Type") and row.get("Asset URL")
        ]

    if not assets:
        print("ℹ️ No assets found")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(storage_state=STORAGE_FILE)
        page = context.new_page()

        for asset_type, url in assets:
            asset_type = asset_type.lower()

            if asset_type not in ASSET_DIR_MAP:
                continue

            parsed = urlparse(url)
            folder = Path(parsed.path.lstrip("/")).parent
            filename = filename_from_url(url, f"index.{asset_type}")

            save_path = (
                Path(ASSETS_DIR)
                / ASSET_DIR_MAP[asset_type]
                / folder
                / filename
            )

            if save_path.exists():
                continue

            save_path.parent.mkdir(parents=True, exist_ok=True)

            print(f"\n📦 Fetching {asset_type}:\n{url}")

            try:
                response = page.goto(
                    url,
                    timeout=TIMEOUT,
                    wait_until="domcontentloaded"
                )

                if not response or response.status != 200:
                    raise RuntimeError(
                        f"HTTP {response.status if response else 'no response'}"
                    )

                body = response.body()
                if not body:
                    raise RuntimeError("empty body")

                save_path.write_bytes(body)
                print(f"✅ Saved: {save_path}")

            except Exception as e:
                print(f"❌ Failed {asset_type}: {url} → {e}")
                log_failed_asset(
                    csv_path=FAILED_ASSETS_CSV,
                    asset_url=url,
                    asset_type=asset_type,
                    reason=str(e),
                    script_name=SCRIPT_NAME
                )

        browser.close()


if __name__ == "__main__":
    save_assets()
