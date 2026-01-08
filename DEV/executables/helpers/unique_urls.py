import csv
import sys
import hashlib
from urllib.parse import urlparse
from pathlib import Path

# ================= CONFIG =================

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import (
    URL_CSV_PATH,
    UNIQUE_URLS_CSV
)


# ================= HELPERS =================

def normalize_url(url: str) -> str:
    """
    Normalize URL for uniqueness:
    - remove fragment
    - remove query
    - remove trailing slash
    """
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"

def hash_url(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode()).hexdigest()

# ================= MAIN =================

def make_unique_urls():
    seen = {}

    with open(URL_CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            raw_url = row["Target URL"].strip()
            url_type = row["Target Type"]

            if not raw_url:
                continue

            key = hash_url(raw_url)

            if key not in seen:
                seen[key] = {
                    "URL": normalize_url(raw_url),
                    "Type": url_type
                }

    with open(UNIQUE_URLS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["URL", "Type"])

        for entry in seen.values():
            writer.writerow([entry["URL"], entry["Type"]])

    print(f"✅ Unique URLs created: {UNIQUE_URLS_CSV}")
    print(f"🔢 Total unique URLs: {len(seen)}")

# ================= ENTRY =================

if __name__ == "__main__":
    make_unique_urls()
