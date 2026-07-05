"""
Data cleaning layer for SupplyChainX.

Normalizes column names, enforces correct dtypes, removes duplicates,
and drops rows that fail core business-integrity checks. Every cleaning
decision is logged and captured in a structured report so that data
quality is auditable rather than silent.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from config import (
    COL_ORDER_ID,
    COL_POSTAL_CODE,
    COL_PROFIT,
    COL_SALES,
    DATE_COLUMNS,
    NUMERIC_COLUMNS,
)
from logger import get_logger

logger = get_logger(__name__)


@dataclass
class CleaningReport:
    """Structured record of every transformation applied during cleaning."""

    initial_rows: int = 0
    final_rows: int = 0
    duplicates_removed: int = 0
    invalid_dates_dropped: int = 0
    invalid_core_fields_dropped: int = 0
    columns_renamed: dict[str, str] = field(default_factory=dict)
    coerced_numeric_columns: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "initial_rows": self.initial_rows,
            "final_rows": self.final_rows,
            "rows_dropped": self.initial_rows - self.final_rows,
            "duplicates_removed": self.duplicates_removed,
            "invalid_dates_dropped": self.invalid_dates_dropped,
            "invalid_core_fields_dropped": self.invalid_core_fields_dropped,
            "coerced_numeric_columns": self.coerced_numeric_columns,
        }


class DataCleaner:
    """Applies a deterministic, auditable cleaning pipeline to raw order data."""

    def __init__(self) -> None:
        self.report = CleaningReport()

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """Run the full cleaning sequence and return a clean copy of ``df``."""
        df = df.copy()
        self.report.initial_rows = len(df)

        df = self._normalize_column_names(df)
        df = self._drop_duplicates(df)
        df = self._parse_dates(df)
        df = self._coerce_numeric_types(df)
        df = self._normalize_postal_code(df)
        df = self._drop_invalid_core_rows(df)
        df = df.reset_index(drop=True)

        self.report.final_rows = len(df)
        logger.info("Cleaning complete: %s", self.report.as_dict())
        return df

    def _normalize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        rename_map = {
            col: col.strip().replace(" ", "_").replace("-", "_") for col in df.columns
        }
        self.report.columns_renamed = {k: v for k, v in rename_map.items() if k != v}
        return df.rename(columns=rename_map)

    def _drop_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        before = len(df)
        df = df.drop_duplicates()
        self.report.duplicates_removed = before - len(df)
        logger.info("Removed %s exact duplicate rows", self.report.duplicates_removed)
        return df

    def _parse_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        invalid_dates = 0
        for column in DATE_COLUMNS:
            if column not in df.columns:
                continue
            before_na = df[column].isna().sum()
            df[column] = pd.to_datetime(df[column], dayfirst=True, errors="coerce")
            invalid_dates += int(df[column].isna().sum() - before_na)
        self.report.invalid_dates_dropped = invalid_dates
        return df

    def _coerce_numeric_types(self, df: pd.DataFrame) -> pd.DataFrame:
        coerced = []
        for column in NUMERIC_COLUMNS:
            if column in df.columns:
                df[column] = pd.to_numeric(df[column], errors="coerce")
                coerced.append(column)
        self.report.coerced_numeric_columns = coerced
        return df

    @staticmethod
    def _normalize_postal_code(df: pd.DataFrame) -> pd.DataFrame:
        if COL_POSTAL_CODE in df.columns:
            df[COL_POSTAL_CODE] = pd.to_numeric(
                df[COL_POSTAL_CODE], errors="coerce"
            ).astype("Int64")
        return df

    def _drop_invalid_core_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        core_fields = [c for c in (COL_ORDER_ID, COL_SALES, COL_PROFIT) if c in df.columns]
        before = len(df)
        df = df.dropna(subset=core_fields)
        self.report.invalid_core_fields_dropped = before - len(df)
        logger.info(
            "Dropped %s rows missing core business fields %s",
            self.report.invalid_core_fields_dropped,
            core_fields,
        )
        return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Convenience wrapper preserving the original functional API."""
    return DataCleaner().clean(df)
