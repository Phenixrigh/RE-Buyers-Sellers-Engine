from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from backend.app.schemas.jobs import Job, JobPage, JobStatus
from backend.app.services.jobs import JobStore


def router(jobs: JobStore) -> APIRouter:
    routes = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])

    @routes.get("", response_model=JobPage)
    def list_jobs(
        status: JobStatus | None = None,
        limit: Annotated[int, Query(ge=1, le=100)] = 50,
        offset: Annotated[int, Query(ge=0, le=2147483647)] = 0,
    ):
        return jobs.page(status, limit, offset)

    @routes.get("/{job_id}", response_model=Job)
    def job_detail(job_id: str):
        try:
            return jobs.get(job_id)
        except KeyError as exc:
            raise HTTPException(404, "Job not found") from exc

    return routes
