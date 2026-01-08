import os
import sys
import json
import hashlib
import time
import csv
from urllib.parse import urlparse
from collections import deque, defaultdict
from playwright.sync_api import sync_playwright
from pathlib import Path
from helpers.unique_urls import make_unique_urls

# ================= CONFIG =================

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from config import (
    BASE_SITE,
    HTML_DIR,
    STORAGE_FILE,
    COOKIE_FILE,
    SITE_ROOT,
    URL_CSV_PATH,
    UNIQUE_URLS_CSV,
    FAILED_CRAWL_CSV_PATH
)

MAX_DEPTH = 50
PAGE_TIMEOUT = 60000

graph_edges = defaultdict(set)
seen_url_rows = set()

# ================= ENSURE STRUCTURE =================

def ensure_structure():
    SITE_ROOT.mkdir(parents=True, exist_ok=True)
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    URL_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    FAILED_CRAWL_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

# ================= URL HELPERS =================

def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"

def hash_url(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode()).hexdigest()

def is_internal_link(base_url, link_url):
    return urlparse(base_url).netloc == urlparse(link_url).netloc

# ================= CSV =================

def write_url_row(writer, source, target):
    target_type = "internal" if is_internal_link(BASE_SITE, target) else "external"
    key = (source, target)

    if key not in seen_url_rows:
        writer.writerow([source, target, target_type])
        seen_url_rows.add(key)

# ================= CLOUDflare DETECTION (PASSIVE) =================

def is_cloudflare_html(html: str) -> bool:
    html = html.lower()
    return (
        "cf-browser-verification" in html
        or "checking your browser before accessing" in html
        or "<title>just a moment</title>" in html
        or "attention required" in html
    )

def log_failed_url(url: str):
    write_header = not FAILED_CRAWL_CSV_PATH.exists()

    with open(FAILED_CRAWL_CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["url"])
        writer.writerow([url])

# ================= HTML HELPERS =================

def extract_all_links(page):
    return page.eval_on_selector_all(
        "a[href]",
        "els => els.map(e => e.href)"
    )

def get_html_output_path(url):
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

def save_html(path: Path, html: str):
    path.write_text(html, encoding="utf-8")

# ================= SESSION =================

def inject_cookies_and_save_storage(playwright):
    with open(COOKIE_FILE, "r") as f:
        cookies = json.load(f)

    browser = playwright.chromium.launch(channel="chrome", headless=False)
    context = browser.new_context(accept_downloads=False)
    context.add_cookies(cookies)

    page = context.new_page()
    page.goto(BASE_SITE)

    input("✅ Solve Cloudflare / login, then press ENTER...")

    context.storage_state(path=STORAGE_FILE)
    browser.close()

# ================= CRAWLER =================

def crawl_site(playwright):
    ensure_structure()

    visited = set()
    queue = deque([(normalize_url(BASE_SITE), 0)])

    write_header = not URL_CSV_PATH.exists()

    with open(URL_CSV_PATH, "a", newline="", encoding="utf-8") as url_csv:
        writer = csv.writer(url_csv)

        if write_header:
            writer.writerow(["Source URL", "Target URL", "Target Type"])

        browser = playwright.chromium.launch(channel="chrome", headless=False)

        if STORAGE_FILE.exists():
            context = browser.new_context(
                storage_state=STORAGE_FILE,
                accept_downloads=False
            )
        else:
            inject_cookies_and_save_storage(playwright)
            context = browser.new_context(
                storage_state=STORAGE_FILE,
                accept_downloads=False
            )

        while queue:
            url, depth = queue.popleft()
            url_hash = hash_url(url)

            if url_hash in visited:
                continue

            print(f"[+] Visiting (depth={depth}): {url}")

            try:
                page = context.new_page()
                page.goto(url, timeout=PAGE_TIMEOUT, wait_until="domcontentloaded")

                html = page.content()
                save_html(get_html_output_path(url), html)

                # 🔍 PASSIVE detection — does NOT affect crawl
                if is_cloudflare_html(html):
                    log_failed_url(url)

                visited.add(url_hash)

                links = extract_all_links(page)

                for link in links:
                    if not link:
                        continue

                    write_url_row(writer, url, link)

                    if (
                        depth < MAX_DEPTH
                        and is_internal_link(BASE_SITE, link)
                        and not urlparse(link).fragment
                    ):
                        normalized = normalize_url(link)
                        link_hash = hash_url(normalized)

                        if link_hash not in visited:
                            queue.append((normalized, depth + 1))

                page.close()

            except Exception as e:
                print(f"[!] Error visiting {url}: {e}")

        context.storage_state(path=STORAGE_FILE)
        browser.close()

def run_crawler():
    start = time.time()

    with sync_playwright() as playwright:
        crawl_site(playwright)

    print("\n✅ Crawl complete")
    print(f"📂 HTML saved in: {HTML_DIR}")
    print(f"📄 URL CSV saved in: {URL_CSV_PATH}")

    make_unique_urls()
    print(f"📄 Unique URL CSV saved in: {UNIQUE_URLS_CSV}")
    print(f"⏱️ Total time: {time.time() - start:.2f}s")

# ================= ENTRY =================

# if __name__ == "__main__":
#     run_crawler()
