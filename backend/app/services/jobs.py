"""Durable local verification queue. CLI writes; HTTP only observes.

A single OS lock protects recovery and execution. SQLite transactions serialize
queue changes with cancellation. Verification has no publication side effects.
"""

import fcntl
import re
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from backend.app.schemas.jobs import Job, JobStatus
from backend.app.services.integrity import StorageError, verify_snapshot


def now() -> str:
    return datetime.now(UTC).isoformat()


class WorkerBusy(RuntimeError):
    pass


class JobStore:
    def __init__(self, root: Path):
        self.root = root

    @contextmanager
    def connect(self, *, write=True):
        db = None
        try:
            if write:
                self.root.mkdir(parents=True, exist_ok=True)
                db = sqlite3.connect(self.root / "jobs.sqlite", timeout=10)
            else:
                uri = (self.root / "jobs.sqlite").resolve().as_uri() + "?mode=ro"
                db = sqlite3.connect(uri, uri=True, timeout=10)
            db.row_factory = sqlite3.Row
            if write:
                db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY, kind TEXT NOT NULL, snapshot_id TEXT NOT NULL,
                    status TEXT NOT NULL, progress INTEGER NOT NULL DEFAULT 0,
                    cancel_requested INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL,
                    started_at TEXT, finished_at TEXT, result_snapshot_id TEXT,
                    error_code TEXT, retry_of TEXT)""")
                db.execute("CREATE INDEX IF NOT EXISTS jobs_status ON jobs(status, created_at)")
            with db:
                yield db
        except (sqlite3.Error, OSError) as exc:
            raise StorageError("Job storage is unavailable") from exc
        finally:
            if db is not None:
                db.close()

    @staticmethod
    def has_table(db):
        return (
            db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='jobs'").fetchone()
            is not None
        )

    def get(self, job_id: str) -> Job:
        if not (self.root / "jobs.sqlite").exists():
            raise KeyError(job_id)
        with self.connect(write=False) as db:
            row = (
                db.execute("SELECT * FROM jobs WHERE id=?", [job_id]).fetchone()
                if self.has_table(db)
                else None
            )
        if row is None:
            raise KeyError(job_id)
        return Job.model_validate(dict(row))

    def enqueue(self, snapshot_id: str, retry_of: str | None = None) -> Job:
        if not re.fullmatch("[a-f0-9]{64}", snapshot_id):
            raise ValueError("Invalid snapshot ID")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            active = db.execute(
                "SELECT id, retry_of FROM jobs WHERE snapshot_id=? AND status IN ('queued','running')",
                [snapshot_id],
            ).fetchone()
            if active:
                if retry_of is not None and active["retry_of"] != retry_of:
                    raise ValueError("An active job has different retry lineage")
                return self.get(active["id"])
            job_id = uuid.uuid4().hex
            db.execute(
                "INSERT INTO jobs(id,kind,snapshot_id,status,created_at,retry_of) VALUES (?,?,?,?,?,?)",
                [job_id, "verify_snapshot", snapshot_id, "queued", now(), retry_of],
            )
        return self.get(job_id)

    def cancel(self, job_id: str) -> Job:
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT status FROM jobs WHERE id=?", [job_id]).fetchone()
            if row is None:
                raise KeyError(job_id)
            if row["status"] == "queued":
                db.execute(
                    "UPDATE jobs SET status='cancelled',cancel_requested=1,finished_at=? WHERE id=?",
                    [now(), job_id],
                )
            elif row["status"] == "running":
                db.execute("UPDATE jobs SET cancel_requested=1 WHERE id=?", [job_id])
        return self.get(job_id)

    def retry(self, job_id: str) -> Job:
        job = self.get(job_id)
        if job.status not in ("failed", "cancelled"):
            raise ValueError("Only failed or cancelled jobs can be retried")
        return self.enqueue(job.snapshot_id, retry_of=job.id)

    def page(self, status: JobStatus | None = None, limit: int = 50, offset: int = 0):
        clause, args = (" WHERE status=?", [status]) if status else ("", [])
        total, rows = 0, []
        if (self.root / "jobs.sqlite").exists():
            with self.connect(write=False) as db:
                db.execute("BEGIN")
                if self.has_table(db):
                    total = db.execute("SELECT COUNT(*) FROM jobs" + clause, args).fetchone()[0]
                    rows = db.execute(
                        "SELECT * FROM jobs"
                        + clause
                        + " ORDER BY created_at DESC, id LIMIT ? OFFSET ?",
                        [*args, limit, offset],
                    ).fetchall()
        return {
            "items": [Job.model_validate(dict(row)) for row in rows],
            "total": total,
            "limit": limit,
            "offset": offset,
            "next_offset": offset + limit if offset + limit < total else None,
        }


def run_once(jobs: JobStore) -> bool:
    jobs.root.mkdir(parents=True, exist_ok=True)
    with (jobs.root / "jobs-worker.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise WorkerBusy("Another verification worker is active") from exc
        # The OS released any dead worker's lock. Never recover before acquiring it.
        with jobs.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                """UPDATE jobs SET status=CASE WHEN cancel_requested=1 THEN 'cancelled' ELSE 'failed' END,
                       error_code='worker_interrupted',finished_at=? WHERE status='running'""",
                [now()],
            )
            row = db.execute(
                "SELECT * FROM jobs WHERE status='queued' ORDER BY created_at,id LIMIT 1"
            ).fetchone()
            if row is None:
                return False
            job = Job.model_validate(dict(row))
            db.execute(
                "UPDATE jobs SET status='running',started_at=?,progress=10 WHERE id=?",
                [now(), job.id],
            )
        outcome = "succeeded"
        try:
            if not jobs.get(job.id).cancel_requested:
                verify_snapshot(jobs.root, job.snapshot_id)
        except Exception:
            outcome = "failed"
        # Serialize terminal outcome against cancellation, including verifier failures.
        with jobs.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            cancelled = db.execute(
                "SELECT cancel_requested FROM jobs WHERE id=?", [job.id]
            ).fetchone()[0]
            if cancelled:
                outcome = "cancelled"
            db.execute(
                """UPDATE jobs SET status=?, progress=?, result_snapshot_id=?, error_code=?, finished_at=? WHERE id=?""",
                [
                    outcome,
                    100 if outcome == "succeeded" else 10,
                    job.snapshot_id if outcome == "succeeded" else None,
                    "verification_failed" if outcome == "failed" else None,
                    now(),
                    job.id,
                ],
            )
        return True
