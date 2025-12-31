import csv
import sys
from urllib.parse import urlparse, unquote
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, JS_DIR, STORAGE_FILE

TIMEOUT = 60000


def js_filename_from_url(url: str) -> str:
    """
    STRICT rule:
    - filename comes ONLY from URL path
    - query string is ignored
    - do NOT add .js
    """
    parsed = urlparse(url)
    path = unquote(parsed.path)
    return Path(path).name or "index"


def save_js():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        js_urls = [row["Asset URL"] for row in reader if row["Asset Type"] == "js"]

    if not js_urls:
        print("ℹ️ No JS assets found")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(storage_state=STORAGE_FILE)

        for url in js_urls:
            parsed = urlparse(url)

            folder = Path(parsed.path.lstrip("/")).parent
            filename = js_filename_from_url(url)
            save_path = Path(JS_DIR) / folder / filename

            if save_path.exists():
                continue

            save_path.parent.mkdir(parents=True, exist_ok=True)

            print(f"\n📜 Fetching JS:\n{url}")
            page = context.new_page()

            try:
                response = page.goto(url, timeout=TIMEOUT)

                if not response or response.status != 200:
                    print("❌ JS failed")
                    page.close()
                    continue

                save_path.write_bytes(response.body())
                print(f"✅ JS saved: {save_path}")

            finally:
                page.close()

        browser.close()


if __name__ == "__main__":
    save_js()
