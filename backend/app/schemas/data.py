"""Public contracts: missing data and synthetic status are never implicit."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class GeographyKey(BaseModel):
    id: str = Field(pattern=r"^\d{5}$")
    type: Literal["county"] = "county"
    vintage: str


class Observation(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    geography: GeographyKey
    name: str
    metric_code: str
    value: float | None
    unit: Literal["persons", "households", "housing_units"]
    margin_of_error: float | None = Field(default=None, ge=0)
    period_start: date
    period_end: date
    source_id: str = "census_acs5"
    release_id: str
    published_at: date | None = None
    retrieved_at: datetime
    observation_type: Literal["survey"] = "survey"
    quality_flags: list[str]
    missing_reason: str | None = None
    synthetic: bool


class ReleaseManifest(BaseModel):
    source_id: str = "census_acs5"
    release_id: str
    source_url: str
    sha256: str
    retrieved_at: datetime
    published_at: date | None = None
    availability_status: str = "publication_date_unverified"
    schema_version: str = "acs5-county-v1"
    artifact_path: str
    terms_url: str = "https://www.census.gov/about/policies/privacy.html"
    synthetic: bool
