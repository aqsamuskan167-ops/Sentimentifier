-- Sentimentifier database schema (SQLite)
-- Applied automatically on app startup via db.init_database()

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
