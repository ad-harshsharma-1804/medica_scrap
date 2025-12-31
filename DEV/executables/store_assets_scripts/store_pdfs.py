import csv
import sys
import hashlib
from urllib.parse import urlparse
from pathlib import Path
import requests

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, PDF_DIR

TIMEOUT = 60


def safe_pdf_name(url: str):
    parsed = urlparse(url)
    filename = Path(parsed.path).name or "document.pdf"

    if parsed.query:
        qhash = hashlib.md5(parsed.query.encode()).hexdigest()[:8]
        stem = Path(filename).stem
        filename = f"{stem}__{qhash}.pdf"

    return filename


def save_pdfs():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            if row["Asset Type"] != "pdf":
                continue

            url = row["Asset URL"]
            parsed = urlparse(url)

            folder = Path(parsed.path.lstrip("/")).parent
            filename = safe_pdf_name(url)
            final_path = Path(PDF_DIR) / folder / filename

            if final_path.exists():
                continue

            final_path.parent.mkdir(parents=True, exist_ok=True)

            try:
                r = requests.get(url, timeout=TIMEOUT)
                r.raise_for_status()
                final_path.write_bytes(r.content)
                print(f"✅ PDF: {final_path}")
            except Exception as e:
                print(f"❌ PDF failed: {url} → {e}")
