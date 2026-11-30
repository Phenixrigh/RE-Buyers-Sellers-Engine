# Baseline review: demographic intelligence engine

Date: 2026-11-30. Status: recommendations for review, not approved changes to the PRD.

Baseline: [original PRD v1.0](../prd/Real_Estate_Demographic_Intelligence_PRD.md).

## Evidence and conclusion

The repository had no commits, application code, manifests, tests, or existing implementation when inspected. This is a review of all proposed capabilities and implementation choices in the supplied PRD, not an audit of working software. No source endpoints, licensing terms, model performance, or hardware benchmarks have been independently validated in this review. The PRD is preserved byte-for-byte; its examples and embedded directions are reference material, not authorization to execute downloads, deploy, or build the product.

The concept is coherent for aggregate research. Its strongest elements are explicit provenance, mortgage coverage caveats, mobility rather than invented seller labels, baseline comparisons, and a local-first zero-paid-services design. The largest risk is building a polished product on geography joins and historical data that cannot support the claims. Proceed through evidence gates; do not make an advanced forecast or score a prerequisite for a useful descriptive release.

## Approaches considered

| Approach | Benefit | Cost / limitation | Recommendation |
|---|---|---|---|
| Build the complete PRD in the stated sequence | Broad feature coverage | Delays user feedback; source limitations can invalidate later work; many dependencies | Retain as long-term vision |
| Data-first vertical slice, then expand | Validates geography, provenance, API, and UI together; useful output early | First release covers fewer metrics and markets | Recommended, not yet selected by the owner |
| Notebook research prototype only | Fast statistical exploration | Does not meet standalone web app, API, installation, or accessibility requirements | Use for experiments within the recommended approach |

The first slice should use real ACS household/housing observations for a declared sample of counties and metros, with a profile, time series, comparison, and source metadata. Add HMDA and IRS before calling it the buyer/mobility MVP. A sample-market milestone is not fulfillment of nationwide P0 coverage.

## Review of every PRD area

