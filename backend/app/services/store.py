"""Read one pinned immutable snapshot per request, using parameterized DuckDB queries."""

import json
import re
from pathlib import Path

import duckdb

from backend.app.services.integrity import StorageError, verify_snapshot


def read_current_snapshot_id(root: Path) -> str | None:
    """Read only pointer identity so damaged snapshots can still be queued for verification."""
    try:
        pointer = root / "current.json"
        if not pointer.exists():
            return None
        snapshot = json.loads(pointer.read_text())["snapshot_id"]
        if not isinstance(snapshot, str) or not re.fullmatch("[a-f0-9]{64}", snapshot):
            raise ValueError("Invalid snapshot identity")
        return snapshot
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise StorageError("Current snapshot pointer is unavailable or corrupt") from exc


class Store:
    def __init__(self, root: Path, snapshot: str | None = None, *, frozen: bool = False):
        self.root, self._snapshot, self._frozen = root, snapshot, frozen

    def snapshot_id(self) -> str | None:
        if self._frozen or self._snapshot is not None:
            return self._snapshot
        snapshot = read_current_snapshot_id(self.root)
        if snapshot is not None:
            verify_snapshot(self.root, snapshot)
        return snapshot

    def pinned(self, snapshot: str | None = None):
        selected = snapshot if snapshot is not None else self.snapshot_id()
        if selected is not None:
            verify_snapshot(self.root, selected)
        return Store(self.root, selected, frozen=True)

    def manifest(self) -> dict | None:
        snapshot = self.snapshot_id()
        return verify_snapshot(self.root, snapshot).model_dump(mode="json") if snapshot else None

    def observations(
        self, market: str | None = None, year: int | None = None, available_as_of: str | None = None
    ) -> list[dict]:
        snapshot = self.snapshot_id()
        if snapshot is None:
            return []
        verify_snapshot(self.root, snapshot)
        path = self.root / "snapshots" / snapshot / "observations.parquet"
        clauses, args = [], [str(path)]
        if market is not None:
            clauses.append("geography.type || ':' || geography.id = ?")
            args.append(market)
        if year is not None:
            clauses.append("period_end = ?")
            args.append(f"{year}-12-31")
        if available_as_of is not None:
            clauses.append("published_at IS NOT NULL AND published_at <= ?")
            args.append(available_as_of)
        query = "SELECT * FROM read_parquet(?)"
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY geography.id, period_end, metric_code"
        try:
            with duckdb.connect(config={"threads": 2}) as db:
                cursor = db.execute(query, args)
                names = [d[0] for d in cursor.description]
                return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]
        except duckdb.Error as exc:
            raise StorageError("Snapshot query failed") from exc
