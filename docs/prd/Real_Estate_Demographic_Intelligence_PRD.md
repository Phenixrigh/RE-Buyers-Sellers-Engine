# Real Estate Buyer & Seller Demographic Intelligence Engine

## Product Requirements Document (PRD)

**Version:** 1.0  
**Product type:** Quantitative intelligence and predictive analytics platform  
**Industry:** Residential real estate  
**Additional development budget:** $0  
**Deployment:** Standalone local web application  
**Internal company data:** None  
**Paid APIs or datasets:** None

## 1. Executive summary

A quantitative intelligence platform integrating public demographic, economic, mortgage, migration and housing datasets to analyze the people and households driving residential real estate activity. The system applies statistical analysis, machine learning and geospatial modeling to identify changing buyer characteristics, homeowner mobility, household formation and regional housing demand. Interactive maps, historical profiles, forecasts, comparisons and automated reports support strategic research. The platform operates independently of existing company infrastructure and exposes a documented API.

## 2. Problem statement

Existing property valuation, underwriting, acquisition and transaction tools do not necessarily explain the demographic forces behind housing activity. Population growth may not translate into household formation; rising prices may not be supported by incomes; migration and mortgage lock-in may alter housing demand and supply. Relevant public datasets use inconsistent geographic identifiers, reporting periods and definitions. The proposed solution consolidates these sources into reproducible aggregate intelligence, rather than identifying or targeting individuals.

## 3. Product vision and objectives

Answer who is driving housing activity, where changes are occurring and what may happen next. Objectives: data consolidation, demographic intelligence, predictive analytics, geographic analysis, decision support, automation, explainability and zero paid dependencies. Non-objectives: underwriting, CRM, individual seller leads or propensity scores, property appraisals, lending eligibility, protected-class targeting and proprietary data access.

## 4. Target users and scenarios

| User | Use case |
|---|---|
| Investment firms | Long-term housing demand research |
| Wholesalers | Aggregate turnover and activity |
| Developers and construction firms | Household formation and housing needs |
| Strategy teams | Geographic expansion research |
| Quantitative analysts and researchers | Statistical modeling and validation |

Example workflows: identify markets with rising purchase originations and household formation; examine future aggregate mobility using tenure and migration; compare three metropolitan areas on affordability, purchasing activity and forecasts.

## 5. System scope

```mermaid
flowchart TD
 A[Public data sources] --> B[Data ingestion and validation]
 B --> C[Buyer intelligence]
 B --> D[Homeowner mobility]
 B --> E[Migration and household formation]
 B --> F[Market segmentation]
 C --> G[Predictive intelligence]
 D --> G
 E --> G
 F --> G
 G --> H[Dashboard, reports and REST API]
```

## 6. Public data infrastructure

### Sources

| Source | Information | Official access |
|---|---|---|
| ACS | Population, income, households, tenure | https://www.census.gov/programs-surveys/acs |
| Decennial Census | Population and housing counts | https://www.census.gov/data/developers.html |
| Census PUMS | Anonymized household survey records | Census API |
| HMDA | Mortgage applications and originations | https://ffiec.cfpb.gov/ |
| AHS | Housing characteristics and mobility | https://www.census.gov/programs-surveys/ahs.html |
| CPS | Household formation and mobility | Census |
| IRS Migration | County and state migration | https://www.irs.gov/statistics/soi-tax-stats-migration-data |
| FRED / ALFRED | Economic indicators and historical vintages | https://fred.stlouisfed.org/ ; https://alfred.stlouisfed.org/ |
| BLS | Employment and wages | https://www.bls.gov/developers/ |
| FHFA | House Price Index | https://www.fhfa.gov/data/hpi |
| HUD | Rents and affordability | https://www.huduser.gov/portal/datasets/set.html |
| BEA | Regional income and growth | https://www.bea.gov/data |
| Building Permits Survey | Residential construction | Census |
| Population Estimates | Annual population changes | Census |
| TIGER/Line | Geographic boundaries | https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html |

