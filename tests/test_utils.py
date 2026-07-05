"""Unit tests for shared utility helpers."""

from __future__ import annotations

import pandas as pd

from utils import classify_abc, detect_outliers_iqr, format_currency, format_percent, top_n_by


def test_format_currency_basic():
    assert format_currency(1234.5) == "$1,234.50"


def test_format_currency_handles_none():
    assert format_currency(None) == "N/A"


def test_format_percent_basic():
    assert format_percent(0.125) == "12.5%"


def test_detect_outliers_iqr_flags_extreme_value():
    series = pd.Series([10, 12, 11, 13, 12, 1000])
    mask = detect_outliers_iqr(series)
    assert mask.iloc[-1]
    assert not mask.iloc[0]


def test_top_n_by_orders_correctly():
    df = pd.DataFrame({"cat": ["A", "A", "B", "C"], "value": [10, 5, 20, 1]})
    result = top_n_by(df, "cat", "value", n=2)
    assert list(result["cat"]) == ["B", "A"]


def test_classify_abc_assigns_class_a_to_top_contributor():
    df = pd.DataFrame({"product": ["P1", "P2", "P3"], "sales": [800, 150, 50]})
    result = classify_abc(df, "product", "sales")
    top_row = result[result["product"] == "P1"].iloc[0]
    assert top_row["abc_class"] == "A"
