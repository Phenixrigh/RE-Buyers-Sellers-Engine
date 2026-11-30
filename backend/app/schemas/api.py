"""Response contracts shared through OpenAPI with the browser client."""

from typing import Literal

from pydantic import BaseModel

from backend.app.schemas.data import GeographyKey, Observation, ReleaseManifest
from backend.app.schemas.metrics import MetricDefinition


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


class Health(BaseModel):
    status: Literal["ok"]
    data_ready: bool
    synthetic: bool | None


class GeographyItem(BaseModel):
    id: str
    name: str
    geography: GeographyKey
    year: int
    synthetic: bool


class GeographyPage(BaseModel):
    items: list[GeographyItem]
    total: int
    snapshot_id: str | None
    limit: int
    offset: int
    next_offset: int | None


class MarketProfile(BaseModel):
    market_id: str
    name: str
    snapshot_id: str
    synthetic: bool
    observations: list[Observation]
    coverage: str


class Comparison(BaseModel):
    snapshot_id: str | None
    markets: list[MarketProfile]


class SourcePage(BaseModel):
    items: list[ReleaseManifest]


class MetricPage(BaseModel):
    items: list[MetricDefinition]
