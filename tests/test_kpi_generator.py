"""Unit tests for KPI generation."""

from __future__ import annotations

from data_cleaning import clean_data
from feature_engineering import add_features
from kpi_generator import generate_kpis


def _kpis(raw_orders_df):
    return generate_kpis(add_features(clean_data(raw_orders_df)))


def test_total_sales_matches_sum(raw_orders_df):
    kpis = _kpis(raw_orders_df)
    assert kpis["total_sales"] == raw_orders_df["Sales"].sum()


def test_total_profit_matches_sum(raw_orders_df):
    kpis = _kpis(raw_orders_df)
    assert kpis["total_profit"] == raw_orders_df["Profit"].sum()


def test_total_orders_counts_unique_order_ids(raw_orders_df):
    kpis = _kpis(raw_orders_df)
    assert kpis["total_orders"] == raw_orders_df["Order ID"].nunique()


def test_average_order_value_is_sales_over_orders(raw_orders_df):
    kpis = _kpis(raw_orders_df)
    expected = raw_orders_df["Sales"].sum() / raw_orders_df["Order ID"].nunique()
    assert abs(kpis["average_order_value"] - expected) < 1e-9


def test_top_region_by_sales_is_identified(raw_orders_df):
    kpis = _kpis(raw_orders_df)
    assert kpis["top_region_by_sales"] == "East"


def test_kpis_handle_zero_sales_without_division_error():
    import pandas as pd

    empty_like = pd.DataFrame(
        {
            "Order_ID": ["A"],
            "Sales": [0.0],
            "Profit": [0.0],
        }
    )
    kpis = generate_kpis(empty_like)
    assert kpis["overall_profit_margin"] == 0.0
