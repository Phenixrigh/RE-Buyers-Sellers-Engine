# Offline foundation implementation plan

Goal: strengthen the existing foundation without Census/HMDA/IRS access. User authorized continuing non-data-dependent work and preserving reports; existing permission to push all authored WIP remains active.

Use the existing build/foundation checkout. WORK_LOG.md is the permanent execution ledger. This extends Tasks 2, 6, 7 and 11 of the baseline plan; it does not complete source feasibility or the product MVP.

1. Data/API contracts: one metric catalog; enforce unit, missingness, geography and period invariants. Add response models and uniform sanitized errors; snapshot-preserving pagination/search. Tests must reject malformed observations and prove filtering/pagination/response schemas. Export deterministic OpenAPI and generate frontend types; CI detects drift.
2. Application structure: extract service types/client, metric cards, comparison and provenance components from App. Keep existing behavior and synthetic labels. Add test coverage for paginated geography loads preserving snapshot and failed requests; retain browser journey.
3. Durable job management: local CLI enqueues immutable snapshot verification jobs, worker records progress/results, queued/running cancellation, explicit retry and abandoned-job recovery. Use SQLite transactions and a single worker file lock. First job is read-only snapshot verification; never expose an unauthenticated HTTP write endpoint. Read-only job list/detail endpoints and UI activity panel make results visible. Test transitions, restart recovery, duplicate workers, cancellation and failures with real temporary databases.
4. Verify, independent review, reports and push. Run backend/UI/build/type-generation checks and browser journey; document limitations and reproducible commands in docs/reports/2026-11-30-offline-foundations.md. Push all source, tests, generated contracts and reports; omit secrets/dependencies/local runtime files.

Rulings: jobs initially verify retained snapshots, not network downloads; this exercises durable execution without a network dependency. Job control is CLI-only, so admin-token HTTP mutations are deferred. Cancellation is cooperative at verification checkpoints, not arbitrary thread termination. Store terminal retry attempts as separate jobs linked to the original. No claim of multi-machine or Windows-native worker support.
