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
CSV_PATH = SITE_ROOT / "crawl_assets.csv"

# ===== ASSET TYPES =====
IMAGES_DIR = ASSETS_DIR / "images"
CSS_DIR = ASSETS_DIR / "css"
JS_DIR = ASSETS_DIR / "js"
PDF_DIR = ASSETS_DIR / "pdfs"
VIDEO_DIR = ASSETS_DIR / "videos"