Verify access, variables, coverage, licensing and publication dates before implementation. Support REST, CSV, ZIP, JSON, Parquet and shapefiles.

| ID | Requirement | Priority |
|---|---|---|
| DATA-001 | Retrieve public datasets | P0 |
| DATA-002 | Preserve immutable raw files | P0 |
| DATA-003 | Standardize formats | P0 |
| DATA-004 | Validate schemas and types | P0 |
| DATA-005 | Detect missing and duplicate records | P0 |
| DATA-006 | Version historical releases | P0 |
| DATA-007 | Record source and publication dates | P0 |
| DATA-008 | Normalize geography | P0 |
| DATA-009 | Incremental updates | P1 |
| DATA-010 | Detect schema changes | P1 |
| DATA-011 | Retry failed downloads | P1 |
| DATA-012 | Data quality reports | P1 |
| DATA-013 | Reproducible ingestion logs | P0 |

P0 = initial release; P1 = subsequent important feature; P2 = future enhancement. Primary geographies: nation, state, metro and county (P0); tract and place (P1); ZCTA and block group (P2). ZIP codes and ZCTAs are not interchangeable. Pipeline: extract → validate → transform → integrate → store → generate features → serve. Account for margins of error, revisions, boundary changes, inflation and survey versus transaction definitions. Never silently replace missing data with zero.

## 7. Buyer intelligence

Analyze age distributions, household composition, reported income, loan amount, debt-to-income categories, occupancy, tenure, migration, loan type, purpose, rates, employment, affordability and purchase originations where available. HMDA covers reported mortgage activity, not all buyers or cash purchases.

Profiles display median reported applicant income, median originated loan, annual purchase origination growth, owner-occupied share, age distributions and historical originations. Indicators: origination growth, household formation, income growth, affordability, migration, mortgage payment burden, buyer activity and momentum.

Buyer Demand Index: `BDI(g,t) = sum(w_i * normalized_indicator_i(g,t))`.

| Initial feature | Weight |
|---|---:|
| Purchase origination growth | 30% |
| Household formation | 20% |
| Net migration | 15% |
| Income growth | 15% |
| Affordability | 10% |
| Employment growth | 10% |

Weights are unvalidated research assumptions. Protected characteristics must not determine housing access or targeting.

| ID | Requirement | Priority |
|---|---|---|
| BUY-001 | Geographic buyer profiles | P0 |
| BUY-002 | Purchase originations | P0 |
| BUY-003 | Historical trends | P0 |
| BUY-004 | Affordability indicators | P0 |
| BUY-005 | Market comparisons | P0 |
| BUY-006 | Demand index | P1 |
| BUY-007 | Significant change detection | P1 |
| BUY-008 | Purchase activity forecasts | P1 |
| BUY-009 | Economic sensitivity | P1 |
| BUY-010 | Report exports | P1 |

## 8. Seller and housing turnover intelligence

No consistent free nationwide transaction-linked seller demographic dataset has been established. Distinguish direct observations, survey estimates, derived indicators, forecasts and unavailable data. Analyze homeownership, occupancy tenure, residential mobility, outbound migration, household composition, housing stock age, vacancies, mortgage rates, appreciation and household formation/dissolution. Occupancy tenure is not necessarily ownership duration.

Develop a Housing Turnover Potential Index only if suitable observed turnover labels exist; otherwise call it a Housing Mobility Index. Do not infer individual seller motivations or predict individual sales.

| ID | Requirement | Priority |
|---|---|---|
| SEL-001 | Homeowner trends | P0 |
| SEL-002 | Tenure distributions | P0 |
| SEL-003 | Residential mobility | P0 |
| SEL-004 | Historical turnover indicators | P0 |
| SEL-005 | Mobility index | P1 |
| SEL-006 | Mortgage lock-in analysis | P1 |
| SEL-007 | Aggregate mobility forecasts | P1 |
| SEL-008 | Observed versus inferred labels | P0 |
| SEL-009 | Supply trend reports | P1 |

## 9. Migration and household formation

