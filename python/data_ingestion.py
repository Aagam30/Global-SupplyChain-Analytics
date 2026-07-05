"""
Data ingestion layer for SupplyChainX.

Responsible for loading the raw Global Superstore dataset from disk and
performing lightweight structural validation before it is handed off to
the cleaning stage. Isolating ingestion from cleaning keeps the pipeline
testable: this module never mutates business values, only loads and
validates structure.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from config import RAW_SOURCE_FILE, REQUIRED_COLUMNS
from logger import get_logger
from utils import summarize_dataframe

logger = get_logger(__name__)


class DataIngestionError(Exception):
    """Raised when the raw source file is missing, unreadable, or malformed."""


class DataIngestor:
    """Loads and structurally validates the raw Global Superstore dataset."""

    def __init__(self, source_path: str | Path | None = None) -> None:
        self.source_path = Path(source_path) if source_path else RAW_SOURCE_FILE

    def load(self) -> pd.DataFrame:
        """
        Load the raw dataset from Excel (or CSV, based on file extension).

        Returns
        -------
        pd.DataFrame
            The raw, unmodified dataset as read from disk.

        Raises
        ------
        DataIngestionError
            If the file does not exist, cannot be parsed, or is missing
            columns required by downstream stages.
        """
        if not self.source_path.exists():
            raise DataIngestionError(f"Source file not found: {self.source_path}")

        logger.info("Loading raw data from %s", self.source_path)
        try:
            if self.source_path.suffix.lower() in {".xlsx", ".xls"}:
                df = pd.read_excel(self.source_path, engine="openpyxl")
            elif self.source_path.suffix.lower() == ".csv":
                df = pd.read_csv(self.source_path)
            else:
                raise DataIngestionError(
                    f"Unsupported file extension: {self.source_path.suffix}"
                )
        except (ValueError, OSError) as exc:
            raise DataIngestionError(f"Failed to read {self.source_path}: {exc}") from exc

        if df.empty:
            raise DataIngestionError("Loaded dataset is empty.")

        self._validate_schema(df)
        summarize_dataframe(df, name="raw_dataset")
        logger.info("Successfully ingested %s rows", len(df))
        return df

    @staticmethod
    def _validate_schema(df: pd.DataFrame) -> None:
        """Ensure the minimum set of business-critical columns is present."""
        normalized_columns = {
            col.strip().replace(" ", "_").replace("-", "_") for col in df.columns
        }
        missing = [col for col in REQUIRED_COLUMNS if col not in normalized_columns]
        if missing:
            raise DataIngestionError(f"Missing required columns after normalization: {missing}")


def load_data(path: str | Path | None = None) -> pd.DataFrame:
    """Convenience wrapper preserving the original functional API."""
    return DataIngestor(path).load()


if __name__ == "__main__":
    sample = load_data()
    print(sample.head())
    print(sample.info())
