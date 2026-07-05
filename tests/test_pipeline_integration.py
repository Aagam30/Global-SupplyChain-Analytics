"""Integration tests covering the pipeline end-to-end on an in-memory sample."""

from __future__ import annotations

from data_cleaning import clean_data
from eda import run_eda
from feature_engineering import add_features
from kpi_generator import generate_kpis


def test_pipeline_runs_without_error_on_small_dataset(raw_orders_df):
    clean_df = clean_data(raw_orders_df)
    featured_df = add_features(clean_df)

    assert len(featured_df) == len(clean_df)
    assert "Profit_Margin" in featured_df.columns

    kpis = generate_kpis(featured_df)
    assert kpis["total_orders"] > 0

    insights = run_eda(featured_df, top_n=3)
    assert "top_products" in insights
    assert "region_analysis" in insights


def test_pipeline_is_idempotent_on_already_clean_data(raw_orders_df):
    clean_once = clean_data(raw_orders_df)
    clean_twice = clean_data(clean_once)
    assert len(clean_once) == len(clean_twice)


def test_ingestion_raises_on_missing_required_columns():
    import pandas as pd
    import pytest

    from data_ingestion import DataIngestionError, DataIngestor

    incomplete_df = pd.DataFrame({"Sales": [1, 2, 3]})
    ingestor = DataIngestor()
    with pytest.raises(DataIngestionError):
        ingestor._validate_schema(incomplete_df)
