# Source inventory — 2026-11-30

Live data feasibility is incomplete. ACS, HMDA and IRS requests were blocked by the cloud egress proxy (CONNECT 403), before an origin HTTP response. This is an environment restriction, not evidence of source downtime, missing credentials or unavailable data. Other entries are baseline candidates, not verified integrations.

| Source | Intended role | Official destination | Current evidence / implementation |
|---|---|---|---|
| ACS | Population, households, housing/tenure | api.census.gov | County five-year adapter with synthetic fixtures; live blocked |
| HMDA | Mortgage purchase originations | ffiec.cfpb.gov | Read-only homepage probe blocked; adapter pending |
| IRS Migration | County tax-filer flows | www.irs.gov | Migration page probe blocked; adapter pending |
| Decennial Census | Population/housing counts | www.census.gov | Unverified, later |
| PUMS | Household survey microdata | www.census.gov | Unverified geography/disclosure suitability |
| AHS | Housing/mobility survey | www.census.gov | Unverified coverage |
| CPS | Household/mobility survey | www.census.gov | Unverified coverage |
| FRED / ALFRED | Economy / historical vintages | fred.stlouisfed.org / alfred.stlouisfed.org | Unverified access/key needs |
| BLS | Employment/wages | www.bls.gov | Unverified, next economic adapter candidate |
| FHFA | House price index | www.fhfa.gov | Unverified, next price adapter candidate |
| HUD | Rent/affordability | www.huduser.gov | Unverified |
| BEA | Income/economic growth | www.bea.gov | Unverified |
| Building Permits | Residential construction | www.census.gov | Unverified |
| Population Estimates | Annual population | www.census.gov | Unverified |
| TIGER/Line | Boundaries | www2.census.gov | Unverified; maps pending |

## Initial adapter contract

- Dataset: ACS five-year detailed tables, one state and all its counties per request. Candidate variables: `B01003_001E/M` population, `B11001_001E/M` households, `B25001_001E/M` housing units. Meanings/units follow the baseline table selection but require current official metadata confirmation before real-data acceptance.
- Initial development fixture: synthetic counts with example names and geographic identifiers 06037/06065. No real county values are claimed. The fixture tests format and semantics; it does not prove current API compatibility.
- Period: five-year window ending in selected year; never displayed as a one-year observation. Adjacent windows overlap.
- Negative count/MOE sentinel codes and nulls become unavailable, not zero. Source-special-value reason and MOE availability travel with observations. More precise sentinel interpretation awaits official metadata validation.
- Publication date is deliberately unknown. Unknown publication dates are excluded from as-of historical queries; forecasts cannot use this dataset as verified vintage history yet.
- Licensing, current geographic vintage, schema metadata, actual file size, sampling reliability thresholds, quotas and source reconciliation remain unverified. No individual-level data is retained by this adapter.
- Snapshots currently contain one release/scope. Importing a different release changes the active view; old snapshots/raw data remain on disk. Incremental multi-release warehouse assembly is pending.

## Go/no-go

GO for fixture-backed engineering and a visibly synthetic local demonstrator. NO-GO for real-market conclusions, nationwide coverage, maps, buyers/sellers, mobility, migration, indices and forecasts until their data and methods are validated.
