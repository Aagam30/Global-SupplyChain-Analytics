"""Persists processed/featured data to the ``data/processed`` directory."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from config import CLEANED_CSV, DATA_PROCESSED_DIR, FEATURED_CSV, FEATURED_PARQUET
from logger import get_logger
from utils import ensure_dir

logger = get_logger(__name__)


def export(df: pd.DataFrame, path: str | Path | None = None) -> str:
    """Export the cleaned dataframe to CSV. Kept for backward compatibility."""
    output_path = Path(path) if path else CLEANED_CSV
    ensure_dir(DATA_PROCESSED_DIR)
    df.to_csv(output_path, index=False)
    logger.info("Exported processed data to %s (%s rows)", output_path, len(df))
    return str(output_path)


def export_featured_dataset(df: pd.DataFrame) -> dict[str, str]:
    """
    Export the fully-featured dataframe as both CSV (SQL/Power BI import)
    and Parquet (fast reload for the Python pipeline and tests).
    """
    ensure_dir(DATA_PROCESSED_DIR)

    df.to_csv(FEATURED_CSV, index=False)
    logger.info("Exported featured dataset to %s (%s rows)", FEATURED_CSV, len(df))

    try:
        df.to_parquet(FEATURED_PARQUET, index=False)
        logger.info("Exported featured dataset to %s", FEATURED_PARQUET)
    except (ImportError, ValueError) as exc:
        logger.warning("Parquet export skipped (%s). Install pyarrow to enable it.", exc)

    return {"csv": str(FEATURED_CSV), "parquet": str(FEATURED_PARQUET)}
