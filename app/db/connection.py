import sqlite3
from pathlib import Path

from app.db import repository, schema

BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = BASE_DIR / "output"
DB_PATH = OUTPUT_DIR / "app.db"


def get_db_path() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return DB_PATH


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(get_db_path())
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        schema.create_tables(connection)
        connection.commit()


def save_run(
    *,
    run_id: str,
    created_at: str,
    settings: dict,
    items: list,
    fetched: int,
    matched: int,
    ok: bool,
    error_message: str | None,
) -> int:
    initialize_database()
    with get_connection() as connection:
        repository.insert_run(
            connection,
            run_id=run_id,
            created_at=created_at,
            settings=settings,
            fetched=fetched,
            matched=matched,
            ok=ok,
            error_message=error_message,
        )
        saved = repository.insert_items(connection, run_id, items)
        connection.commit()
        return saved


def get_recent_runs(limit: int = 5) -> list[dict]:
    initialize_database()
    with get_connection() as connection:
        return repository.fetch_recent_runs(connection, limit=limit)


def get_run_items(run_id: str) -> list[dict]:
    initialize_database()
    with get_connection() as connection:
        return repository.fetch_run_items(connection, run_id)
