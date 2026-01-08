import csv
import sys
import time
import json
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

# ================= PATH SETUP =================

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import (
    BASE_SITE,
    SITE_ROOT,
    HTML_DIR,
    STORAGE_FILE,
    COOKIE_FILE,
    FAILED_CRAWL_DIR,
    FAILED_CRAWL_CSV_PATH
)

# ================= CONFIG =================

PAGE_TIMEOUT = 60000

# FAILED_CRAWL_BASE = FAILED_CRAWL_DIR / "failed_crawl_retry.csv"

INPUT_FAILED_CSV = FAILED_CRAWL_CSV_PATH  # first retry source

# ================= HELPERS =================

def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"

def get_html_output_path(url: str) -> Path:
    parsed = urlparse(url)
    path = parsed.path.strip("/")

    if not path:
        folder = HTML_DIR
        filename = "index.html"
    else:
        parts = path.split("/")
        *folders, last = parts
        folder = HTML_DIR.joinpath(*folders)
        filename = f"{last}.html"

    folder.mkdir(parents=True, exist_ok=True)
    return folder / filename

def get_next_retry_csv(base_path: Path) -> Path:
    if not base_path.exists():
        return base_path

    counter = 1
    while True:
        candidate = base_path.with_name(
            f"{base_path.stem}_{counter}{base_path.suffix}"
        )
        if not candidate.exists():
            return candidate
        counter += 1

def inject_cookies_and_save_storage(playwright):
    with open(COOKIE_FILE, "r") as f:
        cookies = json.load(f)

    browser = playwright.chromium.launch(channel="chrome", headless=False)
    context = browser.new_context()
    context.add_cookies(cookies)

    page = context.new_page()
    page.goto(BASE_SITE)

    input("✅ Solve Cloudflare / login, then press ENTER...")

    context.storage_state(path=STORAGE_FILE)
    print(f"💾 Session refreshed → {STORAGE_FILE}")
    browser.close()

# ================= MAIN =================

def retry_failed_crawl():
    FAILED_CRAWL_DIR.mkdir(parents=True, exist_ok=True)
    HTML_DIR.mkdir(parents=True, exist_ok=True)

    if not INPUT_FAILED_CSV.exists():
        print("❌ No failed crawl CSV found to retry.")
        return

    RETRY_OUTPUT_CSV = get_next_retry_csv(FAILED_CRAWL_BASE)

    failed_urls = []

    with open(INPUT_FAILED_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            failed_urls.append(row["URL"])

    print(f"🔁 Retrying {len(failed_urls)} URLs")
    print(f"📄 New failures will be saved to: {RETRY_OUTPUT_CSV}")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=False)

        if STORAGE_FILE.exists():
            context = browser.new_context(storage_state=STORAGE_FILE)
        else:
            inject_cookies_and_save_storage(playwright)
            context = browser.new_context(storage_state=STORAGE_FILE)

        with open(RETRY_OUTPUT_CSV, "w", newline="", encoding="utf-8") as out_csv:
            writer = csv.writer(out_csv)
            writer.writerow(["URL", "Failure Reason"])

            for url in failed_urls:
                print(f"🔄 Retrying: {url}")

                try:
                    page = context.new_page()
                    page.goto(url, timeout=PAGE_TIMEOUT, wait_until="domcontentloaded")

                    html = page.content()
                    save_path = get_html_output_path(url)
                    save_path.write_text(html, encoding="utf-8")

                    print(f"✅ Success: {url}")
                    page.close()

                except Exception as e:
                    reason = str(e).split("\n")[0]
                    writer.writerow([url, reason])
                    print(f"❌ Still blocked: {url}")

        context.storage_state(path=STORAGE_FILE)
        browser.close()

    print("\n✅ Retry crawl complete")

# ================= ENTRY =================

if __name__ == "__main__":
    start = time.time()
    retry_failed_crawl()
    print(f"⏱️ Total time: {time.time() - start:.2f}s")
