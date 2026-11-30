# Offline foundations — progress and verification report

Date: 2026-11-30. Branch: `build/foundation`. Starting revision: `8dbd44d`.

## Delivered

### Data and API contracts

The implemented population, household and housing-unit metrics now share a canonical catalog with units, source variables, universes and aggregation caveats. Observations reject unknown metrics, wrong units, negative counts, reversed periods and inconsistent null/reason pairs. The Census adapter consumes the same catalog.

API endpoints declare concrete Pydantic response schemas. Parameter, not-found and storage errors use a sanitized `error.code`/`error.message` envelope. Profiles and CSV validate the same stored observations before returning data. CSV is documented as CSV rather than JSON. Runtime year limits no longer make the generated schema change at New Year.

Geography search and pagination preserve a selected snapshot. The browser loads all returned pages without silently losing markets after the first 500. `/api/v1/metrics` exposes the catalog. `docs/api/openapi.json` and `frontend/src/types/api.generated.ts` are generated artifacts committed with the source. `scripts/check_contracts.sh` detects stale schema or generated types and is part of normal validation/CI.

### Application structure

Extracted the API client, metric card, comparison table, provenance panel and job activity panel from the root component. The client reads structured errors and rejects mixed-snapshot pagination. The existing research workflow and synthetic warnings remain intact.

The job panel displays recent status, coarse progress, result/error code and a manual refresh control. Queue control stays in the local CLI; the browser cannot enqueue or cancel jobs. Generated model aliases now replace hand-maintained observation/profile declarations. Endpoint-specific client typing is still a follow-up item; the root transport has a permissive union and a profile cast.

### Durable local jobs

Added a SQLite verification queue and POSIX single-worker lock. Jobs persist identity, immutable target snapshot, timestamps, progress, terminal result, cancellation request, error code and retry linkage. Duplicate active checks coalesce; retries cannot silently attach to an unrelated active attempt. SQLite connections close deterministically and list count/items come from one read transaction.

The worker acquires its OS lock before recovering abandoned work. Interrupted running jobs become failed (or cancelled if cancellation was requested). Queued cancellation is immediate. Running cancellation is cooperative and takes precedence if requested before terminal state is committed, including a simultaneous verification failure. Explicit retries create separate linked attempts; there is no automatic retry loop.

The first supported job checks retained snapshot integrity: manifest identity binding, raw artifact path/hash, and processed Parquet hash. This does not verify statistical accuracy, source licensing, publication dates, all manifest metadata, or cryptographic authenticity against a malicious actor who can rewrite local files. Corrupt current snapshots can be queued so failure is durable, rather than failing before a job exists.

Read-only `/api/v1/jobs` and `/api/v1/jobs/{id}` expose the queue. Queue reads do not initialize or repair storage. Missing queue tables produce an empty list; unreadable storage yields a sanitized 503 without disabling independent market reads. No HTTP mutation/admin endpoint was added.

## Reproducible commands

From repository root, after `bash scripts/setup.sh`:

```bash
# Explicitly use synthetic demonstration data.
.venv/bin/python -m scripts.ingest --demo
.venv/bin/python -m scripts.jobs enqueue-verify
.venv/bin/python -m scripts.jobs work
.venv/bin/python -m scripts.jobs list

# Optional: process newly queued jobs until interrupted.
.venv/bin/python -m scripts.jobs work --watch

# Use a job ID returned by enqueue/list:
.venv/bin/python -m scripts.jobs cancel JOB_ID
.venv/bin/python -m scripts.jobs retry JOB_ID

# Select a different local data directory before the subcommand:
.venv/bin/python -m scripts.jobs --data-dir /path/to/data list

# After intentionally changing API contracts:
.venv/bin/python -m scripts.export_openapi
npm --prefix frontend run types:generate

bash scripts/validate.sh
PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:e2e
```

Start API/UI with `bash scripts/dev.sh`. The worker is a separate explicitly started process; UI refresh observes it. Progress is 0% queued, 10% verifying, 100% succeeded; cancellation occurs at verification boundaries, not during each hash chunk. Failed/cancelled work must not be interpreted as successful because progress is nonzero.

## Verification evidence

| Check | Result |
|---|---|
| New contract tests before implementation | 8 failed as expected |
| Initial job lifecycle tests before implementation | 7 failed as expected |
| Independent-review regression cases before fixes | 11 failed as expected |
| Final backend suite | 47 passed |
| Frontend component/client suite | 9 passed |
| TypeScript + Vite production build | Passed |
| Ruff lint and schema/type drift checks | Passed |
| Chromium browser journey | Passed against a fresh temporary dataset; includes a newly executed verification job, comparison, CSV download and mobile width |
| CLI enqueue → worker → list | Executed successfully against synthetic data; persisted status changed queued → succeeded, progress 0 → 100 |

The first browser attempt encountered the prior development servers occupying ports 8000/5173. Only the processes started by this assistant were terminated, then the fresh-server journey ran successfully. Each test run now creates a unique temporary data directory so an old success cannot satisfy the job assertion. The process/date test initially patched the date type itself, which also changed FastAPI annotations; it was corrected to patch the runtime year provider and then passed the intended schema-stability and future-year assertions.

The existing Starlette TestClient HTTPX deprecation warning remains; no assertions are skipped to hide it. Remote GitHub Actions execution is not established by local checks.

## Independent review and fixes

Review identified queue lifecycle races, missing identity/raw verification, corrupt-queue startup coupling, SQLite handle retention, oversized offset handling, schema-date instability, incorrect CSV schema, invalid stored-data export and stale browser fixture history. Each important code defect has a focused regression test; the end-to-end test was changed to create fresh data on every run. Review did not find a problem with the order of worker lock acquisition/recovery or server geography pinning.

Minor follow-ups: preserve standard `Allow` headers on the custom 405 error response; strengthen the remaining endpoint-specific frontend transport types and isolate App test job transport rather than falling back to global fetch. Terminal/session shutdown can leave development processes occupying ports; a dedicated lifecycle supervisor remains a future operational improvement. These do not expand the claimed capabilities of this checkpoint.

## Scope and next work

No external dataset access is required for this checkpoint, and no new real-data validation is claimed. Full source feasibility, multi-release storage, metro crosswalks/maps, HMDA/IRS analytics, forecasts, indices and reports generated for end users remain pending. This document is a development report, not an analytical market report.

Next independent foundations: bounded local-file import contracts, source-specific quality rules, a startup/diagnostics supervisor and stronger endpoint-specific client typing. When real data access becomes available, reconcile actual ACS metadata/values and complete HMDA/IRS feasibility before making research claims.
