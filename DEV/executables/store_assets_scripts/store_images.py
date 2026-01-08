import csv
import sys
from urllib.parse import urlparse, unquote
from pathlib import Path
from playwright.sync_api import sync_playwright

from store_assets_scripts.failure_logger import log_failed_asset

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, IMAGES_DIR, STORAGE_FILE, FAILED_ASSETS_CSV

TIMEOUT = 60_000
ASSET_TYPE = "image"
SCRIPT_NAME = "store_images"


def image_filename_from_url(url: str) -> str:
    parsed = urlparse(url)
    return Path(unquote(parsed.path)).name or "image"


def save_images():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        urls = [
            row["Asset URL"]
            for row in reader
            if row.get("Asset Type") == ASSET_TYPE
        ]

    if not urls:
        print("ℹ️ No image assets found")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(storage_state=STORAGE_FILE)
        page = context.new_page()

        for url in urls:
            parsed = urlparse(url)
            folder = Path(parsed.path.lstrip("/")).parent
            filename = image_filename_from_url(url)
            save_path = Path(IMAGES_DIR) / folder / filename

            if save_path.exists():
                continue

            save_path.parent.mkdir(parents=True, exist_ok=True)

            print(f"\n🖼️ Fetching image:\n{url}")

            try:
                response = page.goto(
                    url,
                    timeout=TIMEOUT,
                    wait_until="domcontentloaded"
                )

                if not response or response.status != 200:
                    raise RuntimeError(
                        f"http_{response.status if response else 'no response'}"
                    )

                body = response.body()
                if not body:
                    raise RuntimeError("empty body")

                save_path.write_bytes(body)
                print(f"✅ Image saved: {save_path}")

            except Exception as e:
                print(f"❌ Image failed: {url} → {e}")
                log_failed_asset(
                    csv_path=FAILED_ASSETS_CSV,
                    asset_url=url,
                    asset_type=ASSET_TYPE,
                    reason=str(e),
                    script_name=SCRIPT_NAME
                )

        browser.close()


if __name__ == "__main__":
    save_images()
