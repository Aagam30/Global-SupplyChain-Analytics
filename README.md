# SupplyChainX — Enterprise Supply Chain Analytics Platform

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![pandas](https://img.shields.io/badge/pandas-2.x-150458)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC)
![Version](https://img.shields.io/badge/version-v1.0.0-success)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

> An end-to-end analytics platform on the **Global Superstore** dataset —
> Python ETL, feature engineering, a full KPI/EDA suite, a PostgreSQL
> analytics layer, and a Power BI dashboard blueprint — built to look and
> behave like something a BI team would ship, not a tutorial script.

---

## Table of Contents

- [Architecture](#architecture)
- [Business Problem](#business-problem)
- [Business Objectives](#business-objectives)
- [Dataset](#dataset)
- [Technology Stack](#technology-stack)
- [Folder Structure](#folder-structure)
- [Data Pipeline](#data-pipeline)
- [Python Workflow](#python-workflow)
- [SQL Workflow](#sql-workflow)
- [Power BI Dashboard](#power-bi-dashboard)
- [KPIs](#kpis)
- [Business Insights](#business-insights)
- [Screenshots](#screenshots)
- [Installation](#installation)
- [Execution](#execution)
- [Testing](#testing)
- [Future Improvements](#future-improvements)
- [Changelog](#changelog)
- [Contributing](#contributing)
- [License](#license)

---

## Architecture

```
                 ┌────────────────┐
                 │  Global         │
                 │  Superstore.xlsx│
                 └────────┬────────┘
                          ▼
                 ┌────────────────┐
                 │  Ingestion      │  data_ingestion.py
                 │  (schema check) │
                 └────────┬────────┘
                          ▼
                 ┌────────────────┐
                 │  Cleaning       │  data_cleaning.py
                 └────────┬────────┘
                          ▼
                 ┌────────────────┐
                 │  Feature        │  feature_engineering.py
                 │  Engineering    │
                 └────────┬────────┘
           ┌──────────────┼──────────────┐
           ▼              ▼              ▼
     ┌───────────┐  ┌───────────┐  ┌────────────┐
     │  KPIs      │  │  EDA       │  │  Charts     │
     │ .json/.csv │  │ .txt/.json │  │  .png x17   │
     └─────┬─────┘  └─────┬─────┘  └──────┬─────┘
           └──────────────┼───────────────┘
                          ▼
                 ┌────────────────┐
                 │  Reports        │  report_generator.py
                 │  (.md)          │
                 └────────┬────────┘
                          ▼
          ┌────────────────────────────────┐
          │  data/processed/*.csv/.parquet  │──▶ SQL layer (PostgreSQL) ──▶ Power BI
          └────────────────────────────────┘
```

## Business Problem

A global retailer operating across four markets (US, APAC, EU, LATAM) and
five regions needs a repeatable way to answer: *Where are we making
money, where are we losing it, and why?* Sales performance, discounting
behavior, and shipping economics are currently reviewed manually and
inconsistently across regions — this platform replaces that with a single
automated pipeline and a shared set of KPI definitions.

## Business Objectives

1. Quantify overall and segment-level profitability (region, market,
   category, customer segment).
2. Identify which discount levels erode margin past the point of being
   worthwhile.
3. Surface the product/customer concentration driving the majority of
   revenue (Pareto/ABC analysis) to prioritize account management and
   inventory attention.
4. Measure shipping/delivery performance against order priority to flag
   fulfillment risk.
5. Provide a governed, versioned semantic layer (KPIs + SQL views) so
   Python, SQL, and Power BI all agree on the same numbers.

## Dataset

**Global Superstore** — 51,290 retail order line items (2011–2015),
24 raw columns covering customer, product, geography, sales, profit,
discount, shipping cost, and delivery dates across US, EU, APAC, LATAM,
and African markets. Source file: `data/raw/Global_Superstore.xlsx`.

## Technology Stack

| Layer | Tools |
|---|---|
| Language | Python 3.11+ |
| Data Processing | pandas, NumPy |
| Visualization | matplotlib, seaborn |
| Storage / Interchange | CSV, Apache Parquet (pyarrow) |
| Database / Analytics SQL | PostgreSQL-compatible SQL (window functions, CTEs, views) |
| BI / Dashboarding | Power BI (star schema + DAX, see `powerbi/`) |
| Testing | pytest, pytest-cov |
| Code Quality | black, flake8, mypy |
| Notebooks | Jupyter |

## Folder Structure

```
SupplyChainX/
├── data/
│   ├── raw/                        Global_Superstore.xlsx (source, untouched)
│   └── processed/                  cleaned + featured CSV/Parquet (generated)
├── python/
│   ├── config.py                   Central paths, column names, business rules
│   ├── logger.py                   Console + rotating-file logging
│   ├── utils.py                    Formatting, outlier detection, ABC/Pareto helpers
│   ├── data_ingestion.py           DataIngestor: load + schema validation
│   ├── data_cleaning.py            DataCleaner: dedup, dtypes, integrity checks
│   ├── feature_engineering.py      FeatureEngineer: 25+ derived business features
│   ├── kpi_generator.py            KPIGenerator: financial/ops/customer/product KPIs
│   ├── eda.py                      ExploratoryAnalyzer: trends, Pareto/ABC, outliers
│   ├── visualization.py            ChartGenerator: 17-chart PNG suite
│   ├── report_generator.py         Executive summary + business insights (.md)
│   ├── export_processed_data.py    CSV/Parquet export for downstream SQL/BI
│   └── main.py                     Pipeline orchestration entry point
├── sql/
│   ├── schema.sql                  Feature-complete table DDL
│   ├── indexes.sql                 Performance indexes (incl. partial index)
│   ├── views.sql                   6 reusable analytical views
│   ├── business_queries.sql        12 stakeholder-facing queries
│   └── analytics_queries.sql       10 window-function/CTE analytics queries
├── powerbi/
│   ├── data_model.md               Star-schema design + page layout blueprint
│   └── dax_measures.txt            30+ ready-to-paste DAX measures
├── dashboards/
│   ├── screenshots/                5 dashboard mockup previews (see note in README)
│   └── generate_mockups.py         Regenerates the mockup previews from pipeline output
├── docs/
│   └── CHANGELOG.md                Release history (starts at v1.0.0)
├── reports/                        Generated: KPIs, EDA, charts, markdown reports
│   ├── figures/                    17 PNG charts
│   ├── kpis.json / kpis.csv
│   ├── eda_summary.txt / eda_summary.json
│   ├── executive_summary.md
│   ├── business_insights_report.md
│   └── pipeline.log
├── tests/
│   ├── conftest.py                 Shared fixtures (synthetic order sample)
│   ├── test_data_cleaning.py
│   ├── test_feature_engineering.py
│   ├── test_kpi_generator.py
│   ├── test_utils.py
│   └── test_pipeline_integration.py
├── notebooks/
│   └── exploratory_analysis.ipynb
├── requirements.txt
├── pytest.ini
├── LICENSE
└── .gitignore
```

## Data Pipeline

Run end-to-end via `python python/main.py`, which executes:

1. **Ingest** — load the Excel source, validate required columns exist.
2. **Clean** — normalize column names, parse dates, coerce numeric dtypes,
   drop duplicates, drop rows missing core business fields. Every step is
   logged and captured in a `CleaningReport`.
3. **Engineer features** — delivery/late-delivery flags, profit margin,
   shipping % of sales, discount bands, calendar attributes, demand
   levels, and customer/product/region rollups (25+ new columns).
4. **Export** — cleaned and featured datasets to CSV *and* Parquet.
5. **Generate KPIs** — financial, operational, customer, product, and
   leaderboard metrics → `kpis.json` / `kpis.csv`.
6. **Run EDA** — trend, dimensional, profitability, Pareto/ABC, outlier,
   and leaderboard analysis → `eda_summary.txt` / `.json`.
7. **Generate charts** — 17 PNGs into `reports/figures/`.
8. **Generate reports** — `executive_summary.md` and
   `business_insights_report.md`.

## Python Workflow

Every module follows the same conventions: PEP 8, full type hints,
docstrings, class-based encapsulation where state or multi-step logic
warrants it (`DataCleaner`, `FeatureEngineer`, `KPIGenerator`,
`ExploratoryAnalyzer`, `ChartGenerator`, `ReportGenerator`), structured
logging via a shared `get_logger()`, and defensive coding (every stage
degrades gracefully — e.g. charts skip silently if a column is absent
instead of crashing the whole run).

| Module | Responsibility |
|---|---|
| `config.py` | Single source of truth for paths, column names, and business thresholds (`BusinessRules` dataclass) |
| `logger.py` | Rotating file handler + console handler, de-duplicated across re-imports |
| `utils.py` | `format_currency/percent/number`, `detect_outliers_iqr`, `classify_abc`, `top_n_by` |
| `data_ingestion.py` | `DataIngestor.load()` — raises `DataIngestionError` on missing file/columns |
| `data_cleaning.py` | `DataCleaner.clean()` — returns a `CleaningReport` with every transformation counted |
| `feature_engineering.py` | `FeatureEngineer.transform()` — delivery, profitability, pricing, discount, calendar, demand, and rollup features |
| `kpi_generator.py` | `KPIGenerator.generate()` — financial/operational/customer/product/leaderboard KPIs |
| `eda.py` | `ExploratoryAnalyzer.run()` — trend, dimensional, Pareto/ABC, outlier, leaderboard analysis |
| `visualization.py` | `ChartGenerator.generate_all()` — 17 charts, one method per chart, resilient to missing columns |
| `report_generator.py` | `ReportGenerator` — renders markdown executive/insights reports from KPIs + EDA |

## SQL Workflow

```sql
\i sql/schema.sql
-- \copy superstore_orders FROM 'data/processed/featured_superstore.csv' WITH (FORMAT csv, HEADER true)
\i sql/indexes.sql
\i sql/views.sql
\i sql/business_queries.sql
\i sql/analytics_queries.sql
```

- **`schema.sql`** — full DDL matching every engineered column.
- **`indexes.sql`** — B-tree indexes on common filter/group columns plus a
  partial index on loss-making rows.
- **`views.sql`** — `vw_monthly_performance` (running YTD total),
  `vw_category_performance` (profit `RANK()`), `vw_customer_value`
  (RFM-style `NTILE(4)` tiers), `vw_product_ranking` (Pareto cumulative
  share), `vw_shipping_performance`, `vw_regional_market_matrix`.
- **`business_queries.sql`** — 12 stakeholder questions (regional
  performance, category profitability, top customers, discount impact,
  YoY growth via `LAG()`, etc.).
- **`analytics_queries.sql`** — 10 advanced queries: running totals,
  `RANK()`/`NTILE()`/`PERCENT_RANK()`, 3-month moving averages,
  cohort first/last order dates, Pareto/ABC via window functions.

## Power BI Dashboard

No `.pbix` file existed in the original repository, so `powerbi/` ships a
complete blueprint instead of a placeholder binary:

- **`data_model.md`** — recommended star schema (`Fact_Orders` +
  `Dim_Date/Customer/Product/Geography`), relationship diagram, and a
  5-page layout (Executive Overview, Sales & Trends, Profitability,
  Customers, Operations & Shipping).
- **`dax_measures.txt`** — 30+ measures: core financials, time
  intelligence (YTD/YoY/MoM), delivery KPIs, RFM/ABC classification, and
  formatted KPI-card labels.

Import `data/processed/featured_superstore.csv` (or `.parquet`), follow
the model doc, paste in the measures, and the dashboard assembles in
under an hour without re-deriving any logic already solved in Python/SQL.
Once built, save the file to `powerbi/SupplyChainX.pbix` — that's the
path the rest of this README assumes.

## KPIs

Generated automatically into `reports/kpis.json` / `kpis.csv`:

**Financial:** Total Sales, Total Profit, Overall Profit Margin, Total
Orders, Average Order Value, Average Discount, Average Shipping Cost,
Profitable / Loss-Making Line Item Rates.

**Operational:** Average Delivery Days, Late Delivery Rate, Fast Shipping
Rate, Inventory Turnover Proxy, Stockout Proxy Rate.

**Customer:** Unique Customers, Average/Median Customer Lifetime Value.

**Leaderboards:** Top Region, Market, Country, Category, Sub-Category,
Product, and Customer by Sales/Profit.

## Business Insights

Auto-generated after every pipeline run in `reports/business_insights_report.md`
and `reports/executive_summary.md`, covering sales/profit trends,
dimensional performance, profitability diagnostics, Pareto/ABC
concentration, and top-5 product/customer leaderboards — all computed
from the same KPI/EDA outputs that feed Power BI, so the numbers never
drift between the narrative and the dashboard.

## Screenshots

### Chart suite (`reports/figures/`)

Regenerated on every pipeline run:

| Chart | File |
|---|---|
| Monthly sales trend | `monthly_sales.png` |
| Quarterly sales trend | `quarterly_sales_trend.png` |
| Yearly sales & profit | `yearly_trend.png` |
| Sales by region | `sales_by_region.png` |
| Region × Category heatmap | `region_category_heatmap.png` |
| Profit by category | `profit_by_category.png` |
| Sales vs profit by segment | `sales_vs_profit_by_segment.png` |
| Top 10 states by sales | `top_states_by_sales.png` |
| Ship mode analysis | `ship_mode_analysis.png` |
| Discount impact on margin | `discount_impact_on_profit_margin.png` |
| Correlation matrix | `correlation_matrix.png` |
| Outlier detection | `outlier_detection.png` |
| Pareto analysis | `pareto_analysis.png` |
| ABC classification | `abc_classification.png` |
| Market analysis | `market_analysis.png` |
| Top 10 products | `top_products.png` |
| Top 10 customers | `top_customers.png` |

### Dashboard pages (`dashboards/screenshots/`)

> ⚠️ **These are labeled mockup previews, not real Power BI exports.**
> This project doesn't yet include a built `.pbix` file, so instead of
> shipping empty folders or fabricating something that looks like a real
> screenshot, each image below is generated directly from the pipeline's
> own output (`reports/kpis.json` + the featured dataset) and clearly
> watermarked. Build the dashboard using `powerbi/data_model.md` +
> `dax_measures.txt`, then replace these five files (same names) with
> real Power BI screenshots.

| Dashboard Page | File | Preview |
|---|---|---|
| Executive Dashboard | `dashboards/screenshots/Executive_Dashboard.png` | KPI cards, monthly trend, region/category breakdown |
| Sales Analytics | `dashboards/screenshots/Sales_Dashboard.png` | Quarterly sales, top sub-categories, market share |
| Inventory & Product Analytics | `dashboards/screenshots/Inventory_Dashboard.png` | Demand levels, top products, Pareto curve |
| Customer Insights | `dashboards/screenshots/Customer_Dashboard.png` | Segment sales, CLV distribution, top accounts |
| Shipping & Fulfillment | `dashboards/screenshots/Shipping_Dashboard.png` | Ship-mode mix, delivery days, late-delivery trend |

Regenerate these mockups any time with `python dashboards/generate_mockups.py`
(after running the main pipeline at least once).

## Installation

```bash
cd SupplyChainX
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Execution

```bash
# Run the full pipeline
python python/main.py

# Explore interactively
jupyter notebook notebooks/exploratory_analysis.ipynb
```

This produces (or refreshes) everything under `data/processed/` and
`reports/`.

## Testing

```bash
pytest
```

26 tests across unit (cleaning, feature engineering, KPIs, utilities) and
integration (full mini-pipeline on a synthetic 5-row order sample)
coverage. Run `pytest --cov=python` (with `pytest-cov` installed) for a
coverage report.

## Future Improvements

- Add a `Dim_Date` build step and load into the SQL layer automatically
  from the Python pipeline, instead of authoring it only in Power BI.
- Wire `main.py` into a scheduler (Airflow/Prefect) for recurring refreshes.
- Add a lightweight FastAPI layer exposing `kpis.json` for other internal
  tools instead of file-based consumption only.
- Introduce true inventory/on-hand data to replace the turnover/stockout
  *proxy* metrics with exact figures.
- Add data-quality expectations (e.g. Great Expectations) as an explicit
  pipeline stage rather than inline checks only.

## Changelog

See [`docs/CHANGELOG.md`](docs/CHANGELOG.md) for full release history.
Current release: **v1.0.0**.

## Contributing

1. Fork the repository and create a feature branch.
2. Keep new modules consistent with the existing style: type hints,
   docstrings, `get_logger(__name__)`, and unit tests under `tests/`.
3. Run `pytest`, `black python tests`, and `flake8 python tests` before
   opening a pull request.
4. Describe the business question your change answers, not just the code
   change — this is an analytics project first.

## License

Released under the [MIT License](LICENSE) — free to use, modify, and
share with attribution.
