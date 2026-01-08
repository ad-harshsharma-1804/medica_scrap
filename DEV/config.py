# config.py
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ===== BASE =====
EXECUTABLE_ROOT = Path(os.getenv("EXECUTABLE_ROOT"))
BASE_SITE = os.getenv("BASE_SITE")
SITE_ROOT = Path(os.getenv("SITE_ROOT"))
SERVER_ROOT = Path(os.getenv("SERVER_ROOT"))


STORAGE_FILE = EXECUTABLE_ROOT / "resources/storage.json"
COOKIE_FILE = EXECUTABLE_ROOT / "resources/cookie.json"

# ===== CORE STRUCTURE =====
HTML_DIR = SITE_ROOT / "htmls"
ASSETS_DIR = SITE_ROOT / "assets"

# ===== CSVs =====
CSV_PATH = SITE_ROOT / "crawl_assets.csv"
CSS_ASSET_CSV_PATH = SITE_ROOT / "css_asset.csv"
URL_CSV_PATH = SITE_ROOT / "all_urls.csv"
UNIQUE_URLS_CSV = SITE_ROOT / "unique_urls.csv"

# ===== ASSET TYPES =====
IMAGES_DIR = ASSETS_DIR / "images"
CSS_DIR = ASSETS_DIR / "css"
JS_DIR = ASSETS_DIR / "js"
PDF_DIR = ASSETS_DIR / "pdfs"
VIDEO_DIR = ASSETS_DIR / "videos"
ICON_DIR = ASSETS_DIR / "icons"

FAILED_ASSETS_CSV = SITE_ROOT / "failed_assets.csv"
FAILED_CRAWL_DIR = SITE_ROOT / "failed_crawl"
ASSET_SUMMARY_CSV = SITE_ROOT / "assets_summary.csv"
# FAILED_CRAWL_CSV_PATH = SITE_ROOT / "failed_crawl.csv"
FAILED_CRAWL_CSV_PATH = FAILED_CRAWL_DIR / "failed_crawl_retry.csv"

REQUEST_TIMEOUT=60000