Analyze inbound, outbound, net, domestic and international migration where available, and migration-related income changes. Net migration = inflows − outflows; net migration rate = net migration / population × 100. Compare household counts, household size, tenure and housing unit growth. Housing demand pressure = household growth rate − housing unit growth rate; positive values do not independently establish a shortage.

| ID | Requirement | Priority |
|---|---|---|
| MIG-001 | Inbound/outbound migration | P0 |
| MIG-002 | Net migration rates | P0 |
| MIG-003 | Origin-destination visualization | P1 |
| MIG-004 | Household formation trends | P0 |
| MIG-005 | Household versus unit growth | P0 |
| MIG-006 | Migration income changes | P1 |
| MIG-007 | Household forecasts | P1 |
| MIG-008 | Migration pattern changes | P1 |

## 10. Demographic segmentation

Discover interpretable market clusters using K-Means, Gaussian Mixtures, hierarchical clustering or HDBSCAN; use PCA and UMAP for dimensionality reduction and visualization. Candidate segments: emerging demand, affordability-constrained, high mobility, established homeowners, supply-constrained growth, migration-driven and economically weakening markets. Evaluate silhouette, Davies-Bouldin, stability, historical consistency and interpretability. Do not use protected characteristics for housing access or acquisition targeting.

## 11. Predictive intelligence

| Target | Horizon | Priority |
|---|---|---|
| Household and population growth | 1–5 years | P0 |
| Purchase mortgage origination growth | 1–2 years | P1 |
| Net migration, affordability, mobility | 1–3 years | P1 |
| Housing demand pressure | 1–5 years | P1 |
| Homeownership | 1–5 years | P2 |
| Housing turnover | 1–3 years | Conditional |

Features: growth rates, lags, momentum, employment, inflation, wages, interest rates, housing stock, prices, affordability, migration, tenure, volatility, relative performance and interactions. Models: historical average, naive forecast, linear regression, Ridge/Lasso, ARIMA/SARIMA, exponential smoothing, Random Forest, gradient boosting, XGBoost, quantile regression and ensembles. Retain complex models only when they outperform simpler baselines.

Forecast interfaces show historical values, projected values and uncertainty intervals. Scenario inputs: mortgage rates, income, population, unemployment, prices, migration and construction. Mortgage payment calculation: `P = L*r*(1+r)^360 / ((1+r)^360-1)` where L is loan principal and r is monthly rate. Payment burden = P / gross monthly income. Excludes taxes, insurance, HOA and mortgage insurance; not a lending decision. Scenario models require empirical validation.

Every forecast includes target, horizon, historical comparison, interval, model version, training period, publication dates, influential features, limitations and baseline comparison. SHAP, permutation importance and coefficients explain model behavior, not causation.

## 12. Validation and backtesting

Use chronological walk-forward testing, publication lags and historical vintages. Evaluate MAE, RMSE, MASE, WAPE, directional accuracy, Spearman correlation, interval coverage, silhouette and cluster stability. Targets: zero known leakage; reproducible runs; all models compared against baselines; target 10% MAE improvement where achievable; geographic and temporal validation; calibrated uncertainty; documented assumptions. Failed models remain experimental or excluded.

## 13. Application requirements

Pages: Overview, Geographic Explorer, Buyer Intelligence, Seller & Turnover, Migration, Segmentation, Predictive Analytics, Market Comparison, Scenario Analysis, Reports, Data & Models, Settings. Dashboard includes market count, household growth, purchase activity, demand momentum, historical charts and rankings. Market profiles show buyer and homeowner metrics. Maps use local Census boundaries with MapLibre or Leaflet, without paid tiles. Layers: household growth, migration, homeownership, affordability, mortgage activity, mobility, housing supply, demand pressure and forecast uncertainty. Support time filters, legends, drill-down and comparisons. Reports include executive summary, profiles, trends, forecasts, uncertainty, sources and methods; export PDF, CSV, JSON, Parquet and HTML. Narratives use deterministic templates.

