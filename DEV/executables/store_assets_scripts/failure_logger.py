import csv
import sys
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import CSV_PATH, CSS_DIR, STORAGE_FILE


def log_failed_asset(
    csv_path: Path,
    asset_url: str,
    asset_type: str,
    reason: str,
    script_name: str = ""
):
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    write_header = not csv_path.exists()

    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        if write_header:
            writer.writerow([
                "Timestamp",
                "Asset URL",
                "Asset Type",
                "Failure Reason",
                "Script"
            ])

        writer.writerow([
            datetime.utcnow().isoformat(),
            asset_url,
            asset_type,
            reason,
            script_name
        ])
