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
VIDEO_EXTENSIONS = {".mp4", ".webm", ".ogg", ".mov"}

# === MAIN ===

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
                    full_url = urljoin(BASE_SITE, raw_url.strip())
                    key = (full_url, asset_type)
                    if key not in seen:
                        writer.writerow([full_url, asset_type])
                        seen.add(key)

                # 🖼 Images
                for img in soup.select("img[src]"):
                    add(img["src"], "image")

                # 🎨 CSS
                for css in soup.select("link[rel='stylesheet'][href]"):
                    add(css["href"], "css")

                # 📜 JS
                for js in soup.select("script[src]"):
                    add(js["src"], "js")

                # 📄 PDFs
                for a in soup.select("a[href]"):
                    href = a.get("href", "").strip()
                    if not href:
                        continue
                    if urlparse(href).path.lower().endswith(".pdf"):
                        add(href, "pdf")

                # 🎥 VIDEOS (NEW)
                # <video src="">
                for video in soup.select("video[src]"):
                    add(video["src"], "video")

                # <video><source src=""></video>
                for source in soup.select("video source[src], source[src]"):
                    src = source.get("src", "").strip()
                    if not src:
                        continue
                    if urlparse(src).path.lower().endswith(tuple(VIDEO_EXTENSIONS)):
                        add(src, "video")

    print(f"✅ Asset CSV created: {CSV_PATH}")

if __name__ == "__main__":
    extract_assets()
