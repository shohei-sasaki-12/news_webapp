import logging
import uuid
from datetime import datetime

from app.config import load_settings
from app.db.connection import get_recent_runs, save_run
from app.filter.keyword_filter import apply_keyword_filter
from app.scraper.yahoo_news import YahooNewsScraper

LOGGER = logging.getLogger(__name__)


def get_dashboard_context() -> dict:
    try:
        settings = load_settings()
        history = get_recent_runs(limit=5)
        return {
            "target_name": settings["targets"]["name"],
            "target_url": settings["targets"]["url"],
            "include_keywords": settings["include_keywords"],
            "exclude_keywords": settings["exclude_keywords"],
            "history": history,
            "error": "",
        }
    except Exception as error:
        LOGGER.exception("failed to load dashboard")
        return {
            "target_name": "",
            "target_url": "",
            "include_keywords": [],
            "exclude_keywords": [],
            "history": get_recent_runs(limit=5),
            "error": f"設定ファイルの読み込みに失敗しました: {error}",
        }


def run_news_collection() -> dict:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    run_id = datetime.now().strftime("%Y-%m-%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]

    try:
        settings = load_settings()
    except Exception as error:
        fallback_settings = {
            "targets": {"name": "", "url": ""},
            "include_keywords": [],
            "exclude_keywords": [],
        }
        save_run(
            run_id=run_id,
            created_at=created_at,
            settings=fallback_settings,
            items=[],
            fetched=0,
            matched=0,
            ok=False,
            error_message=str(error),
        )
        return build_run_context(
            run_id=run_id,
            created_at=created_at,
            settings=fallback_settings,
            items=[],
            fetched=0,
            matched=0,
            saved=0,
            ok=False,
            error_message=str(error),
        )

    fetched = 0
    matched = 0
    items = []
    saved = 0
    error_message = None

    try:
        LOGGER.info("run started: %s", run_id)
        scraper = YahooNewsScraper()
        raw_html = scraper.fetch(settings)
        items = scraper.parse(raw_html, settings)
        fetched = len(items)
        items = apply_keyword_filter(items, settings)
        matched = sum(1 for item in items if item.matched)

        ok = fetched >= settings.get("min_items", 1)
        if not ok:
            error_message = "too few items"

        saved = save_run(
            run_id=run_id,
            created_at=created_at,
            settings=settings,
            items=items,
            fetched=fetched,
            matched=matched,
            ok=ok,
            error_message=error_message,
        )
        LOGGER.info("run finished: %s fetched=%s matched=%s", run_id, fetched, matched)
        return build_run_context(
            run_id=run_id,
            created_at=created_at,
            settings=settings,
            items=items,
            fetched=fetched,
            matched=matched,
            saved=saved,
            ok=ok,
            error_message=error_message,
        )
    except Exception as error:
        LOGGER.exception("run failed: %s", run_id)
        error_message = str(error)
        saved = save_run(
            run_id=run_id,
            created_at=created_at,
            settings=settings,
            items=[],
            fetched=fetched,
            matched=matched,
            ok=False,
            error_message=error_message,
        )
        return build_run_context(
            run_id=run_id,
            created_at=created_at,
            settings=settings,
            items=[],
            fetched=fetched,
            matched=matched,
            saved=saved,
            ok=False,
            error_message=error_message,
        )


def build_run_context(
    *,
    run_id: str,
    created_at: str,
    settings: dict,
    items: list,
    fetched: int,
    matched: int,
    saved: int,
    ok: bool,
    error_message: str | None,
) -> dict:
    return {
        "run_id": run_id,
        "created_at": created_at,
        "target_name": settings["targets"]["name"],
        "target_url": settings["targets"]["url"],
        "fetched": fetched,
        "matched": matched,
        "saved": saved,
        "ok": ok,
        "error": error_message or "",
        "items": items,
    }
