from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

JobStatus = Literal["queued", "running", "succeeded", "failed", "cancelled"]


class Job(BaseModel):
    id: str
    kind: Literal["verify_snapshot"]
    snapshot_id: str
    status: JobStatus
    progress: int = Field(ge=0, le=100)
    cancel_requested: bool
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    result_snapshot_id: str | None
    error_code: str | None
    retry_of: str | None


class JobPage(BaseModel):
    items: list[Job]
    total: int
    limit: int
    offset: int
    next_offset: int | None
