import csv
import sys
from urllib.parse import urlparse, unquote
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, CSS_DIR, STORAGE_FILE

TIMEOUT = 60000


def css_filename_from_url(url: str) -> str:
    """
    FINAL RULE:
    - filename is EXACTLY what the URL path ends with
    - query string is ignored
    - NO extension guessing
    """
    parsed = urlparse(url)
    path = unquote(parsed.path)
    return Path(path).name


def save_css():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        css_urls = [row["Asset URL"] for row in reader if row["Asset Type"] == "css"]

    if not css_urls:
        print("ℹ️ No CSS assets found")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(storage_state=STORAGE_FILE)

        for url in css_urls:
            parsed = urlparse(url)

            folder = Path(parsed.path.lstrip("/")).parent
            filename = css_filename_from_url(url)

            save_path = Path(CSS_DIR) / folder / filename

            if save_path.exists():
                continue

            save_path.parent.mkdir(parents=True, exist_ok=True)

            page = context.new_page()
            print(f"\n🎨 Fetching CSS:\n{url}")

            try:
                response = page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=TIMEOUT
                )

                if not response or response.status != 200:
                    print(f"❌ CSS failed ({response.status if response else 'no response'})")
                    page.close()
                    continue

                save_path.write_bytes(response.body())
                print(f"✅ CSS saved: {save_path}")

            except Exception as e:
                print(f"❌ CSS error: {url} → {e}")

            finally:
                page.close()

        browser.close()


if __name__ == "__main__":
    save_css()
