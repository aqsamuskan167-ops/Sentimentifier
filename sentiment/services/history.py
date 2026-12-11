"""Persistence and querying for sentiment analysis history."""

from __future__ import annotations

import csv
import io
import logging
from datetime import datetime
from typing import Any

from db import get_connection

logger = logging.getLogger(__name__)

VALID_SENTIMENTS = frozenset({"positive", "neutral", "negative"})
VALID_SORT = frozenset({"latest", "oldest"})


def save_analysis(
    input_text: str,
    analysis: dict[str, Any],
    source_type: str = "text",
) -> int:
    """Persist one analysis record and return its id."""
    if source_type not in ("text", "file"):
        raise ValueError("source_type must be 'text' or 'file'")

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO sentiment_history (
                input_text,
                predicted_sentiment,
                confidence_percentage,
                positive_score,
                neutral_score,
                negative_score,
                source_type,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                input_text.strip(),
                analysis["sentiment"],
                analysis["confidence"],
                analysis["positive_score"],
                analysis["neutral_score"],
                analysis["negative_score"],
                source_type,
                datetime.utcnow().isoformat(timespec="seconds"),
            ),
        )
        conn.commit()
        record_id = cursor.lastrowid
    logger.info("Saved history record id=%s sentiment=%s", record_id, analysis["sentiment"])
    return record_id


def get_by_id(record_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM sentiment_history WHERE id = ?",
            (record_id,),
        ).fetchone()
    return dict(row) if row else None


def list_records(
    page: int = 1,
    per_page: int = 10,
    search: str = "",
    sentiment_filter: str = "",
    sort: str = "latest",
) -> dict[str, Any]:
    """Return paginated history with optional search and filters."""
    page = max(1, page)
    per_page = max(1, min(per_page, 100))
    sort = sort if sort in VALID_SORT else "latest"
    order = "DESC" if sort == "latest" else "ASC"

    conditions: list[str] = []
    params: list[Any] = []

    if search.strip():
        conditions.append("input_text LIKE ?")
        params.append(f"%{search.strip()}%")

    if sentiment_filter in VALID_SENTIMENTS:
        conditions.append("predicted_sentiment = ?")
        params.append(sentiment_filter)

    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    with get_connection() as conn:
        total = conn.execute(
            f"SELECT COUNT(*) FROM sentiment_history {where}",
            params,
        ).fetchone()[0]

        offset = (page - 1) * per_page
        rows = conn.execute(
            f"""
            SELECT * FROM sentiment_history
            {where}
            ORDER BY created_at {order}
            LIMIT ? OFFSET ?
            """,
            [*params, per_page, offset],
        ).fetchall()

    total_pages = max(1, (total + per_page - 1) // per_page)
    return {
        "records": [dict(r) for r in rows],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
        "has_prev": page > 1,
        "has_next": page < total_pages,
    }


def export_csv(
    search: str = "",
    sentiment_filter: str = "",
    sort: str = "latest",
) -> str:
    """Export filtered records as UTF-8 CSV string (with BOM for Excel)."""
    data = list_records(
        page=1,
        per_page=100000,
        search=search,
        sentiment_filter=sentiment_filter,
        sort=sort,
    )
    output = io.StringIO()
    output.write("\ufeff")  # UTF-8 BOM for Excel Urdu support
    writer = csv.writer(output)
    writer.writerow(["Date", "Text", "Sentiment", "Confidence"])

    for record in data["records"]:
        writer.writerow([
            record["created_at"],
            record["input_text"],
            record["predicted_sentiment"],
            f"{record['confidence_percentage']:.1f}%",
        ])

    return output.getvalue()
