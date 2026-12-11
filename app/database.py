import json
import sqlite3
from datetime import datetime, timezone
from app.config import DB_PATH


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS annotation_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image_name TEXT NOT NULL,
                ai_raw_json TEXT NOT NULL,
                human_verified_json TEXT NOT NULL,
                objects_count INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def save_annotation_record(image_name: str, ai_raw: list, human_verified: list) -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO annotation_logs (image_name, ai_raw_json, human_verified_json, objects_count, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                image_name,
                json.dumps(ai_raw),
                json.dumps(human_verified),
                len(human_verified),
                datetime.now(timezone.utc).isoformat(),
            ),
        )