
"""SQLite storage for mock ServiceDesk tickets."""

import hashlib
import os
import sqlite3
import uuid
from pathlib import Path


class TicketStore:
    def __init__(self, db_path: str | None = None):
        self.db_path = Path(
            db_path or os.getenv("TICKET_DB_PATH", "data/tickets.db")
        )

        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    ticket_id TEXT PRIMARY KEY,
                    idempotency_key TEXT NOT NULL UNIQUE,
                    title TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    asset TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    @staticmethod
    def _make_key(
        title: str,
        severity: str,
        asset: str,
        description: str,
    ) -> str:
        content = "|".join([
            title.strip(),
            severity.strip().lower(),
            asset.strip(),
            description.strip(),
        ])

        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def create_ticket(
        self,
        title: str,
        severity: str,
        asset: str,
        description: str,
    ) -> dict:
        key = self._make_key(
            title, severity, asset, description
        )

        ticket_id = f"SEC-{uuid.uuid4().hex[:12].upper()}"

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO tickets (
                    ticket_id,
                    idempotency_key,
                    title,
                    severity,
                    asset,
                    description,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    key,
                    title.strip(),
                    severity,
                    asset.strip(),
                    description.strip(),
                    "open",
                ),
            )

            row = connection.execute(
                """
                SELECT ticket_id, status
                FROM tickets
                WHERE idempotency_key = ?
                """,
                (key,),
            ).fetchone()

        return {
            "ticket_id": row["ticket_id"],
            "status": row["status"],
            "created": row["ticket_id"] == ticket_id,
        }