| ID | Requirement | Priority |
|---|---|---|
| UI-001 | National dashboard | P0 |
| UI-002 | Market search | P0 |
| UI-003 | Historical trends | P0 |
| UI-004 | Interactive maps | P0 |
| UI-005 | Period filters | P0 |
| UI-006 | Market comparison | P0 |
| UI-007 | Buyer profiles | P0 |
| UI-008 | Mobility profiles | P0 |
| UI-009 | Migration and households | P0 |
| UI-010 | Forecasts | P1 |
| UI-011 | Uncertainty | P1 |
| UI-012 | Model explanations | P1 |
| UI-013 | Reports | P1 |
| UI-014 | Scenarios | P1 |
| UI-015 | Source attribution | P0 |
| UI-016 | Quality warnings | P0 |
| UI-017 | Saved configurations | P2 |

## 14. Technical architecture

| Component | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Storage | DuckDB, SQLite, Parquet |
| Processing | Polars, Pandas, NumPy, SciPy, Pandera |
| Models | scikit-learn, XGBoost, Statsmodels, SHAP |
| GIS | GeoPandas, Shapely, MapLibre or Leaflet |
| Charts | Plotly.js |
| HTTP and scheduling | HTTPX, APScheduler |
| Model tracking | Local MLflow or metadata files |
| Tests | Pytest, Vitest, Playwright |
| Reports | ReportLab |
| Version control and deployment | Git, GitHub Free, local processes or open-source containers |

```text
demographic-intelligence/
  backend/app/{api,schemas,services,analytics,forecasting,segmentation,geospatial,reporting}/
  backend/tests/
  frontend/src/{components,pages,charts,maps,hooks,services,types}/
  frontend/tests/
  pipelines/{census,hmda,irs,fred,bls,fhfa,hud,validation}/
  data/{raw,processed,features,geographic,metadata}/
  models/{baselines,buyer_demand,household_growth,migration,segmentation,artifacts}/
  research/{notebooks,experiments,backtesting}/
  configs/
  scripts/
  reports/
  docs/
  requirements.txt
  .env.example
  README.md
```

Frontend → REST backend → analytics, forecasting, geographic and reporting services → DuckDB/Parquet. Automated ETL populates storage from public sources.

## 15. Database design

Core tables: geographies, geographic_crosswalks, data_sources, data_releases, demographics, housing_stock, buyer_activity, homeowner_mobility, migration_flows, economic_indicators, market_features, market_indices, market_segments, model_registry, predictions, model_evaluations, data_quality_logs.

```sql
CREATE TABLE demographic_observations (
 observation_id BIGINT PRIMARY KEY,
 geography_id VARCHAR NOT NULL,
 period_start DATE NOT NULL,
 period_end DATE NOT NULL,
 metric_code VARCHAR NOT NULL,
 metric_value DOUBLE,
 unit VARCHAR NOT NULL,
 margin_of_error DOUBLE,
 source_id VARCHAR NOT NULL,
 release_id VARCHAR NOT NULL,
 published_at DATE,
 retrieved_at TIMESTAMP,
 observation_type VARCHAR,
 quality_flag VARCHAR
);
CREATE TABLE predictions (
 prediction_id BIGINT PRIMARY KEY,
 geography_id VARCHAR NOT NULL,
 model_id VARCHAR NOT NULL,
 target_metric VARCHAR NOT NULL,
 forecast_origin DATE NOT NULL,
 target_period DATE NOT NULL,
 predicted_value DOUBLE,
 lower_bound DOUBLE,
 upper_bound DOUBLE,
 interval_level DOUBLE,
 model_version VARCHAR,
 created_at TIMESTAMP,
 validation_status VARCHAR
);
```

Raw files immutable; processed Parquet partitioned by source, year and geography; DuckDB queries directly. Process large microdata incrementally and serve aggregate tables.

## 16. API specification

All endpoints prefixed `/api/v1`.

