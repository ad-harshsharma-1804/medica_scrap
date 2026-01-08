import csv
import sys
from pathlib import Path

# ================= PATH SETUP =================

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import (
    BASE_SITE,
    HTML_DIR,
    FAILED_CRAWL_CSV_PATH
)

# ================= CONFIG =================

FAILED_TITLE = "<title>Just a moment...</title>"

# ================= HELPERS =================

def html_path_to_url(html_path: Path) -> str:
    """
    Convert:
      htmls/foo/bar.html
    To:
      BASE_SITE + /foo/bar
    """
    relative_path = html_path.relative_to(HTML_DIR)
    url_path = relative_path.with_suffix("")  # remove .html
    return f"{BASE_SITE.rstrip('/')}/{url_path.as_posix()}"

# ================= MAIN =================

def scan_htmls_for_failures():
    FAILED_CRAWL_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

    write_header = not FAILED_CRAWL_CSV_PATH.exists()

    with open(FAILED_CRAWL_CSV_PATH, "a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)

        if write_header:
            writer.writerow(["url"])

        for html_file in HTML_DIR.rglob("*.html"):
            try:
                content = html_file.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue

            if FAILED_TITLE in content:
                url = html_path_to_url(html_file)
                writer.writerow([url])

    print("✅ Failed HTML scan complete")

# ================= ENTRY =================

if __name__ == "__main__":
    scan_htmls_for_failures()
