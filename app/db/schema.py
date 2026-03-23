def create_tables(connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS runs (
            run_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            target_name TEXT NOT NULL,
            target_url TEXT NOT NULL,
            include_keywords TEXT NOT NULL,
            exclude_keywords TEXT NOT NULL,
            fetched INTEGER NOT NULL,
            matched INTEGER NOT NULL,
            ok INTEGER NOT NULL,
            error_message TEXT
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            source TEXT NOT NULL,
            published_at TEXT NOT NULL,
            matched INTEGER NOT NULL,
            FOREIGN KEY(run_id) REFERENCES runs(run_id)
        )
        """
    )
