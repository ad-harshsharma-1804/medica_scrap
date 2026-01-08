import csv
import sys
from urllib.parse import urlparse, unquote
from pathlib import Path
from playwright.sync_api import sync_playwright

from store_assets_scripts.failure_logger import log_failed_asset

# ================= PATH SETUP =================

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, VIDEO_DIR, STORAGE_FILE, FAILED_ASSETS_CSV, BASE_SITE

# ================= CONFIG =================

TIMEOUT = 300_000
ASSET_TYPE = "video"
SCRIPT_NAME = "store_videos"

# ================= HELPERS =================

def video_filename_from_url(url: str) -> str:
    parsed = urlparse(url)
    return Path(unquote(parsed.path)).name or "video.mp4"

# ================= MAIN =================

def save_videos():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        urls = [
            row["Asset URL"]
            for row in reader
            if row.get("Asset Type") == ASSET_TYPE
        ]

    if not urls:
        print("ℹ️ No video assets found")
        return

    VIDEO_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(
            storage_state=STORAGE_FILE,
            extra_http_headers={
                "Referer": BASE_SITE,
                "Accept": "*/*"
            }
        )

        for url in urls:
            parsed = urlparse(url)
            folder = Path(parsed.path.lstrip("/")).parent
            filename = video_filename_from_url(url)
            save_path = VIDEO_DIR / folder / filename

            if save_path.exists():
                continue

            save_path.parent.mkdir(parents=True, exist_ok=True)

            print(f"\n🎬 Downloading video:\n{url}")

            try:
                response = context.request.get(
                    url,
                    timeout=TIMEOUT
                )

                if not response:
                    raise RuntimeError("no response")

                if response.status not in (200, 206):
                    raise RuntimeError(f"http_{response.status}")

                # 🔑 THIS IS THE FIX
                response.save_as(save_path)

                if not save_path.exists() or save_path.stat().st_size == 0:
                    raise RuntimeError("video saved but file is empty")

                print(f"✅ Video saved: {save_path}")

            except Exception as e:
                print(f"❌ Video failed: {url} → {e}")
                log_failed_asset(
                    csv_path=FAILED_ASSETS_CSV,
                    asset_url=url,
                    asset_type=ASSET_TYPE,
                    reason=str(e),
                    script_name=SCRIPT_NAME
                )

        browser.close()

# ================= ENTRY =================

if __name__ == "__main__":
    save_videos()
