from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app
from pipelines.census.acs import ingest_bytes


def seed(root):
    return ingest_bytes(
        Path("tests/fixtures/acs_counties_synthetic.json").read_bytes(),
        year=2023,
        root=root,
        synthetic=True,
    )


def test_durable_queue_progress_success_and_duplicate_enqueue(tmp_path):
    from backend.app.services.jobs import JobStore, run_once

    snapshot = seed(tmp_path)
    jobs = JobStore(tmp_path)
    job = jobs.enqueue(snapshot)
    assert jobs.enqueue(snapshot).id == job.id
    assert JobStore(tmp_path).get(job.id).status == "queued"
    assert run_once(jobs) is True
    result = jobs.get(job.id)
    assert result.status == "succeeded" and result.progress == 100
    assert result.result_snapshot_id == snapshot
    assert result.started_at and result.finished_at
    assert run_once(jobs) is False


def test_queued_cancel_and_explicit_retry_preserve_previous_attempt(tmp_path):
    from backend.app.services.jobs import JobStore, run_once

    jobs = JobStore(tmp_path)
    original = jobs.enqueue(seed(tmp_path))
    jobs.cancel(original.id)
    assert jobs.get(original.id).status == "cancelled"
    retry = jobs.retry(original.id)
    assert retry.id != original.id and retry.retry_of == original.id
    run_once(jobs)
    assert jobs.get(retry.id).status == "succeeded"
    assert jobs.get(original.id).status == "cancelled"
    with pytest.raises(ValueError):
        jobs.retry(retry.id)


def test_running_cancel_is_cooperative(tmp_path, monkeypatch):
    from backend.app.services import jobs as module

    jobs = module.JobStore(tmp_path)
    job = jobs.enqueue(seed(tmp_path))

    def verify(root, snapshot):
        jobs.cancel(job.id)

    monkeypatch.setattr(module, "verify_snapshot", verify)
    module.run_once(jobs)
    assert jobs.get(job.id).status == "cancelled"
    assert jobs.get(job.id).result_snapshot_id is None


def test_failed_job_sanitizes_error_and_can_be_retried(tmp_path):
    from backend.app.services.jobs import JobStore, run_once

    jobs = JobStore(tmp_path)
    job = jobs.enqueue("a" * 64)
    run_once(jobs)
    result = jobs.get(job.id)
    assert result.status == "failed"
    assert result.error_code == "verification_failed"
    assert str(tmp_path) not in result.model_dump_json()
    assert jobs.retry(job.id).retry_of == job.id


def test_restart_recovers_abandoned_running_job(tmp_path):
    from backend.app.services.jobs import JobStore, run_once

    jobs = JobStore(tmp_path)
    job = jobs.enqueue(seed(tmp_path))
    # Simulate persisted state left after an exited worker process.
    with jobs.connect() as db:
        db.execute("UPDATE jobs SET status='running' WHERE id=?", [job.id])
    assert run_once(jobs) is False
    assert jobs.get(job.id).status == "failed"
    assert jobs.get(job.id).error_code == "worker_interrupted"


