import os
import sys
import json
import hashlib
import time
from urllib.parse import urlparse
from collections import deque, defaultdict
from playwright.sync_api import sync_playwright
from pathlib import Path

# ================= CONFIG =================

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from config import BASE_SITE, HTML_DIR, STORAGE_FILE, COOKIE_FILE

MAX_DEPTH = 50
PAGE_TIMEOUT = 60000

graph_edges = defaultdict(set)

# ================= URL HELPERS =================

def normalize_url(url: str) -> str:
    """
    Remove fragments, queries, and trailing slashes.
    """
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"

def hash_url(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode()).hexdigest()

def is_internal_link(base_url, link_url):
    return urlparse(base_url).netloc == urlparse(link_url).netloc

# ================= HTML HELPERS =================

def extract_internal_links(base_url, page):
    links = page.eval_on_selector_all(
        "a[href]",
        "els => els.map(e => e.href)"
    )

    results = set()

    for link in links:
        if not link:
            continue

        if not is_internal_link(base_url, link):
            continue

        parsed = urlparse(link)

        # ❌ Ignore fragment-only URLs
        if parsed.fragment:
            continue

        # ❌ Ignore media/static
        if parsed.path.startswith("/-/"):
            continue

        results.add(normalize_url(link))

    return list(results)

def get_html_output_path(url, html_dir):
    parsed = urlparse(url)
    path = parsed.path.strip("/")

    if not path:
        folder = html_dir
        filename = "index.html"
    else:
        parts = path.split("/")
        *folders, last = parts
        folder = os.path.join(html_dir, *folders)
        filename = f"{last}.html"

    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, filename)

def save_html(path, html):
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

# ================= SESSION =================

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
    print(f"💾 Session saved → {STORAGE_FILE}")
    browser.close()

# ================= CRAWLER =================

def crawl_site(playwright):
    visited = set()
    queue = deque([(normalize_url(BASE_SITE), 0)])

    browser = playwright.chromium.launch(channel="chrome", headless=False)

    if os.path.exists(STORAGE_FILE):
        print("🔄 Using existing session")
        context = browser.new_context(storage_state=STORAGE_FILE)
    else:
        print("🧪 No session found — injecting cookies")
        inject_cookies_and_save_storage(playwright)
        context = browser.new_context(storage_state=STORAGE_FILE)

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
            save_html(get_html_output_path(url, HTML_DIR), html)

            visited.add(url_hash)

            if depth < MAX_DEPTH:
                links = extract_internal_links(BASE_SITE, page)
                for link in links:
                    link_hash = hash_url(link)
                    graph_edges[url].add(link)
                    if link_hash not in visited:
                        queue.append((link, depth + 1))

            page.close()

        except Exception as e:
            print(f"[!] Error visiting {url}: {e}")

    context.storage_state(path=STORAGE_FILE)
    browser.close()

# ================= ENTRY =================

if __name__ == "__main__":
    start = time.time()

    with sync_playwright() as playwright:
        crawl_site(playwright)

    print("\n✅ Crawl complete")
    print(f"📂 HTML saved in: {HTML_DIR}")
    print(f"⏱️ Total time: {time.time() - start:.2f}s")
