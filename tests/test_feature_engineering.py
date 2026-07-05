"""Unit tests for the feature engineering stage."""

from __future__ import annotations

from data_cleaning import clean_data
from feature_engineering import add_features


def _featured(raw_orders_df):
    return add_features(clean_data(raw_orders_df))


def test_delivery_days_is_non_negative(raw_orders_df):
    df = _featured(raw_orders_df)
    assert (df["Delivery_Days"] >= 0).all()


def test_profit_margin_matches_manual_calculation(raw_orders_df):
    df = _featured(raw_orders_df)
    expected = df["Profit"] / df["Sales"]
    assert (df["Profit_Margin"] - expected).abs().max() < 1e-9


def test_is_profitable_flag_is_consistent(raw_orders_df):
    df = _featured(raw_orders_df)
    assert (df["Is_Profitable"] == (df["Profit"] > 0)).all()
    assert (df["Loss_Order"] == (df["Profit"] < 0)).all()


def test_discount_band_categories_are_valid(raw_orders_df):
    df = _featured(raw_orders_df)
    valid_bands = {"None", "Low", "Medium", "High"}
    assert set(df["Discount_Band"].dropna().unique()).issubset(valid_bands)


def test_calendar_features_are_derived(raw_orders_df):
    df = _featured(raw_orders_df)
    for column in ("Order_Year", "Order_Month", "Order_Quarter", "Season"):
        assert column in df.columns
    assert df["Order_Year"].nunique() >= 1


def test_customer_lifetime_sales_rollup(raw_orders_df):
    df = _featured(raw_orders_df)
    alice_rows = df[df["Customer_ID"] == "C1"]
    expected_total = alice_rows["Sales"].iloc[0] if len(alice_rows) else 0
    # All rows for the same customer should carry the same lifetime total.
    assert alice_rows["Customer_Lifetime_Sales"].nunique() == 1
