# Implementation record

Plan: `docs/superpowers/plans/2026-11-30-demographic-intelligence.md`.
Baseline: `docs/prd/Real_Estate_Demographic_Intelligence_PRD.md`.
This permanent, version-controlled log records work, evidence, decisions and unfinished scope. Git history supplies exact revisions. Do not remove the log when a stage finishes.

## 2026-11-30 — Start implementation

- User authorized building and pushing all project work, including unfinished work.
- Preserved original PRD; started `build/foundation` from `fdbc241` so main remains the documented baseline while implementation is WIP.
- Existing checkout is already isolated; no additional worktree created.
- Inspected plan interfaces: ingestion produces releases/observations consumed by storage and API; API contracts feed UI. Geography must include type and vintage; nulls and quality metadata must survive every layer.
- Ruling: deliver and push incremental, explicitly WIP milestones — full 11-task plan spans a product and is not represented as completed by a scaffold. Cost: remaining features still require implementation.
- Ruling: use this tracked file as execution ledger rather than disposable skill scratch — user explicitly requests a permanent separate record.
- Ruling: first pipeline supports ACS five-year county aggregates only; use typed keys now and defer crosswalks/metro maps until source coverage is verified. Cost: initial slice is narrower than M1, not a completed M1.
- Source probes: ACS API, HMDA home, IRS migration page all failed at the proxy with CONNECT 403 (curl exit 56); no successful source retrieval or licensing validation is claimed.
- Saved additive network domain requirements in the environment draft; saving does not apply runtime policy. Continue independent development with synthetic fixtures, visibly labeled throughout.
- Security/storage scope: push every authored source, fixture, configuration, lockfile and document. Ignore credentials, installed dependencies, generated build outputs and downloaded databases; these are reproducible local artifacts, not source code.
- Task 1: in progress, live-source feasibility blocked by network access. Tasks 2–7: incremental foundation work begins; all later tasks remain pending.

### Foundation checkpoint

- Added Python dependency manifest/lockfile and isolated environment. Initial uv install failed because the default cache is read-only; using `/tmp/re-engine-uv-cache` resolved it. TLS verification remains enabled.
- Added synthetic ACS fixture and 12 test cases. RED: all 12 failed because implementation modules did not exist. GREEN: all 12 passed after implementation; Starlette emits a dependency deprecation warning about its HTTPX test transport.
- Implemented strict county schema, count/MOE parsing, five-year periods, publication-date uncertainty and synthetic labels; immutable raw files, atomic snapshot promotion, single-writer lock, Parquet/DuckDB reads and SQLite run audit.
- Implemented health, geography list, market profile, comparison, source metadata and CSV endpoints. No refresh/admin mutation endpoint is exposed. CSV exports retain missingness, provenance and synthetic labels and escape spreadsheet formulas.
- Ruling: snapshot replacement is currently explicit per imported scope/release; cross-release composition, retries and full job recovery are pending. Older snapshots are retained. Cost: a subsequent import changes visible coverage rather than incrementally merging it.
- Added source inventory documenting all 15 baseline sources and actual access failures. No source feasibility task is marked complete.

### UI, browser and review checkpoint

