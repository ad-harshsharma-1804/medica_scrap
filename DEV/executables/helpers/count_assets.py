import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

# ================= PATH SETUP =================

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import ASSETS_DIR, HTML_DIR, ASSET_SUMMARY_CSV

# ================= CONFIG =================

HTML_EXCLUDE_KEYWORDS = (".js", ".css", ".pdf")

# ================= LOGIC =================

def count_assets_and_htmls():
    counts = defaultdict(int)

    # ---------- COUNT ASSETS ----------
    if not ASSETS_DIR.exists():
        raise RuntimeError(f"❌ Assets directory does not exist: {ASSETS_DIR}")

    for asset_type_dir in ASSETS_DIR.iterdir():
        if not asset_type_dir.is_dir():
            continue

        asset_type = asset_type_dir.name

        for root, dirs, files in os.walk(asset_type_dir):
            counts[asset_type] += len(files)

    # ---------- COUNT HTML FILES ----------
    if not HTML_DIR.exists():
        raise RuntimeError(f"❌ HTML directory does not exist: {HTML_DIR}")

    html_count = 0

    for html_file in HTML_DIR.rglob("*.html"):
        name = html_file.name.lower()

        # Exclude misleading filenames
        if any(ext in name for ext in HTML_EXCLUDE_KEYWORDS):
            continue

        html_count += 1

    counts["html"] = html_count

    # ---------- WRITE CSV ----------
    ASSET_SUMMARY_CSV.parent.mkdir(parents=True, exist_ok=True)

    with open(ASSET_SUMMARY_CSV, mode="w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["type", "file_count"])

        for key, count in sorted(counts.items()):
            writer.writerow([key, count])

    print(f"✅ Asset + HTML summary generated: {ASSET_SUMMARY_CSV}")

# ================= ENTRY =================

if __name__ == "__main__":
    count_assets_and_htmls()