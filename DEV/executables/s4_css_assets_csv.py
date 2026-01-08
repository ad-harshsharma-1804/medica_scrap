import os
import re
import csv
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

# ================= PATH SETUP =================

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from config import CSS_DIR, BASE_SITE, CSS_ASSET_CSV_PATH

# ================= REGEX =================

CSS_URL_REGEX = re.compile(
    r'url\(\s*[\'"]?(.*?)[\'"]?\s*\)',
    re.IGNORECASE
)

# ================= TYPE DETECTION =================

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
VIDEO_EXTS = {".mp4", ".webm", ".ogg"}
FONT_EXTS  = {".woff", ".woff2", ".ttf", ".otf"}

def detect_asset_type(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.lower()
    ext = Path(path).suffix

    if "icon" in path or "/icons/" in path:
        return "icon"

    if ext in IMAGE_EXTS:
        return "image"

    if ext in VIDEO_EXTS:
        return "video"

    if ext in FONT_EXTS:
        return "font"

    # CMS media without extension
    if "/-/media/" in path or "/sitecore/" in path:
        return "image"

    return "unknown"

# ================= MAIN =================

def extract_css_assets():
    print("\n🎨 Extracting assets from CSS...\n")

    seen = set()
    write_header = not CSS_ASSET_CSV_PATH.exists()
    CSS_ASSET_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(CSS_ASSET_CSV_PATH, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)

        if write_header:
            writer.writerow(["Asset URL", "Asset Type"])

        for root, _, files in os.walk(CSS_DIR):
            for file in files:
                if not file.lower().endswith(".css"):
                    continue

                css_path = Path(root) / file

                try:
                    content = css_path.read_text(encoding="utf-8", errors="ignore")
                except Exception as e:
                    print(f"❌ Failed to read CSS: {css_path} → {e}")
                    continue

                for raw_url in CSS_URL_REGEX.findall(content):
                    raw_url = raw_url.strip()

                    if not raw_url or raw_url.startswith("data:"):
                        continue

                    full_url = urljoin(BASE_SITE, raw_url)
                    asset_type = detect_asset_type(full_url)

                    key = (full_url, asset_type)
                    if key not in seen:
                        writer.writerow([full_url, asset_type])
                        seen.add(key)

    print(f"\n✅ CSS asset URLs saved → {CSS_ASSET_CSV_PATH}")

# ================= ENTRY =================

if __name__ == "__main__":
    extract_css_assets()


# import os
# import re
# import csv
# import sys
# from pathlib import Path
# from urllib.parse import urljoin, urlparse

# # ================= PATH SETUP =================

# ROOT_DIR = Path(__file__).resolve().parents[1]
# sys.path.insert(0, str(ROOT_DIR))

# from config import CSS_DIR, HTML_DIR, BASE_SITE, CSS_ASSET_CSV_PATH

# # ================= REGEX =================

# CSS_URL_REGEX = re.compile(
#     r'url\(\s*[\'"]?(.*?)[\'"]?\s*\)',
#     re.IGNORECASE
# )

# STYLE_TAG_REGEX = re.compile(
#     r'<style[^>]*>(.*?)</style>',
#     re.IGNORECASE | re.DOTALL
# )

# INLINE_STYLE_REGEX = re.compile(
#     r'style\s*=\s*[\'"](.*?)[\'"]',
#     re.IGNORECASE | re.DOTALL
# )

# # ================= TYPE DETECTION =================

# IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
# VIDEO_EXTS = {".mp4", ".webm", ".ogg"}
# FONT_EXTS  = {".woff", ".woff2", ".ttf", ".otf"}

# def detect_asset_type(url: str) -> str:
#     parsed = urlparse(url)
#     path = parsed.path.lower()
#     ext = Path(path).suffix

#     if "icon" in path or "/icons/" in path:
#         return "icon"
#     if ext in IMAGE_EXTS:
#         return "image"
#     if ext in VIDEO_EXTS:
#         return "video"
#     if ext in FONT_EXTS:
#         return "font"
#     if "/-/media/" in path or "/sitecore/" in path:
#         return "image"

#     return "unknown"

# # ================= EXTRACTION HELPERS =================

# def extract_urls_from_text(text: str):
#     for raw_url in CSS_URL_REGEX.findall(text):
#         raw_url = raw_url.strip()
#         if raw_url and not raw_url.startswith("data:"):
#             yield raw_url

# # ================= MAIN =================

# def extract_css_assets():
#     print("\n🎨 Extracting assets from CSS and HTML inline styles...\n")

#     seen = set()
#     CSS_ASSET_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
#     write_header = not CSS_ASSET_CSV_PATH.exists()

#     with open(CSS_ASSET_CSV_PATH, "a", newline="", encoding="utf-8") as csvfile:
#         writer = csv.writer(csvfile)

#         if write_header:
#             writer.writerow(["Asset URL", "Asset Type"])

#         # ================= CSS FILES =================
#         for root, _, files in os.walk(CSS_DIR):
#             for file in files:
#                 if not file.lower().endswith(".css"):
#                     continue

#                 css_path = Path(root) / file
#                 try:
#                     content = css_path.read_text(encoding="utf-8", errors="ignore")
#                 except Exception as e:
#                     print(f"❌ Failed to read CSS: {css_path} → {e}")
#                     continue

#                 for raw_url in extract_urls_from_text(content):
#                     full_url = urljoin(BASE_SITE, raw_url)
#                     asset_type = detect_asset_type(full_url)

#                     key = (full_url, asset_type)
#                     if key not in seen:
#                         writer.writerow([full_url, asset_type])
#                         seen.add(key)

#         # ================= HTML FILES =================
#         for root, _, files in os.walk(HTML_DIR):
#             for file in files:
#                 if not file.lower().endswith(".html"):
#                     continue

#                 html_path = Path(root) / file
#                 try:
#                     html = html_path.read_text(encoding="utf-8", errors="ignore")
#                 except Exception as e:
#                     print(f"❌ Failed to read HTML: {html_path} → {e}")
#                     continue

#                 # <style> blocks
#                 for style_block in STYLE_TAG_REGEX.findall(html):
#                     for raw_url in extract_urls_from_text(style_block):
#                         full_url = urljoin(BASE_SITE, raw_url)
#                         asset_type = detect_asset_type(full_url)

#                         key = (full_url, asset_type)
#                         if key not in seen:
#                             writer.writerow([full_url, asset_type])
#                             seen.add(key)

#                 # inline style="..."
#                 for inline_style in INLINE_STYLE_REGEX.findall(html):
#                     for raw_url in extract_urls_from_text(inline_style):
#                         full_url = urljoin(BASE_SITE, raw_url)
#                         asset_type = detect_asset_type(full_url)

#                         key = (full_url, asset_type)
#                         if key not in seen:
#                             writer.writerow([full_url, asset_type])
#                             seen.add(key)

#     print(f"\n✅ CSS + HTML style asset URLs saved → {CSS_ASSET_CSV_PATH}")

# # ================= ENTRY =================

# if __name__ == "__main__":
#     extract_css_assets()
