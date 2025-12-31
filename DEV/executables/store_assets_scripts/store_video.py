import csv
import sys
import hashlib
from urllib.parse import urlparse
from pathlib import Path
import requests

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, VIDEO_DIR

TIMEOUT = 120


def safe_video_name(url: str):
    parsed = urlparse(url)
    filename = Path(parsed.path).name or "video"

    if parsed.query:
        qhash = hashlib.md5(parsed.query.encode()).hexdigest()[:8]
        stem = Path(filename).stem
        suffix = Path(filename).suffix or ".mp4"
        filename = f"{stem}__{qhash}{suffix}"

    return filename


def save_videos():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            if row["Asset Type"] != "video":
                continue

            url = row["Asset URL"]
            parsed = urlparse(url)

            folder = Path(parsed.path.lstrip("/")).parent
            filename = safe_video_name(url)
            save_path = Path(VIDEO_DIR) / folder / filename

            if save_path.exists():
                continue

            save_path.parent.mkdir(parents=True, exist_ok=True)

            print(f"\n🎬 Downloading video:\n{url}")

            try:
                r = requests.get(url, stream=True, timeout=TIMEOUT)
                r.raise_for_status()

                with open(save_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)

                print(f"✅ Video saved: {save_path}")

            except Exception as e:
                print(f"❌ Video failed: {url} → {e}")
