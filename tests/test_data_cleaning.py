"""Unit tests for the data cleaning stage."""

from __future__ import annotations

import pandas as pd

from data_cleaning import DataCleaner, clean_data


def test_clean_data_normalizes_column_names(raw_orders_df):
    result = clean_data(raw_orders_df)
    assert "Order_ID" in result.columns
    assert "Sub_Category" in result.columns
    assert "Order Date" not in result.columns


def test_clean_data_parses_dates(raw_orders_df):
    result = clean_data(raw_orders_df)
    assert pd.api.types.is_datetime64_any_dtype(result["Order_Date"])
    assert pd.api.types.is_datetime64_any_dtype(result["Ship_Date"])


def test_clean_data_coerces_numeric_columns(raw_orders_df):
    result = clean_data(raw_orders_df)
    for column in ("Sales", "Quantity", "Discount", "Profit", "Shipping_Cost"):
        assert pd.api.types.is_numeric_dtype(result[column])


def test_clean_data_drops_rows_missing_core_fields(raw_orders_df):
    corrupted = raw_orders_df.copy()
    corrupted.loc[0, "Sales"] = None
    result = clean_data(corrupted)
    assert len(result) == len(raw_orders_df) - 1


def test_cleaning_report_tracks_duplicates(raw_orders_df):
    duplicated = pd.concat([raw_orders_df, raw_orders_df.iloc[[0]]], ignore_index=True)
    cleaner = DataCleaner()
    cleaner.clean(duplicated)
    assert cleaner.report.duplicates_removed == 1