- Added React/TypeScript interface with county selection, three-metric cards, MOE display, two/three-market comparison, CSV export, quality notes and responsive layout. “Fieldnote” is a provisional interface label, not an owner-approved product name.
- UI tests were added before the component: initial run failed because the component did not exist; three tests then passed (null versus zero, empty database, retry after API error).
- Initial production build failed on an unnecessary CSS data-URL import; the Vite trace identified import resolution as the cause. Removed that import and the production build passed.
- Ran synthetic ingestion twice: both returned the identical snapshot identity, proving repeatability for the fixture.
- First WIP checkpoint committed and pushed as `1f351a5` on `build/foundation`, including all authored source/configuration/tests/lockfiles at that point.
- Added a real-browser journey: market switching, synthetic notice, missing versus zero, comparison, CSV download and 390px viewport overflow. Initial launch failed because Playwright's downloaded browser was absent; reused `/usr/bin/chromium` through the supported executable-path option. Browser journey passed.
- Dependency audit initially found two critical and one moderate findings in the old Vitest dependency tree. Updated Vite to 8.x, Vitest to 5.x and React plugin to 6.x with Node 24; the old dependency graph caused npm peer resolution failure, resolved by regenerating the lockfile from the compatible manifest. No force/legacy-peer bypass used. New npm audit: zero vulnerabilities.
- Independent reviewer examined implementation against the baseline, plan and recorded WIP scope. Seven important findings reproduced; all addressed with regression tests that failed first:
  1. Historical cutoff ignored at API boundary: now typed and applied to profile, comparison and export.
  2. Reimport could promote corrupt retained Parquet: now processed hash and manifest integrity are checked before serving/promotion; current good snapshot survives failure.
  3. UI requests/export could cross snapshots: now all use the geography-list snapshot ID; frontend regression demonstrates stable old values after a new current snapshot.
  4. Live requested state could differ from returned counties: now rejected before promotion.
  5. Arbitrary negative counts were treated as suppression: now only explicit known sentinel codes are accepted, source codes retained, and true null has a distinct reason.
  6. Corrupt pointer/Parquet/manifest broke health: health now reports data not ready and data endpoints return a sanitized 503.
  7. Release year incorrectly implied verified boundary vintage: vintage now explicitly unverified and flagged.
- Minor review findings addressed: unverified terms URL now null, and README now has real installation/ingestion/testing instructions rather than “planning only”.
- RED regression evidence: 8 additional backend cases failed; separate geography-vintage case failed; UI snapshot case failed. GREEN after fixes: 21 backend tests and 4 UI tests pass; production build and lint pass. A dependency-level Starlette TestClient HTTPX deprecation warning remains, with no failed assertions.
- Added setup/dev/validation scripts and GitHub Actions workflow. Workflow is authored; remote CI success is not assumed from local checks.
- Ruling: retain a minimal React/CSS interface without maps/chart/model libraries until their data-backed features exist — avoids unused dependencies. Cost: those features are still pending.
- Ruling: live source verification cannot be completed without applying the saved network domain additions — synthetic demonstrator is not M0/M1 completion, and no real-data conclusions are claimed.

### Verified checkpoint and remaining scope

- Exercised `bash scripts/setup.sh` using frozen Python/npm lockfiles, then `bash scripts/validate.sh`: lint, 21 backend tests, 4 UI tests, TypeScript and production build passed.
- Browser journey passed after review fixes with system Chromium, including download and mobile width. Started the actual `scripts/dev.sh` command and checked API health, the Vite page and the Vite-proxied geography query; all responded successfully with synthetic status.
- Captured and visually inspected `docs/screenshots/foundation.png` against the running fixture-backed UI; screenshot is included in Git as a development record.
- npm audit: zero vulnerabilities after upgrades. Python audit: 26 packages, no known vulnerabilities. pip-audit initially failed on read-only default tool/cache directories; explicit `/tmp` tool/cache directories resolved those environmental failures without disabling verification. A harmless pip-cache warning remained.
- Saved reusable `install_script` and `start_skill` in the environment draft. Network additions saved: api.census.gov, www.census.gov, www2.census.gov, ffiec.cfpb.gov, www.irs.gov. Draft saving neither applies these settings nor publishes; user must review/save settings and publish the environment. Real-data requests remain blocked until then.
- No full plan task or release milestone is claimed complete. Current status: Task 1 partially documented and blocked on live access; Tasks 2/3/4/6/7 have the county/single-release foundation; Task 11 has local scripts/tests and authored CI. Task 5 (HMDA/IRS), Tasks 8–10 (models/expanded coverage/advanced analytics), and full release validation remain pending.
- Next work: apply source access; validate actual ACS variables, geography vintage, publication dates and source totals; complete HMDA/IRS feasibility; add multi-release assembly and county/metro alignment before trends/maps/forecast claims.
- Push policy continues: keep all authored WIP files and this record on GitHub. Source downloads, secrets, installed dependencies and generated build outputs remain excluded. No files are silently treated as production-ready.
