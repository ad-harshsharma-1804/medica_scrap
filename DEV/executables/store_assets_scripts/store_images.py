import csv
import sys
from urllib.parse import urlparse, unquote
from pathlib import Path
import requests

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, IMAGES_DIR

TIMEOUT = 30


def safe_filename_from_url(url: str) -> str:
    """
    STRICT rule:
    - filename comes ONLY from URL path
    - query string is ignored completely
    """
    parsed = urlparse(url)
    path = unquote(parsed.path)
    filename = Path(path).name
    return filename or "index"


def download_image(url: str, save_path: Path):
    save_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = requests.get(url, timeout=TIMEOUT)
        r.raise_for_status()
        save_path.write_bytes(r.content)
        print(f"✅ Saved image: {save_path}")
    except Exception as e:
        print(f"❌ Failed image: {url} → {e}")


def save_images():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            if row.get("Asset Type") != "image":
                continue

            url = row.get("Asset URL")
            if not url:
                continue

            parsed = urlparse(url)

            # Preserve real folder structure
            folder = Path(parsed.path.lstrip("/")).parent
            filename = safe_filename_from_url(url)

            final_path = Path(IMAGES_DIR) / folder / filename
            download_image(url, final_path)


if __name__ == "__main__":
    save_images()