| PRD sections | Assessment and implementation disposition |
|---|---|
| 1–5: vision, users, scope | Keep aggregate strategic research. Translate scenarios into measurable journeys: select a market, understand changes, compare three markets, export evidence. No CRM, individual leads, underwriting, or property appraisals. |
| 6: infrastructure | Essential foundation. Prioritize release manifests, immutable raw artifacts, schema validation and versioned geography. Inventory all 15 listed sources; implement only sources with a demonstrated need. Add publication-time availability, unit definitions, suppression reasons, and revision lineage. |
| 7: buyers | Feasible subject to HMDA coverage checks. Define purchase/origination/occupancy filters and income/loan units by release. HMDA applicant income is not household income. Counts exclude cash purchases. Weighted demand index is experimental and deferred. |
| 8: sellers | Keep homeowner/mobility profiles. Do not label mobility as observed sales, occupancy tenure as ownership duration, or age as seller intent. Mortgage lock-in needs evidence of outstanding mortgage rates; current origination rates alone do not establish existing-owner lock-in. |
| 9: migration/formation | Keep flows and household versus housing-unit growth. IRS tax returns/exemptions are not the entire population; distinguish tax-filer migration from population migration. Household count changes are a net change, not direct observation of each newly formed household. |
| 10: segmentation | Defer until comparable features exist. Start standardized K-Means plus stability analysis; add alternatives only when they answer a demonstrated issue. Fit transformations within training data, publish versions, and avoid arbitrary authoritative segment labels. |
| 11: prediction/scenarios | Start naive and historical-growth baselines for households and population. Clarify whether targets are levels, annual rates, or cumulative growth. No complex-model promises. Payment arithmetic is independently deliverable; behavioral scenario forecasts need validated relationships. |
| 12: validation | Keep walk-forward testing and historical vintages. Latest revised data is not automatically valid for a historical backtest. If release availability cannot be reconstructed, label retrospective analysis and exclude claims of operational validation. |
| 13: application | Reduce first UI to overview, explorer/profile tabs, comparison, and Data & Models. Add other pages as their capabilities become real. Show unavailable data explicitly; preserve attribution and warnings in exports. |
| 14: architecture | Python/FastAPI plus React/Vite is suitable. Use DuckDB/Parquet for analytics and SQLite for job/configuration metadata with distinct ownership. Start a single writer pipeline and read-only serving snapshots. Avoid installing every optional modeling/GIS package at inception. |
| 15: schema | Example tables need natural uniqueness keys, vintage identity, geography vintage, unit metadata, nullable value reasons, and publication provenance. A single quality flag cannot represent multiple warnings. Prediction rows must identify training-data snapshot, horizon, target definition, interval method and evaluation. |
| 16: API | Keep versioned REST and OpenAPI. Specify response/error contracts, pagination, period/geography validation, coverage, cache versioning and job status. Register fixed compare/rankings routes before dynamic market identifiers. Refresh/report generation should return jobs, not block HTTP for long ETL. |
| 17: nonfunctional | Measure latency and memory on recorded hardware/data sizes with warm/cold cache distinctions. Bind to loopback by default; this product requirement takes precedence over generic cloud preview defaults. Mutation authorization, origin restrictions, and safe paths remain necessary for a local web app. |
| 18–19: roadmap/MVP | Treat 10–12 weeks as an unvalidated estimate. Bring a thin UI/API slice forward. Separate descriptive MVP, forecast-capable MVP, complete P0, and full v1. The MVP checklist contains P1 features; do not silently redefine priorities. |
| 20: testing | Good categories; add interruption/restart, schema drift, stale cache, crosswalk totals, revision leakage, offline startup, and misleading null/zero display cases. Offline fixtures and opt-in live-source tests have different purposes. |
| 21: success | Six-source count is a breadth target, not quality evidence. Define eligible metro denominator and publish omissions. Define critical pipeline coverage modules and line/branch measure before applying 80%. Instrument research-time savings before claiming business impact. |
| 22–23: risk/budget | Keep $0 additional software/data spend, with existing hardware/internet/storage and labor excluded. Free API keys, quotas, redistribution terms, and disk requirements still need verification. Do not make paid map tiles, geocoders, AI APIs, or cloud services hidden requirements. |
| 24: future | Keep regime detection, simulation, local assistant and enterprise integration in a separate backlog. No dependency from MVP onto these features. |
| 25: ecosystem | Standalone operation is appropriate. Existing 101XVC platform responsibilities are supplied context, not verified integration contracts. Investigate XVCBRAIN overlap before integrations; do not assume internal access. |
| 26–29: deliverables/done/start | Convert the definition of done into an end-to-end acceptance journey. ACS/HMDA/IRS first is sound, but validate each source and geographic scope before promising a combined dataset. A descriptive release is an intermediate milestone, not the full PRD definition of done. |

## Decisions and contradictions to resolve

| Issue | Proposed resolution | Consequence |
|---|---|---|
| Household/population forecasts are P0 in §11, forecast UI/uncertainty P1 in §13, and forecast UI appears in the MVP checklist | Forecast-capable MVP includes simple validated forecasts and interval display; descriptive MVP is explicitly earlier | Full P0 completion waits for the P0 prediction targets, including population |
| CSV is in MVP but report exports P1 | Provide source-attributed CSV early; report builder and PDF/HTML later | Useful exports without an early reporting subsystem |
| Six sources versus ACS/HMDA/IRS starting point | First three sources establish the slice; expand to BLS, FHFA, and Population Estimates if feasibility supports their roles | Six-source success target remains a later gate; confirm whether separate Census programs count separately |
| All feasible metros plus national/state/county P0 | Validate representative geographies first, then publish nationwide coverage and explicit exclusions | Do not sum overlapping metros/counties or invent missing metro metrics |
| Seller/turnover branding versus absent labels | Use Homeowner Mobility in UI; retain a documented conditional turnover research track | No unsupported seller prediction |
| Unspecified disclosure/suppression thresholds | Use source suppression rules; approve source-specific reliability policy before public display | No invented universal small-cell threshold |
| No validated index normalization or missing-feature rules | Require versioned definitions, direction, reference population and missingness policy before indices | Do not silently renormalize missing components |
| Local-only deployment versus cloud development | Use cloud workspace for development; ship loopback-bound local processes with no hosted-service dependency | Preview or remote access requires explicit configuration |

