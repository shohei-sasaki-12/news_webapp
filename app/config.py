import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
SETTING_PATH = BASE_DIR / "setting.json"


def load_settings() -> dict:
    with SETTING_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    target = data.get("targets") or {}
    include_keywords = [str(value).strip() for value in data.get("include_keywords", []) if str(value).strip()]
    exclude_keywords = [str(value).strip() for value in data.get("exclude_keywords", []) if str(value).strip()]

    return {
        "targets": {
            "name": str(target.get("name", "")).strip(),
            "url": str(target.get("url", "")).strip(),
        },
        "include_keywords": include_keywords,
        "exclude_keywords": exclude_keywords,
        "min_items": max(int(data.get("min_items", 1)), 0),
        "timeout_sec": max(int(data.get("timeout_sec", 10)), 1),
        "sleep_sec": max(int(data.get("sleep_sec", 1)), 0),
    }
