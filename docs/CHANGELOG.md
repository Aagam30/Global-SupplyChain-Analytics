# Changelog

All notable changes to SupplyChainX are documented in this file.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [v1.0.0] — 2026-07-05

### Added
- Full Python analytics pipeline: `DataIngestor` → `DataCleaner` →
  `FeatureEngineer` → `KPIGenerator` → `ExploratoryAnalyzer` →
  `ChartGenerator` → `ReportGenerator`, orchestrated via `main.py`.
- 25+ engineered business features (delivery performance, profit margin,
  discount bands, demand level, calendar attributes, customer/product/
  region rollups).
- Enterprise KPI suite (financial, operational, customer, product,
  leaderboards) exported to `reports/kpis.json` / `kpis.csv`.
- Full exploratory analysis suite: trend, dimensional, Pareto/ABC,
  outlier, and leaderboard analysis, exported to `reports/eda_summary.*`.
- 17-chart visualization suite generated automatically into
  `reports/figures/`.
- Auto-generated `executive_summary.md` and `business_insights_report.md`.
- SQL analytics layer: `schema.sql`, `indexes.sql` (incl. partial index),
  `views.sql` (6 reusable views with window functions), plus 12 + 10
  analytical queries in `business_queries.sql` / `analytics_queries.sql`.
- Power BI blueprint: `powerbi/data_model.md` (star schema + page layout)
  and `powerbi/dax_measures.txt` (30+ measures).
- Dashboard mockup previews in `dashboards/screenshots/` (design
  references pending the real `.pbix` export — see note in README).
- 26 pytest unit/integration tests covering cleaning, feature engineering,
  KPIs, utilities, and the end-to-end pipeline.
- Professional README, MIT License, and this changelog.

### Notes
- No `.pbix` file was present in the original project handoff. The
  dashboard is fully specified (data model + DAX) but not yet built in
  Power BI Desktop; screenshots in `dashboards/screenshots/` are labeled
  mockups until the real file is built and re-exported.
- Inventory turnover and stockout KPIs are **proxies** derived from sales
  velocity, since the dataset has no inventory-on-hand data.

## [Unreleased]

### Planned
- Real `.pbix` file once built in Power BI Desktop, replacing dashboard
  mockup previews with true screenshots.
- Automated `Dim_Date` generation shared between the SQL and Power BI
  layers.
- CI workflow (GitHub Actions) running `pytest`, `flake8`, and `black --check`
  on every pull request.