def test_second_worker_cannot_recover_active_work(tmp_path):
    import fcntl

    from backend.app.services.jobs import JobStore, WorkerBusy, run_once

    jobs = JobStore(tmp_path)
    job = jobs.enqueue(seed(tmp_path))
    with (tmp_path / "jobs-worker.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(WorkerBusy):
            run_once(jobs)
    assert jobs.get(job.id).status == "queued"


def test_job_list_detail_and_read_only_api(tmp_path):
    from backend.app.services.jobs import JobStore

    jobs = JobStore(tmp_path)
    job = jobs.enqueue(seed(tmp_path))
    client = TestClient(create_app(tmp_path))
    page = client.get("/api/v1/jobs?status=queued&limit=1").json()
    assert page["items"][0]["id"] == job.id and page["total"] == 1
    assert client.get(f"/api/v1/jobs/{job.id}").json()["kind"] == "verify_snapshot"
    assert client.get("/api/v1/jobs/missing").status_code == 404
    assert client.get("/api/v1/jobs?status=nonsense").status_code == 422
    assert client.post("/api/v1/jobs").status_code == 405
    assert client.post(f"/api/v1/jobs/{job.id}/cancel").status_code == 404


def test_retry_rejects_active_job_with_different_lineage(tmp_path):
    from backend.app.services.jobs import JobStore

    jobs = JobStore(tmp_path)
    original = jobs.enqueue(seed(tmp_path))
    jobs.cancel(original.id)
    other = jobs.enqueue(original.snapshot_id)
    with pytest.raises(ValueError, match="active"):
        jobs.retry(original.id)
    assert jobs.get(other.id).retry_of is None


def test_cancellation_wins_when_verification_raises(tmp_path, monkeypatch):
    from backend.app.services import jobs as module

    jobs = module.JobStore(tmp_path)
    job = jobs.enqueue(seed(tmp_path))

    def fail(root, snapshot):
        jobs.cancel(job.id)
        raise ValueError("private path must not escape")

    monkeypatch.setattr(module, "verify_snapshot", fail)
    module.run_once(jobs)
    result = jobs.get(job.id)
    assert result.status == "cancelled" and result.error_code is None


def test_cli_can_queue_corrupt_current_snapshot_for_durable_failure(tmp_path):
    import json
    import subprocess
    import sys

    snapshot = seed(tmp_path)
    (tmp_path / "snapshots" / snapshot / "observations.parquet").write_text("broken")
    run = subprocess.run(
        [sys.executable, "-m", "scripts.jobs", "--data-dir", str(tmp_path), "enqueue-verify"],
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stderr
    from backend.app.services.jobs import JobStore, run_once

    jobs = JobStore(tmp_path)
    queued = json.loads(run.stdout)
    run_once(jobs)
    assert jobs.get(queued["id"]).status == "failed"


def test_corrupt_queue_does_not_break_market_api(tmp_path):
    seed(tmp_path)
    (tmp_path / "jobs.sqlite").write_text("broken")
    client = TestClient(create_app(tmp_path), raise_server_exceptions=False)
    assert client.get("/api/v1/markets/county:06037/profile").status_code == 200
    response = client.get("/api/v1/jobs")
    assert response.status_code == 503 and response.json()["error"]["code"] == "storage_unavailable"


def test_read_only_jobs_handles_no_queue_table_and_rejects_huge_offset(tmp_path):
    seed(tmp_path)  # Ingestion DB contains runs but no queue table yet.
    client = TestClient(create_app(tmp_path), raise_server_exceptions=False)
    assert client.get("/api/v1/jobs").json()["items"] == []
    assert client.get("/api/v1/jobs?offset=9223372036854775808").status_code == 422


def test_job_connections_close_without_garbage_collection(tmp_path):
    import gc

    from backend.app.services.jobs import JobStore

    jobs = JobStore(tmp_path)
    jobs.enqueue(seed(tmp_path))
    gc.collect()
    gc.disable()
    try:
        before = len(list(Path("/proc/self/fd").iterdir()))
        for _ in range(20):
            jobs.page()
        after = len(list(Path("/proc/self/fd").iterdir()))
        assert after <= before + 1
    finally:
        gc.enable()
        gc.collect()


@pytest.mark.parametrize("tamper", ["manifest", "raw"])
def test_verification_rejects_identity_or_raw_tampering(tmp_path, tamper):
    import json

    from backend.app.services.jobs import JobStore, run_once

    snapshot = seed(tmp_path)
    jobs = JobStore(tmp_path)
    job = jobs.enqueue(snapshot)
    manifest_path = tmp_path / "snapshots" / snapshot / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if tamper == "manifest":
        manifest["synthetic"] = False
        manifest_path.write_text(json.dumps(manifest))
    else:
        (tmp_path / manifest["artifact_path"]).write_text("tampered")
    run_once(jobs)
    assert jobs.get(job.id).status == "failed"
