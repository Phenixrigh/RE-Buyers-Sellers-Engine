"""Local queue controls. No job control is exposed over HTTP."""

import argparse
import os
import time
from pathlib import Path

from backend.app.services.jobs import JobStore, WorkerBusy, run_once
from backend.app.services.store import read_current_snapshot_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.getenv("RE_DATA_DIR", "data")))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("enqueue-verify")
    commands.add_parser("list")
    for name in ["cancel", "retry"]:
        commands.add_parser(name).add_argument("job_id")
    worker = commands.add_parser("work")
    worker.add_argument("--watch", action="store_true")
    args = parser.parse_args()
    jobs = JobStore(args.data_dir)
    try:
        if args.command == "enqueue-verify":
            snapshot = read_current_snapshot_id(args.data_dir)
            if snapshot is None:
                parser.error("No active snapshot; ingest data first")
            print(jobs.enqueue(snapshot).model_dump_json(indent=2))
        elif args.command == "list":
            from backend.app.schemas.jobs import JobPage

            print(JobPage.model_validate(jobs.page()).model_dump_json(indent=2))
        elif args.command in ("cancel", "retry"):
            print(getattr(jobs, args.command)(args.job_id).model_dump_json(indent=2))
        else:
            while True:
                processed = run_once(jobs)
                if not args.watch:
                    print("Processed one job" if processed else "No queued jobs")
                    break
                if not processed:
                    time.sleep(1)
    except (KeyError, ValueError, WorkerBusy) as exc:
        parser.exit(1, f"{type(exc).__name__}: job operation could not complete.\n")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
