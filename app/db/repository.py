from app.scraper.base import NewsItem


def insert_run(
    connection,
    *,
    run_id: str,
    created_at: str,
    settings: dict,
    fetched: int,
    matched: int,
    ok: bool,
    error_message: str | None,
) -> None:
    connection.execute(
        """
        INSERT INTO runs (
            run_id,
            created_at,
            target_name,
            target_url,
            include_keywords,
            exclude_keywords,
            fetched,
            matched,
            ok,
            error_message
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run_id,
            created_at,
            settings["targets"]["name"],
            settings["targets"]["url"],
            ",".join(settings.get("include_keywords", [])),
            ",".join(settings.get("exclude_keywords", [])),
            fetched,
            matched,
            int(ok),
            error_message,
        ),
    )


def insert_items(connection, run_id: str, items: list[NewsItem]) -> int:
    saved = 0
    for item in items:
        connection.execute(
            """
            INSERT INTO items (run_id, title, url, source, published_at, matched)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (run_id, item.title, item.url, item.source, item.published_at, int(item.matched)),
        )
        saved += 1
    return saved


def fetch_recent_runs(connection, limit: int = 5) -> list[dict]:
    cursor = connection.execute(
        """
        SELECT created_at, target_name, ok, fetched, matched, run_id
        FROM runs
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (limit,),
    )
    return [dict(row) for row in cursor.fetchall()]


def fetch_run_items(connection, run_id: str) -> list[dict]:
    cursor = connection.execute(
        """
        SELECT title, url, source, published_at, matched
        FROM items
        WHERE run_id = ?
        ORDER BY rowid ASC
        """,
        (run_id,),
    )
    return [dict(row) for row in cursor.fetchall()]