| Method | Path | Purpose |
|---|---|---|
| GET | /geographies | Supported markets |
| GET | /markets/{id}/profile | Market profile |
| GET | /markets/{id}/demographics | Demographics |
| GET | /markets/{id}/buyers | Buyer intelligence |
| GET | /markets/{id}/mobility | Mobility |
| GET | /markets/{id}/migration | Migration |
| GET | /markets/{id}/housing | Housing |
| GET | /markets/{id}/forecasts | Predictions |
| GET | /markets/{id}/indices | Scores |
| GET | /markets/{id}/segments | Segments |
| GET | /markets/compare | Comparison |
| GET | /markets/rankings | Rankings |
| GET | /models | Models |
| GET | /models/{id}/evaluation | Validation |
| GET | /sources | Provenance |
| POST | /scenarios | Scenario analysis |
| POST | /reports | Generate report |
| POST | /data/refresh | Authorized refresh |
| GET | /health | Health check |

Example synthetic response:

```json
{"geography":{"id":"40140","name":"Riverside-San Bernardino-Ontario","type":"metro"},"period":"2025","buyer_intelligence":{"purchase_originations":25474,"annual_growth_pct":8.4,"median_reported_income":108400,"median_loan_amount":385000},"demand_index":{"score":68.2,"methodology_version":"1.0","validation_status":"experimental"},"forecast":{"target":"household_growth","horizon_years":3,"predicted_growth_pct":4.8,"lower_bound_pct":2.1,"upper_bound_pct":7.5},"metadata":{"synthetic_example":true,"coverage":"mortgage-financed purchases","sources":["HMDA","ACS"]}}
```

Use FastAPI OpenAPI documentation.

## 17. Non-functional requirements

Performance targets: cached dashboard <2 seconds; standard query <1 second; map <3 seconds; cached forecast <1 second; report <15 seconds; normal memory <4 GB. Incremental processing and configurable training concurrency. Test against available hardware. Cache validated data during outages; handle corrupted files, schema changes and interrupted jobs. Use environment variables, parameterized queries, input validation, dependency scanning, restricted admin endpoints and local-only binding. No personal records, reidentification, individual propensity scores or discriminatory recommendations. Suppress small/unreliable groups; document geographic proxy risks and seek compliance review before housing marketing, lending or eligibility use. Ensure traceability, keyboard navigation, contrast and non-color-dependent legends.

## 18. Roadmap

| Stage | Timeline | Deliverable |
|---|---|---|
| 0. Feasibility | Week 1 | Source inventory, coverage, licensing and feasibility report |
| 1. Infrastructure | Weeks 1–2 | Validated data warehouse |
| 2. Buyer intelligence | Weeks 3–4 | Buyer analytics engine |
| 3. Seller and migration | Weeks 4–5 | Mobility and migration engine |
| 4. Segmentation and prediction | Weeks 6–7 | Baseline models and clusters |
| 5. Validation | Week 8 | Model evaluation report |
| 6. Frontend | Weeks 9–10 | Interactive MVP |
| 7. Integration | Weeks 11–12 | Tested standalone v1.0 |

Estimated 10–12 weeks; smaller MVP possible by reducing geographic coverage, sources and prediction targets.

## 19. MVP checklist

- [ ] ACS, HMDA, IRS migration, economic and housing ingestion
- [ ] Geographic normalization and validated database
- [ ] Buyer and homeowner mobility profiles
- [ ] Household formation and migration trends
- [ ] Market comparisons and historical trends
- [ ] Household growth baseline model
- [ ] Purchase activity baseline where feasible
- [ ] Backtesting, performance documentation and uncertainty
- [ ] Overview dashboard and geographic explorer
- [ ] Market profiles and comparison interface
- [ ] Forecast visualizations and CSV export
- [ ] Documented REST API and local installation instructions

Excluded: advanced neural networks, nationwide tract forecasts, real-time transactions, individual property analysis, enterprise authentication, multi-user cloud and proprietary integration.

## 20. Testing strategy

Unit: calculations and transformations. Integration: pipelines, database and backend. Data: missing values, duplicates, schema. Geography: joins and boundaries. Models: accuracy, leakage and historical performance. Fairness: protected characteristics and proxy risks. API: responses, errors and validation. Frontend: navigation, filters and charts. Performance: latency and memory. Regression and end-to-end: ingestion through reporting. Automate critical calculations and transformations.

