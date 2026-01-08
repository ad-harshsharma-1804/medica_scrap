import os
import csv
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from config import HTML_DIR, BASE_SITE, CSV_PATH

# === VIDEO EXTENSIONS ===
VIDEO_EXTENSIONS = {".mp4", ".webm", ".ogg", ".mov", ".m3u8"}

# === LINK REL MAPPING ===
REL_TYPE_MAP = {
    "stylesheet": "css",
    "icon": "icon",
    "shortcut icon": "icon",
    "apple-touch-icon": "icon",
    "apple-touch-icon-precomposed": "icon",
    "preload": "link-preload",
    "prefetch": "link-prefetch",
    "dns-prefetch": "link-dns-prefetch",
}

def extract_assets():
    seen = set()
    write_header = not os.path.exists(CSV_PATH)

    with open(CSV_PATH, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)

        if write_header:
            writer.writerow(["Asset URL", "Asset Type"])

        for root, _, files in os.walk(HTML_DIR):
            for file in files:
                if not file.lower().endswith(".html"):
                    continue

                html_path = Path(root) / file
                soup = BeautifulSoup(
                    html_path.read_text(encoding="utf-8", errors="ignore"),
                    "html.parser"
                )

                def add(raw_url: str, asset_type: str):
                    if not raw_url:
                        return
                    full_url = urljoin(BASE_SITE, raw_url.strip())
                    key = (full_url, asset_type)
                    if key not in seen:
                        writer.writerow([full_url, asset_type])
                        seen.add(key)

                # 🖼 Images
                for img in soup.select("img[src]"):
                    add(img.get("src"), "image")

                # 📜 JavaScript
                for js in soup.select("script[src]"):
                    add(js.get("src"), "js")

                # 📄 PDFs
                for a in soup.select("a[href]"):
                    href = a.get("href", "").strip()
                    if href and urlparse(href).path.lower().endswith(".pdf"):
                        add(href, "pdf")

                # 🎥 Videos
                for video in soup.select("video[src]"):
                    add(video.get("src"), "video")

                for source in soup.select("video source[src], source[src]"):
                    src = source.get("src", "").strip()
                    if src and urlparse(src).path.lower().endswith(tuple(VIDEO_EXTENSIONS)):
                        add(src, "video")

                # 🔗 LINK TAGS (NEW & FIXED)
                for link in soup.select("link[href]"):
                    href = link.get("href", "").strip()
                    rel_list = link.get("rel", [])

                    if not href or not rel_list:
                        continue

                    # rel can be a list → normalize
                    rel_value = " ".join(rel_list).lower()

                    asset_type = REL_TYPE_MAP.get(rel_value)

                    if not asset_type:
                        # fallback for unknown rels
                        asset_type = f"link:{rel_value}"

                    add(href, asset_type)

    print(f"✅ Asset CSV created: {CSV_PATH}")

if __name__ == "__main__":
    extract_assets()
