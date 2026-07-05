"""Reusable, dependency-light helper functions shared across the pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from logger import get_logger

logger = get_logger(__name__)


def ensure_dir(path: Path) -> Path:
    """Create ``path`` (and parents) if it does not already exist."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def format_currency(value: float | None, symbol: str = "$") -> str:
    """Format a number as currency, e.g. ``1234.5`` -> ``$1,234.50``."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "N/A"
    return f"{symbol}{value:,.2f}"


def format_percent(value: float | None, decimals: int = 1) -> str:
    """Format a ratio as a percentage string, e.g. ``0.125`` -> ``12.5%``."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "N/A"
    return f"{value * 100:.{decimals}f}%"


def format_number(value: float | int | None) -> str:
    """Format a number with thousands separators."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "N/A"
    return f"{value:,.0f}"


def safe_divide(numerator: pd.Series | float, denominator: pd.Series | float) -> Any:
    """Element-wise or scalar division that returns 0 instead of raising/inf on zero."""
    if isinstance(denominator, pd.Series):
        return np.where(denominator != 0, numerator / denominator.replace(0, np.nan), 0.0)
    return numerator / denominator if denominator else 0.0


def summarize_dataframe(df: pd.DataFrame, name: str = "dataset") -> dict[str, Any]:
    """
    Log and return a structural summary of a dataframe: shape, dtypes,
    and columns containing missing values. Useful after each pipeline stage.
    """
    null_counts = df.isnull().sum()
    null_cols = null_counts[null_counts > 0]

    summary = {
        "name": name,
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_by_column": {k: int(v) for k, v in null_cols.items()},
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2),
    }

    logger.info("%s shape: %s rows x %s columns", name, summary["rows"], summary["columns"])
    if null_cols.empty:
        logger.info("%s: no missing values detected", name)
    else:
        logger.info("%s missing values by column: %s", name, summary["missing_by_column"])

    return summary


def detect_outliers_iqr(series: pd.Series, multiplier: float = 1.5) -> pd.Series:
    """
    Return a boolean mask flagging IQR-based outliers in a numeric series.

    A value is flagged when it falls outside
    ``[Q1 - multiplier * IQR, Q3 + multiplier * IQR]``.
    """
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - multiplier * iqr
    upper_bound = q3 + multiplier * iqr
    return (series < lower_bound) | (series > upper_bound)


def top_n_by(
    df: pd.DataFrame, group_col: str, value_col: str, n: int = 10, ascending: bool = False
) -> pd.DataFrame:
    """Return the top (or bottom) ``n`` groups of ``df`` ranked by summed ``value_col``."""
    grouped = df.groupby(group_col, observed=True)[value_col].sum()
    ordered = grouped.sort_values(ascending=ascending).head(n)
    return ordered.reset_index()


def classify_abc(
    df: pd.DataFrame, group_col: str, value_col: str, class_a: float = 0.8, class_b: float = 0.95
) -> pd.DataFrame:
    """
    Perform ABC classification: rank groups by cumulative share of ``value_col``.

    Class A = top contributors up to ``class_a`` cumulative share (typically ~80%),
    Class B = next tier up to ``class_b`` cumulative share, Class C = the remainder.
    """
    grouped = df.groupby(group_col, observed=True)[value_col].sum().sort_values(ascending=False)
    total = grouped.sum()
    cumulative_share = (grouped.cumsum() / total) if total else grouped.cumsum()

    def _classify(share: float) -> str:
        if share <= class_a:
            return "A"
        if share <= class_b:
            return "B"
        return "C"

    result = pd.DataFrame(
        {
            group_col: grouped.index,
            value_col: grouped.values,
            "cumulative_share": cumulative_share.values,
            "abc_class": [_classify(s) for s in cumulative_share.values],
        }
    )
    return result


def to_records(series_or_df: pd.Series | pd.DataFrame) -> list | dict:
    """Convert a Series/DataFrame into a JSON-serializable structure."""
    if isinstance(series_or_df, pd.Series):
        return series_or_df.round(4).to_dict()
    return series_or_df.round(4).to_dict(orient="records")
