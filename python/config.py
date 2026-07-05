"""
Centralized configuration for the SupplyChainX analytics platform.

All paths, thresholds, and pipeline constants are defined here so that
every module references a single source of truth. Paths are resolved
relative to the project root and can be overridden with environment
variables for containerized or CI environments.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _env_path(var_name: str, default: Path) -> Path:
    """Return an environment-overridden path, falling back to a default."""
    value = os.environ.get(var_name)
    return Path(value).resolve() if value else default


# --------------------------------------------------------------------------- #
# Root paths
# --------------------------------------------------------------------------- #
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

DATA_DIR: Path = _env_path("SCX_DATA_DIR", PROJECT_ROOT / "data")
DATA_RAW_DIR: Path = DATA_DIR / "raw"
DATA_PROCESSED_DIR: Path = DATA_DIR / "processed"

REPORTS_DIR: Path = _env_path("SCX_REPORTS_DIR", PROJECT_ROOT / "reports")
FIGURES_DIR: Path = REPORTS_DIR / "figures"
INSIGHTS_DIR: Path = REPORTS_DIR / "insights"

SQL_DIR: Path = PROJECT_ROOT / "sql"
TESTS_DIR: Path = PROJECT_ROOT / "tests"

# --------------------------------------------------------------------------- #
# File paths
# --------------------------------------------------------------------------- #
RAW_SOURCE_FILE: Path = _env_path(
    "SCX_RAW_SOURCE", DATA_RAW_DIR / "Global_Superstore.xlsx"
)
CLEANED_CSV: Path = DATA_PROCESSED_DIR / "cleaned_superstore.csv"
FEATURED_CSV: Path = DATA_PROCESSED_DIR / "featured_superstore.csv"
FEATURED_PARQUET: Path = DATA_PROCESSED_DIR / "featured_superstore.parquet"

KPI_JSON: Path = REPORTS_DIR / "kpis.json"
KPI_CSV: Path = REPORTS_DIR / "kpis.csv"
EDA_SUMMARY: Path = REPORTS_DIR / "eda_summary.txt"
EDA_JSON: Path = REPORTS_DIR / "eda_summary.json"
EXECUTIVE_SUMMARY_MD: Path = REPORTS_DIR / "executive_summary.md"
BUSINESS_INSIGHTS_MD: Path = REPORTS_DIR / "business_insights_report.md"
LOG_FILE: Path = REPORTS_DIR / "pipeline.log"

# --------------------------------------------------------------------------- #
# Canonical column names (post-cleaning, snake_case with underscores)
# --------------------------------------------------------------------------- #
COL_ORDER_ID = "Order_ID"
COL_ORDER_DATE = "Order_Date"
COL_SHIP_DATE = "Ship_Date"
COL_SHIP_MODE = "Ship_Mode"
COL_CUSTOMER_ID = "Customer_ID"
COL_CUSTOMER_NAME = "Customer_Name"
COL_SEGMENT = "Segment"
COL_CITY = "City"
COL_STATE = "State"
COL_COUNTRY = "Country"
COL_POSTAL_CODE = "Postal_Code"
COL_MARKET = "Market"
COL_REGION = "Region"
COL_PRODUCT_ID = "Product_ID"
COL_CATEGORY = "Category"
COL_SUB_CATEGORY = "Sub_Category"
COL_PRODUCT_NAME = "Product_Name"
COL_SALES = "Sales"
COL_QUANTITY = "Quantity"
COL_DISCOUNT = "Discount"
COL_PROFIT = "Profit"
COL_SHIPPING_COST = "Shipping_Cost"
COL_ORDER_PRIORITY = "Order_Priority"

REQUIRED_COLUMNS: tuple[str, ...] = (
    COL_ORDER_ID,
    COL_ORDER_DATE,
    COL_SHIP_DATE,
    COL_SALES,
    COL_QUANTITY,
    COL_PROFIT,
)

NUMERIC_COLUMNS: tuple[str, ...] = (
    COL_SALES,
    COL_QUANTITY,
    COL_DISCOUNT,
    COL_PROFIT,
    COL_SHIPPING_COST,
)

DATE_COLUMNS: tuple[str, ...] = (COL_ORDER_DATE, COL_SHIP_DATE)


@dataclass(frozen=True)
class BusinessRules:
    """Business thresholds shared across feature engineering and KPIs."""

    high_discount_threshold: float = 0.20
    late_delivery_days: int = 5
    fast_shipping_days: int = 2
    outlier_iqr_multiplier: float = 1.5
    abc_class_a_share: float = 0.80
    abc_class_b_share: float = 0.95
    top_n_default: int = 10
    demand_bins: tuple[float, ...] = field(
        default_factory=lambda: (0.0, 2.0, 5.0, 10.0, float("inf"))
    )
    demand_labels: tuple[str, ...] = field(
        default_factory=lambda: ("Very Low", "Low", "Medium", "High")
    )


RULES = BusinessRules()

# --------------------------------------------------------------------------- #
# Logging
# --------------------------------------------------------------------------- #
LOG_LEVEL: str = os.environ.get("SCX_LOG_LEVEL", "INFO")
LOG_FORMAT: str = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"
LOG_MAX_BYTES: int = 5 * 1024 * 1024  # 5 MB
LOG_BACKUP_COUNT: int = 5


def ensure_directories() -> None:
    """Create all output directories required by the pipeline."""
    for directory in (
        DATA_PROCESSED_DIR,
        REPORTS_DIR,
        FIGURES_DIR,
        INSIGHTS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
