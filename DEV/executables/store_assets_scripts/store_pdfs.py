# import csv
# import sys
# from urllib.parse import urlparse, unquote
# from pathlib import Path
# from playwright.sync_api import sync_playwright

# from store_assets_scripts.failure_logger import log_failed_asset

# ROOT_DIR = Path(__file__).resolve().parents[2]
# sys.path.insert(0, str(ROOT_DIR))

# from config import CSV_PATH, PDF_DIR, STORAGE_FILE, FAILED_ASSETS_CSV

# TIMEOUT = 120_000
# ASSET_TYPE = "pdf"
# SCRIPT_NAME = "store_pdfs"


# def pdf_filename_from_url(url: str) -> str:
#     parsed = urlparse(url)
#     return Path(unquote(parsed.path)).name or "document.pdf"


# def save_pdfs():
#     with open(CSV_PATH, newline="", encoding="utf-8") as f:
#         reader = csv.DictReader(f)
#         urls = [row["Asset URL"] for row in reader if row.get("Asset Type") == ASSET_TYPE]

#     if not urls:
#         print("ℹ️ No PDF assets found")
#         return

#     with sync_playwright() as p:
#         browser = p.chromium.launch(channel="chrome", headless=False)
#         context = browser.new_context(storage_state=STORAGE_FILE)
#         page = context.new_page()

#         for url in urls:
#             parsed = urlparse(url)
#             folder = Path(parsed.path.lstrip("/")).parent
#             filename = pdf_filename_from_url(url)
#             save_path = Path(PDF_DIR) / folder / filename

#             if save_path.exists():
#                 continue

#             save_path.parent.mkdir(parents=True, exist_ok=True)

#             print(f"\n📄 Fetching PDF:\n{url}")

#             try:
#                 response = page.goto(url, timeout=TIMEOUT, wait_until="domcontentloaded")

#                 if not response or response.status != 200:
#                     raise RuntimeError(f"http_{response.status if response else 'no response'}")

#                 body = response.body()
#                 if not body:
#                     raise RuntimeError("empty body")

#                 save_path.write_bytes(body)
#                 print(f"✅ PDF saved: {save_path}")

#             except Exception as e:
#                 log_failed_asset(
#                     FAILED_ASSETS_CSV, url, ASSET_TYPE, str(e), SCRIPT_NAME
#                 )

#         browser.close()


# if __name__ == "__main__":
#     save_pdfs()

import csv
import sys
from urllib.parse import urlparse, unquote
from pathlib import Path
import requests
from store_assets_scripts.failure_logger import log_failed_asset

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, PDF_DIR, FAILED_ASSETS_CSV

TIMEOUT = 60

ASSET_TYPE = "pdf"
SCRIPT_NAME = "store_pdfs"

def pdf_filename_from_url(url: str) -> str:
    parsed = urlparse(url)
    path = unquote(parsed.path)
    return Path(path).name or "document.pdf"


def save_pdfs():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            if row["Asset Type"] != "pdf":
                continue

            url = row["Asset URL"]
            parsed = urlparse(url)

            folder = Path(parsed.path.lstrip("/")).parent
            filename = pdf_filename_from_url(url)

            final_path = Path(PDF_DIR) / folder / filename

            if final_path.exists():
                continue

            final_path.parent.mkdir(parents=True, exist_ok=True)

            try:
                r = requests.get(url, timeout=TIMEOUT)
                r.raise_for_status()
                final_path.write_bytes(r.content)
                print(f"✅ PDF: {final_path}")
            except Exception as e:
                print(f"❌ PDF failed: {url} → {e}")
                log_failed_asset(
                    csv_path=FAILED_ASSETS_CSV,
                    asset_url=url,
                    asset_type=ASSET_TYPE,
                    reason=str(e),
                    script_name=SCRIPT_NAME
                )


if __name__ == "__main__":
    save_pdfs()