## 21. Success metrics

Technical targets: at least six sources, zero paid dependencies, all feasible US metros, 100% source attribution and reproducible experiments, 80% critical pipeline test coverage, 100% documented endpoints, zero unresolved critical security issues. Analytical targets: reliable profiles, baseline improvement where achievable, comparable markets, stable interpretable clusters, out-of-sample validation and transparent uncertainty. Business outcomes: reduced research time and better strategic understanding; actual ROI cannot be established without observing company use.

## 22. Risks and mitigation

| Risk | Severity | Mitigation |
|---|---|---|
| Seller data unavailable | High | Mobility proxies and explicit labels |
| Cash buyers absent from HMDA | High | Label mortgage coverage |
| Weak forecasts | High | Backtesting and baselines |
| Discriminatory applications | High | Aggregate research and proxy review |
| Geographic inconsistency | High | Versioned crosswalks |
| Data leakage | High | Release dates and vintages |
| Limited history | High | Simple and pooled models |
| Sampling uncertainty | Medium-high | Margins of error and suppression |
| API changes | Medium | Cache and bulk download fallback |
| Excessive scope | High | MVP prioritization |
| Large data | Medium | Parquet and incremental processing |
| Correlation mistaken for causation | High | Document limitations |
| Competitor overlap | Medium | Demographic research focus |
| Licensing | Medium | Verify source terms |

## 23. Budget

Public datasets, open-source backend, frontend, database, modeling, GIS, local maps, reporting, testing, GitHub Free, local hosting and no AI APIs: **$0 additional expenditure**. Assumes existing hardware, storage, electricity and internet; excludes labor and future cloud hosting.

## 24. Future development

Demographic market expansion, market regime detection, housing supply-demand forecasting, affordability stress tests, construction demand, long-term population simulation, economic sensitivity, optional local research assistant and enterprise API integration.

## 25. Relevance to 101XVC

| Existing platform | Responsibility |
|---|---|
| 101XDispatch | Investor communication |
| AcqDis | Acquisition/disposition management |
| RecordDesk | Public records |
| Blastio | Marketing automation |
| XVCBRAIN | Property and investment intelligence |
| CapitalForge | Capital and investor management |
| TaxBridge | Tax delinquency processing |
| Underpin | Underwriting |
| CloseQuill | Document generation |
| Proposed platform | Aggregate buyer, homeowner, migration and demographic intelligence |

Potential applications: expansion, demand forecasting, construction and investment research. Exact overlap with XVCBRAIN is unknown without internal capability information.

## 26. Deliverables

Standalone web application; automated data infrastructure; analytical database; buyer, mobility, migration and segmentation engines; validated forecasts; maps; reports; documented REST API; technical and research documentation; model evaluation report; automated test suite; reproducible Git repository.

## 27. Definition of done

A user can install locally, retrieve real public data, select a supported market, examine buyer and homeowner characteristics, analyze historical trends, compare markets, view validated forecasts and export results without paid services, proprietary datasets or internal company access.

## 28. Final project description

A quantitative demographic intelligence platform integrating public demographic, economic, mortgage, migration and housing datasets to analyze the populations and household trends driving residential real estate activity. Statistical analysis, machine learning and geospatial modeling identify changing buyer characteristics, homeowner mobility, household formation and regional housing demand. Interactive visualizations, predictive analytics and automated reporting provide insights into how demographic and socioeconomic changes may influence future real estate markets.

## 29. Recommended starting point

Begin with HMDA, ACS and IRS Migration. Establish source feasibility, geographic alignment and reliable descriptive analytics before building advanced models or frontend features. Add FRED, BLS, FHFA, HUD and additional Census data for economic context. The primary unresolved feasibility issue is direct seller demographic availability. Do not build a model around information that cannot be reliably obtained for free. All illustrative values, weights, timelines and performance targets are proposals, not validated results.
