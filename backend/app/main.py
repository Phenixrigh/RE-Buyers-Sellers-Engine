"""Read-only research API. No network-triggered ingestion or admin surface yet."""

import csv
import io
import os
from datetime import date
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.app.api.jobs import router as jobs_router
from backend.app.schemas.api import (
    Comparison,
    ErrorResponse,
    GeographyPage,
    Health,
    MarketProfile,
    MetricPage,
    SourcePage,
)
from backend.app.schemas.metrics import METRICS
from backend.app.services.integrity import StorageError
from backend.app.services.jobs import JobStore
from backend.app.services.store import Store


def current_year() -> int:
    return date.today().year


def create_app(root: Path | None = None) -> FastAPI:
    store = Store(root or Path(os.environ.get("RE_DATA_DIR", "data")))
    app = FastAPI(
        title="Demographic Intelligence",
        version="0.2.0",
        responses={code: {"model": ErrorResponse} for code in [404, 422, 503]},
    )

    @app.exception_handler(StorageError)
    async def storage_error(request, exc):
        return JSONResponse(
            status_code=503,
            content={
                "error": {
                    "code": "storage_unavailable",
                    "message": "Local storage unavailable; inspect ingestion and job logs.",
                }
            },
        )

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, exc):
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "validation_error",
                    "message": "Invalid request parameters; consult /docs.",
                }
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request, exc):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": "not_found"
                    if exc.status_code == 404
                    else ("validation_error" if exc.status_code == 422 else "request_error"),
                    "message": str(exc.detail),
                }
            },
        )

    @app.get("/api/v1/metrics", response_model=MetricPage)
    def metrics():
        return {"items": list(METRICS.values())}

    def profile(reader, market, year, available_as_of=None):
        if year is not None and year > current_year():
            raise HTTPException(422, "Year cannot exceed the current year")
        rows = reader.observations(
            market, year, available_as_of.isoformat() if available_as_of else None
        )
        if not rows:
            raise HTTPException(404, "No observations for this market and period")
        result = {
            "market_id": market,
            "name": rows[0]["name"],
            "snapshot_id": reader.snapshot_id(),
            "synthetic": any(r["synthetic"] for r in rows),
            "observations": rows,
            "coverage": "ACS five-year county survey estimates; not buyer or seller transactions",
        }
        try:
            return MarketProfile.model_validate(result).model_dump(mode="json")
        except ValidationError as exc:
            raise StorageError("Stored profile violates the data contract") from exc

    @app.get("/api/v1/health", response_model=Health)
    def health():
        try:
            reader = store.pinned()
            manifest = reader.manifest()
            ready = bool(reader.observations())
        except (OSError, ValueError):
            manifest, ready = None, False
        return {
            "status": "ok",
            "data_ready": ready,
            "synthetic": manifest["synthetic"] if manifest else None,
        }

    @app.get("/api/v1/sources", response_model=SourcePage)
    def sources():
        manifest = store.pinned().manifest()
        return {"items": [manifest] if manifest else []}

    @app.get("/api/v1/geographies", response_model=GeographyPage)
    def geographies(
        limit: Annotated[int, Query(ge=1, le=500)] = 100,
        offset: Annotated[int, Query(ge=0)] = 0,
        q: Annotated[str, Query(max_length=100)] = "",
        snapshot_id: Annotated[str | None, Query(pattern=r"^[a-f0-9]{64}$")] = None,
    ):
        reader = store.pinned(snapshot_id)
        markets = {}
        for row in reader.observations():
            if q.casefold() not in row["name"].casefold() and q not in row["geography"]["id"]:
                continue
            geo = row["geography"]
            key = geo["type"] + ":" + geo["id"]
            markets[key] = {
                "id": key,
                "name": row["name"],
                "geography": geo,
                "year": int(row["period_end"][:4]),
                "synthetic": row["synthetic"],
            }
        return {
            "items": list(markets.values())[offset : offset + limit],
            "total": len(markets),
            "limit": limit,
            "offset": offset,
            "next_offset": offset + limit if offset + limit < len(markets) else None,
            "snapshot_id": reader.snapshot_id(),
        }

    @app.get("/api/v1/markets/compare", response_model=Comparison)
    def compare(
        ids: Annotated[list[str], Query(min_length=1, max_length=3)],
        year: Annotated[int | None, Query(ge=2009)] = None,
        snapshot_id: Annotated[str | None, Query(pattern=r"^[a-f0-9]{64}$")] = None,
        available_as_of: date | None = None,
    ):
        reader = store.pinned(snapshot_id)
        return {
            "snapshot_id": reader.snapshot_id(),
            "markets": [
                profile(reader, market, year, available_as_of) for market in dict.fromkeys(ids)
            ],
        }

    @app.get("/api/v1/markets/{market}/profile", response_model=MarketProfile)
    def market_profile(
        market: str,
        year: Annotated[int | None, Query(ge=2009)] = None,
        snapshot_id: Annotated[str | None, Query(pattern=r"^[a-f0-9]{64}$")] = None,
        available_as_of: date | None = None,
    ):
        return profile(store.pinned(snapshot_id), market, year, available_as_of)

    @app.get(
        "/api/v1/markets/{market}/export.csv",
        response_class=Response,
        responses={200: {"content": {"text/csv": {"schema": {"type": "string"}}}}},
    )
    def export(
        market: str,
        year: Annotated[int | None, Query(ge=2009)] = None,
        snapshot_id: Annotated[str | None, Query(pattern=r"^[a-f0-9]{64}$")] = None,
        available_as_of: date | None = None,
    ):
        result = profile(store.pinned(snapshot_id), market, year, available_as_of)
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

    app.include_router(jobs_router(JobStore(store.root)))
    return app


app = create_app()
