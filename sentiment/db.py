"""Database initialization and connection helpers."""

import logging
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from config import DATA_DIR, DATABASE_PATH

logger = logging.getLogger(__name__)

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS sentiment_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    input_text TEXT NOT NULL,
    predicted_sentiment TEXT NOT NULL CHECK (
        predicted_sentiment IN ('positive', 'neutral', 'negative')
    ),
    confidence_percentage REAL NOT NULL,
    positive_score REAL NOT NULL DEFAULT 0,
    neutral_score REAL NOT NULL DEFAULT 0,
    negative_score REAL NOT NULL DEFAULT 0,
    source_type TEXT NOT NULL DEFAULT 'text' CHECK (source_type IN ('text', 'file')),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_sentiment_history_created_at
    ON sentiment_history (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_sentiment_history_sentiment
    ON sentiment_history (predicted_sentiment);
"""


def init_database() -> None:
    """Create data directory and apply schema migration."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    logger.info("Database initialized at %s", DATABASE_PATH)


@contextmanager
def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
