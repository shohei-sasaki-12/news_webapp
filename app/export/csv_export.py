import csv
from pathlib import Path

from app.db.connection import get_run_items

BASE_DIR = Path(__file__).resolve().parents[2]
EXPORT_DIR = BASE_DIR / "output" / "exports"


def export_run_csv(run_id: str) -> Path:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = EXPORT_DIR / f"{run_id}.csv"
    items = get_run_items(run_id)

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["title", "url", "source", "published_at", "matched"])
        for item in items:
            writer.writerow(
                [
                    item["title"],
                    item["url"],
                    item["source"],
                    item["published_at"],
                    item["matched"],
                ]
            )

    return csv_path
