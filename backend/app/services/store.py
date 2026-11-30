"""Read one pinned immutable snapshot per request, using parameterized DuckDB queries."""

import json
import re
from pathlib import Path

import duckdb


class Store:
    def __init__(self, root: Path, snapshot: str | None = None):
        self.root = root
        self._snapshot = snapshot

    def snapshot_id(self) -> str | None:
        if self._snapshot is not None:
            return self._snapshot
        pointer = self.root / "current.json"
        if not pointer.exists():
            return None
        snapshot = json.loads(pointer.read_text())["snapshot_id"]
        if not re.fullmatch(r"[a-f0-9]{64}", snapshot):
            raise ValueError("Invalid snapshot pointer")
        return snapshot

    def pinned(self):
        return Store(self.root, self.snapshot_id())

    def manifest(self) -> dict | None:
        snapshot = self.snapshot_id()
        if snapshot is None:
            return None
        return json.loads((self.root / "snapshots" / snapshot / "manifest.json").read_text())

    def observations(
        self, market: str | None = None, year: int | None = None, available_as_of: str | None = None
    ) -> list[dict]:
        snapshot = self.snapshot_id()
        if snapshot is None:
            return []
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
        with duckdb.connect(config={"threads": 2}) as db:
            cursor = db.execute(query, args)
            names = [d[0] for d in cursor.description]
            return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]
