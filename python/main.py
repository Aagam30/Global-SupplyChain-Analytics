"""
SupplyChainX end-to-end analytics pipeline.

Orchestrates ingestion -> cleaning -> feature engineering -> export ->
KPI generation -> EDA -> visualization -> reporting. Each stage is
independently importable and testable; this module only wires them
together and handles top-level failure reporting.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import ensure_directories  # noqa: E402
from data_cleaning import clean_data  # noqa: E402
from data_ingestion import DataIngestionError, load_data  # noqa: E402
from eda import run_eda, save_eda_summary  # noqa: E402
from export_processed_data import export, export_featured_dataset  # noqa: E402
from feature_engineering import add_features  # noqa: E402
from kpi_generator import generate_kpis, print_kpis, save_kpis  # noqa: E402
from logger import get_logger  # noqa: E402
from report_generator import generate_reports  # noqa: E402
from visualization import generate_all_charts  # noqa: E402

logger = get_logger("SupplyChainX.main")


def run_pipeline() -> int:
    """
    Execute the full SupplyChainX analytics pipeline.

    Returns
    -------
    int
        Process exit code: 0 on success, 1 on failure.
    """
    started_at = time.perf_counter()
    ensure_directories()
    logger.info("=" * 70)
    logger.info("Starting SupplyChainX analytics pipeline")
    logger.info("=" * 70)

    try:
        raw_df = load_data()
        clean_df = clean_data(raw_df)
        featured_df = add_features(clean_df)

        export(clean_df)
        export_featured_dataset(featured_df)

        kpis = generate_kpis(featured_df)
        print_kpis(kpis)
        save_kpis(kpis)

        insights = run_eda(featured_df)
        save_eda_summary(insights)

        generate_all_charts(featured_df)
        generate_reports(kpis, insights)

    except DataIngestionError as exc:
        logger.error("Pipeline aborted during ingestion: %s", exc)
        return 1
    except Exception:  # noqa: BLE001 - top-level guard, always log full traceback
        logger.exception("Pipeline failed with an unexpected error")
        return 1

    elapsed = time.perf_counter() - started_at
    logger.info("Pipeline completed successfully in %.2f seconds", elapsed)
    return 0


if __name__ == "__main__":
    sys.exit(run_pipeline())
