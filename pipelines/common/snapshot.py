"""Single-writer snapshots. Failed validation cannot change the current pointer."""

import fcntl
import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
from collections.abc import Callable
from pathlib import Path

import polars as pl

from backend.app.schemas.data import Observation, ReleaseManifest
from backend.app.services.integrity import digest_file, verify_snapshot


def publish(
    root: Path, raw: bytes, manifest: ReleaseManifest, transform: Callable[[], list[Observation]]
) -> str:
    root.mkdir(parents=True, exist_ok=True)
    for directory in ["raw", "snapshots"]:
        (root / directory).mkdir(exist_ok=True)
    with (root / "writer.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with sqlite3.connect(root / "jobs.sqlite") as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, "
                "release_id TEXT, status TEXT, error TEXT)"
            )
            run = db.execute(
                "INSERT INTO runs(release_id,status) VALUES (?,?)", [manifest.release_id, "running"]
            ).lastrowid
            db.commit()
            try:
                artifact = root / manifest.artifact_path
                if artifact.exists():
                    if hashlib.sha256(artifact.read_bytes()).hexdigest() != manifest.sha256:
                        raise ValueError("Immutable raw artifact checksum mismatch")
                else:
                    # Only this worker writes; incomplete files never acquire the final name.
                    with tempfile.NamedTemporaryFile(dir=root / "raw", delete=False) as stream:
                        temporary = Path(stream.name)
                        stream.write(raw)
                        stream.flush()
                        os.fsync(stream.fileno())
                    temporary.replace(artifact)
                observations = transform()
                identity = f"{manifest.sha256}:{manifest.release_id}:{manifest.synthetic}:{manifest.schema_version}"
                snapshot = hashlib.sha256(identity.encode()).hexdigest()
                destination = root / "snapshots" / snapshot
                if not destination.exists():
                    staging = Path(tempfile.mkdtemp(dir=root / "snapshots", prefix=".staging-"))
                    try:
                        frame = pl.from_dicts(
                            [r.model_dump(mode="json") for r in observations],
                            schema_overrides={
                                "value": pl.Float64,
                                "margin_of_error": pl.Float64,
                                "quality_flags": pl.List(pl.String),
                                "published_at": pl.String,
                                "missing_reason": pl.String,
                            },
                        )
                        frame.write_parquet(staging / "observations.parquet")
                        manifest.parquet_sha256 = digest_file(staging / "observations.parquet")
                        (staging / "manifest.json").write_text(manifest.model_dump_json(indent=2))
                        staging.rename(destination)
                    finally:
                        if staging.exists():
                            shutil.rmtree(staging)
                verify_snapshot(root, snapshot)
                pointer = root / "current.tmp"
                pointer.write_text(json.dumps({"snapshot_id": snapshot}))
                pointer.replace(root / "current.json")
                db.execute("UPDATE runs SET status=? WHERE id=?", ["succeeded", run])
            except Exception as exc:
                # Error class only: do not persist request URLs or credentials from exception text.
                db.execute(
                    "UPDATE runs SET status=?, error=? WHERE id=?",
                    ["failed", type(exc).__name__, run],
                )
                db.commit()
                raise
            db.commit()
            return snapshot
