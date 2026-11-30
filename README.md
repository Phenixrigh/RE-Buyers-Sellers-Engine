# RE-Buyers-Sellers-Engine

A local application for aggregate residential real estate demographic research using free public data.

**Status: working foundation, not a completed MVP.** The WIP branch is `build/foundation`. It contains an ACS county ingestion adapter, immutable snapshots, a read-only API, and a React research interface. Live source access has not been validated: this cloud instance blocks the Census, HMDA and IRS destinations. The optional demo uses explicitly synthetic values.

## Run locally

Prerequisites: Python 3.12, [uv](https://docs.astral.sh/uv/), Node.js 24 and npm, on Linux/macOS (the writer lock uses `fcntl`). Windows users can use WSL. No paid service or API key is needed for the synthetic demo.

```bash
bash scripts/setup.sh
# Explicitly opt into synthetic data; this is not real-market information:
.venv/bin/python -m scripts.ingest --demo
bash scripts/dev.sh
```

Open the local Vite address printed by the startup command (port 5173). API port: 8000; OpenAPI docs: `/docs`. Both processes bind to loopback. Ctrl+C stops the development servers. The UI supports county selection, population/household/housing-unit cards, margins of error, up-to-three-market comparison, provenance and CSV export.

To try a real ACS download when official source access is available:

```bash
.venv/bin/python -m scripts.ingest --year 2023 --state 06
```

`--state` is a two-digit state FIPS. This command has not succeeded in the current cloud environment; see the [source inventory](docs/research/source-inventory.md). The adapter currently requests all counties in one state for one five-year release. Unknown publication dates and boundary vintages are labeled unverified. Do not treat this preview as validated market research.

## Storage and consistency

`RE_DATA_DIR` selects storage (default `data/`); ingestion also accepts `--data-dir`. Raw files, processed snapshots and SQLite run logs stay local. Imports preserve old snapshots but replace the active scope/release rather than merging history. Failed schema/integrity checks leave the active snapshot unchanged. One local worker holds the writer lock.

The interface pins a snapshot across profile, comparison and export so an intervening import cannot change the values being exported. Reload the page to see a newly imported snapshot. API profile/comparison/export accept `snapshot_id`, `year` and `available_as_of`; unknown publication dates are excluded by a historical cutoff. A corrupt snapshot makes data endpoints return 503 and health report `data_ready: false`.

Ingestion schema v2 supersedes the first WIP snapshot format. If retained v1 snapshots lack processed checksums, re-run ingestion to produce a v2 snapshot. Do not edit immutable source files to repair corruption. Preserve the affected data directory for investigation and ingest into a fresh directory if necessary.

## Validate

```bash
bash scripts/validate.sh
# Install a Playwright browser once on your local machine:
cd frontend
npx playwright install chromium
cd ..
npm --prefix frontend run test:e2e
```

On this cloud machine, use the existing Chromium instead of a browser download:

```bash
PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:e2e
```

The browser test starts isolated API/UI processes and uses synthetic data in a fresh `/tmp/re-engine-e2e-*` directory; stop other servers on ports 8000/5173 first. Unit/integration tests use temporary directories and require no live data access. CI runs tests, type checking, production build and the browser journey; remote CI execution is distinct from local validation.

## Offline foundation tools

The API now publishes a metric catalog at `/api/v1/metrics` and typed responses/errors. Geography pagination can be pinned with `snapshot_id`; search uses `q`. Committed OpenAPI and generated frontend types are checked for drift during validation.

Verification jobs check retained snapshot identity and file hashes, not source accuracy. Job control is local CLI only; the browser's Job activity panel and `GET /api/v1/jobs` are read-only.

```bash
.venv/bin/python -m scripts.jobs enqueue-verify
.venv/bin/python -m scripts.jobs work
.venv/bin/python -m scripts.jobs list
# Optional continuous worker:
.venv/bin/python -m scripts.jobs work --watch
# Cancel or explicitly retry an existing attempt:
.venv/bin/python -m scripts.jobs cancel JOB_ID
.venv/bin/python -m scripts.jobs retry JOB_ID
```

See the [offline foundation report](docs/reports/2026-11-30-offline-foundations.md) for lifecycle details, validation evidence and limitations. The worker is started separately from the development API/UI.

## Project records

- [Implementation record](WORK_LOG.md) — completed work, verification, decisions, failures and remaining work.
- [Original PRD](docs/prd/Real_Estate_Demographic_Intelligence_PRD.md) — preserved baseline.
- [Baseline review](docs/reviews/2026-11-30-baseline-review.md) — feasibility, scope and architecture analysis.
- [Work plan](docs/superpowers/plans/2026-11-30-demographic-intelligence.md) — milestones and acceptance criteria.
- [Source inventory](docs/research/source-inventory.md) — source status and evidence.

Not yet implemented: live-source reconciliation, multi-release warehouse assembly, metro crosswalks/maps, buyer and homeowner mobility profiles, HMDA/IRS ingestion, forecasts, indices, segmentation, reports or scenarios. The platform is for aggregate research, not individual seller targeting, lending eligibility or underwriting.

All authored source, tests, fixtures, dependency lockfiles and documentation are version-controlled. Credentials, installed dependencies, downloaded data and generated builds are ignored and reproduced locally.
