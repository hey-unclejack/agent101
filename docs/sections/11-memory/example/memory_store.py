"""A tiny, local memory store for the Northstar Books lesson example."""

from __future__ import annotations

import argparse
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


# --8<-- [start:complete-program]
@dataclass(frozen=True)
class MemoryItem:
    user_id: str
    key: str
    value: str
    source: str
    updated_at: str


class MemoryStore:
    """Store one current, source-tagged value per user and memory key."""

    # --8<-- [start:schema-and-write]
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    user_id TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    source TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (user_id, key)
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def remember(self, user_id: str, key: str, value: str, source: str) -> None:
        """Save a memory, replacing the same user's value for this key."""
        if not all(part.strip() for part in (user_id, key, value, source)):
            raise ValueError("user_id, key, value, and source are required")

        updated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO memories (user_id, key, value, source, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(user_id, key) DO UPDATE SET
                    value = excluded.value,
                    source = excluded.source,
                    updated_at = excluded.updated_at
                """,
                (user_id, key, value, source, updated_at),
            )
    # --8<-- [end:schema-and-write]

    # --8<-- [start:scoped-recall]
    def recall(self, user_id: str, key: str) -> MemoryItem | None:
        """Return only the requested user's record for this exact key."""
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT user_id, key, value, source, updated_at
                FROM memories
                WHERE user_id = ? AND key = ?
                """,
                (user_id, key),
            ).fetchone()

        if row is None:
            return None
        return MemoryItem(**dict(row))
    # --8<-- [end:scoped-recall]

    # --8<-- [start:update-and-forget]
    def forget(self, user_id: str, key: str) -> bool:
        """Remove one memory and report whether a record was removed."""
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM memories WHERE user_id = ? AND key = ?",
                (user_id, key),
            )
        return cursor.rowcount > 0
    # --8<-- [end:update-and-forget]


def main() -> None:
    # --8<-- [start:cli]
    parser = argparse.ArgumentParser(description="Manage Northstar demo memory")
    parser.add_argument("--db", default="northstar-memory.sqlite3")
    commands = parser.add_subparsers(dest="command", required=True)

    remember_parser = commands.add_parser("remember")
    remember_parser.add_argument("--user", required=True)
    remember_parser.add_argument("--key", required=True)
    remember_parser.add_argument("--value", required=True)
    remember_parser.add_argument("--source", required=True)

    recall_parser = commands.add_parser("recall")
    recall_parser.add_argument("--user", required=True)
    recall_parser.add_argument("--key", required=True)

    forget_parser = commands.add_parser("forget")
    forget_parser.add_argument("--user", required=True)
    forget_parser.add_argument("--key", required=True)
    # --8<-- [end:cli]

    args = parser.parse_args()
    store = MemoryStore(args.db)

    if args.command == "remember":
        store.remember(args.user, args.key, args.value, args.source)
        print(f"Saved memory: {args.key}")
    elif args.command == "recall":
        item = store.recall(args.user, args.key)
        if item is None:
            print(f"No memory found for {args.user} / {args.key}")
            return
        print(f"Memory for {item.user_id} / {item.key}:")
        print(f"value: {item.value}")
        print(f"source: {item.source}")
        print(f"updated_at: {item.updated_at}")
    elif args.command == "forget":
        if store.forget(args.user, args.key):
            print(f"Forgot memory: {args.key}")
        else:
            print(f"No memory found for {args.user} / {args.key}")


if __name__ == "__main__":
    main()
# --8<-- [end:complete-program]