## Data feasibility work

For each of ACS, Decennial Census, PUMS, HMDA, AHS, CPS, IRS Migration, FRED/ALFRED, BLS, FHFA, HUD, BEA, Building Permits, Population Estimates and TIGER/Line, record official endpoint/download URL, access method, key requirements, terms, geography, years, cadence, variables/units, suppression/MOE, revisions, publication date availability, byte size and an actual retrieval result. Endpoint support is currently unverified. Do not assume PUMS/AHS/CPS can yield reliable county or metro estimates without appropriate geography and survey methods.

Use Census geography vintages and GEOIDs as strings, with explicit geography type; county and metro identifiers must not collide. Metro membership changes over time. Aggregate numerators and denominators separately for rates; medians cannot generally be aggregated from component medians. Crosswalks are metric-specific transformations, not arbitrary joins. IRS flow endpoints and time periods must align with the selected population denominator before presenting a rate.

ACS 1-year versus 5-year releases, overlapping multiyear windows, and margins of error need separate identities. Unknown publication dates remain unknown. Archived raw downloads preserve future reproducibility but cannot recreate unavailable past vintages. HMDA schemas, categorical values, and amount conventions must be checked for each selected release.

## Recommended implementation details

- Minimal initial stack: Python 3.12, FastAPI/Pydantic, HTTPX, Polars, PyArrow/Parquet, DuckDB, SQLite, Pytest; React/TypeScript/Vite, Leaflet, Plotly.js, Vitest and Playwright. Pin tested versions during implementation; none are installed by this review.
- One local worker owns writes; readers use an atomically promoted validated snapshot. Store download hash, release identity, retrieval time, manifest, run status and validation results. Idempotency is based on release/artifact identity, not only filename.
- Canonical observation contract: geography ID/type/vintage; metric code; period bounds; source and release; value/unit; MOE; publication and retrieval times; observed/survey/derived/forecast classification; quality flags and missing reason. Enforce uniqueness across its natural dimensions.
- Feature and forecast materialization must accept an explicit availability cutoff. Every derived value carries method version and input lineage. Changing cached data invalidates dependent outputs.
- Query only aggregate tables through the API. Large restricted or public-use record-level inputs stay outside Git and public responses; confirm how the PRD's “No personal records” constraint applies to permitted public-use microdata before retaining it. Avoid real microdata fixtures in the repository.
- First maps render locally stored, simplified Census polygons without external tiles. Keyboard-accessible tabular equivalents accompany maps and charts.
- Validate zero-rate mortgage payment as principal/360; reject invalid rates/principal and nonpositive income. Report principal-and-interest burden separately from total housing cost.
- Model promotion requires a published evaluation with chronological folds, baseline comparison, geographic slices, interval coverage and limitations. A 10% MAE improvement is a research target, not a guaranteed release promise. A valid baseline may ship with honest labeling; an unvalidated model may not.

## Open owner decisions

These do not block this documentation deliverable. Resolve them before the dependent implementation milestone:

1. Which initial counties/metros best represent the research audience? Default proposal: a small documented sample with differing sizes and data availability, followed by nationwide supported coverage.
2. What target local hardware, disk budget, and acceptable first-download time define performance acceptance?
3. Does the proposed split into descriptive and forecast-capable MVPs match the first-use objective?
4. Are free API registrations acceptable where bulk downloads are insufficient? Never place key values in chat or Git.
5. Which source-specific reliability/suppression policies and metric definitions will be approved for release?
6. Who will evaluate whether the research workflow is useful, and what existing task/time will be measured?

No production implementation is approved or delivered by this review. The accompanying work plan makes the next evidence-producing tasks concrete.
