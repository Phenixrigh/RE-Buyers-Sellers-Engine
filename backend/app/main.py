"""Read-only research API. No network-triggered ingestion or admin surface yet."""

import csv
import io
import os
from datetime import date
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response

from backend.app.services.store import Store


def create_app(root: Path | None = None) -> FastAPI:
    store = Store(root or Path(os.environ.get("RE_DATA_DIR", "data")))
    app = FastAPI(title="Demographic Intelligence", version="0.1.0")

    def profile(reader, market, year):
        rows = reader.observations(market, year)
        if not rows:
            raise HTTPException(404, "No observations for this market and period")
        return {
            "market_id": market,
            "name": rows[0]["name"],
            "snapshot_id": reader.snapshot_id(),
            "synthetic": any(r["synthetic"] for r in rows),
            "observations": rows,
            "coverage": "ACS five-year county survey estimates; not buyer or seller transactions",
        }

    @app.get("/api/v1/health")
    def health():
        reader = store.pinned()
        try:
            manifest = reader.manifest()
            ready = bool(reader.observations())
        except (OSError, ValueError):
            manifest, ready = None, False
        return {
            "status": "ok",
            "data_ready": ready,
            "synthetic": manifest["synthetic"] if manifest else None,
        }

    @app.get("/api/v1/sources")
    def sources():
        manifest = store.pinned().manifest()
        return {"items": [manifest] if manifest else []}

    @app.get("/api/v1/geographies")
    def geographies(
        limit: Annotated[int, Query(ge=1, le=500)] = 100, offset: Annotated[int, Query(ge=0)] = 0
    ):
        reader = store.pinned()
        markets = {}
        for row in reader.observations():
            geo = row["geography"]
            key = geo["type"] + ":" + geo["id"]
            markets[key] = {
                "id": key,
                "name": row["name"],
                **{"geography": geo},
                "year": int(row["period_end"][:4]),
                "synthetic": row["synthetic"],
            }
        return {
            "items": list(markets.values())[offset : offset + limit],
            "total": len(markets),
            "snapshot_id": reader.snapshot_id(),
        }

    @app.get("/api/v1/markets/compare")
    def compare(
        ids: Annotated[list[str], Query(min_length=1, max_length=3)],
        year: Annotated[int | None, Query(ge=2009, le=date.today().year)] = None,
    ):
        reader = store.pinned()
        return {
            "snapshot_id": reader.snapshot_id(),
            "markets": [profile(reader, market, year) for market in dict.fromkeys(ids)],
        }

    @app.get("/api/v1/markets/{market}/profile")
    def market_profile(
        market: str, year: Annotated[int | None, Query(ge=2009, le=date.today().year)] = None
    ):
        return profile(store.pinned(), market, year)

    @app.get("/api/v1/markets/{market}/export.csv")
    def export(
        market: str, year: Annotated[int | None, Query(ge=2009, le=date.today().year)] = None
    ):
        result = profile(store.pinned(), market, year)
        output = io.StringIO()
        flattened = []
        for row in result["observations"]:
            flat = {
                **row,
                **{f"geography_{k}": v for k, v in row["geography"].items()},
                "snapshot_id": result["snapshot_id"],
            }
            del flat["geography"]
            flat["quality_flags"] = ";".join(flat["quality_flags"])
            for key, value in flat.items():
                if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                    flat[key] = "'" + value
            flattened.append(flat)
        writer = csv.DictWriter(output, fieldnames=list(flattened[0]))
        writer.writeheader()
        writer.writerows(flattened)
        return Response(
            output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="market.csv"'},
        )

    return app


app = create_app()
