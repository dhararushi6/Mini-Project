"""SQLite persistence for facts explicitly confirmed by the user."""

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import UUID


def _database_path() -> Path:
    configured = os.getenv("FACT_LEDGER_DB_PATH")
    if configured:
        return Path(configured)
    # repository root / data / processed
    root = Path(__file__).resolve().parents[4]
    return root / "data" / "processed" / "fact_ledger.sqlite3"


def _connect(owner: str) -> sqlite3.Connection:
    import hashlib
    path = _database_path()
    namespace = hashlib.sha256(owner.encode()).hexdigest()[:32]
    path = path.with_name(f"{path.stem}-{namespace}.sqlite3")
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_ledger(owner: str) -> None:
    with _connect(owner) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS confirmed_documents (
                document_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                confirmed_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS confirmed_facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id TEXT NOT NULL,
                field TEXT NOT NULL,
                value TEXT NOT NULL,
                source_page INTEGER,
                FOREIGN KEY(document_id) REFERENCES confirmed_documents(document_id)
                    ON DELETE CASCADE
            )
        """)
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_confirmed_facts_document "
            "ON confirmed_facts(document_id)"
        )


def save_confirmed_facts(
    document_id: UUID,
    filename: str,
    facts: list[dict[str, Any]],
    owner: str,
) -> dict[str, Any]:
    initialize_ledger(owner)
    confirmed_at = datetime.now(timezone.utc).isoformat()
    with _connect(owner) as connection:
        connection.execute(
            "INSERT OR REPLACE INTO confirmed_documents "
            "(document_id, filename, confirmed_at) VALUES (?, ?, ?)",
            (str(document_id), Path(filename).name, confirmed_at),
        )
        connection.execute(
            "DELETE FROM confirmed_facts WHERE document_id = ?",
            (str(document_id),),
        )
        connection.executemany(
            "INSERT INTO confirmed_facts (document_id, field, value, source_page) "
            "VALUES (?, ?, ?, ?)",
            [
                (
                    str(document_id),
                    item["field"],
                    item["value"],
                    item.get("source_page"),
                )
                for item in facts
            ],
        )
    return {
        "document_id": str(document_id),
        "filename": Path(filename).name,
        "confirmed_at": confirmed_at,
        "status": "user_confirmed",
        "facts": facts,
        "notice": (
            "These facts were confirmed by the user. User confirmation does not "
            "independently prove that a statement is true or verify the law."
        ),
    }


def list_confirmed_documents(owner: str) -> list[dict[str, Any]]:
    initialize_ledger(owner)
    with _connect(owner) as connection:
        documents = connection.execute(
            "SELECT document_id, filename, confirmed_at "
            "FROM confirmed_documents ORDER BY confirmed_at DESC"
        ).fetchall()
        result = []
        for document in documents:
            fact_rows = connection.execute(
                "SELECT field, value, source_page FROM confirmed_facts "
                "WHERE document_id = ? ORDER BY id",
                (document["document_id"],),
            ).fetchall()
            result.append({
                "document_id": document["document_id"],
                "filename": document["filename"],
                "confirmed_at": document["confirmed_at"],
                "status": "user_confirmed",
                "facts": [dict(row) for row in fact_rows],
            })
    return result
