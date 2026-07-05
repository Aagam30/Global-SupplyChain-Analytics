"""Shared pytest fixtures for the SupplyChainX test suite."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

PYTHON_SRC = Path(__file__).resolve().parent.parent / "python"
if str(PYTHON_SRC) not in sys.path:
    sys.path.insert(0, str(PYTHON_SRC))


@pytest.fixture
def raw_orders_df() -> pd.DataFrame:
    """A small, representative raw dataset mirroring the Global Superstore schema."""
    return pd.DataFrame(
        {
            "Row ID": [1, 2, 3, 4, 5],
            "Order ID": ["ORD-1", "ORD-1", "ORD-2", "ORD-3", "ORD-4"],
            "Order Date": ["01-01-2023", "01-01-2023", "15-02-2023", "20-03-2023", "05-04-2023"],
            "Ship Date": ["05-01-2023", "05-01-2023", "17-02-2023", "22-03-2023", "10-04-2023"],
            "Ship Mode": ["Standard Class", "Standard Class", "First Class", "Same Day", "Second Class"],
            "Customer ID": ["C1", "C1", "C2", "C3", "C1"],
            "Customer Name": ["Alice", "Alice", "Bob", "Carol", "Alice"],
            "Segment": ["Consumer", "Consumer", "Corporate", "Home Office", "Consumer"],
            "City": ["NYC", "NYC", "LA", "Chicago", "NYC"],
            "State": ["New York", "New York", "California", "Illinois", "New York"],
            "Country": ["United States"] * 5,
            "Postal Code": [10001, 10001, 90001, 60601, 10001],
            "Market": ["US"] * 5,
            "Region": ["East", "East", "West", "Central", "East"],
            "Product ID": ["P1", "P2", "P1", "P3", "P2"],
            "Category": ["Technology", "Furniture", "Technology", "Office Supplies", "Furniture"],
            "Sub-Category": ["Phones", "Chairs", "Phones", "Paper", "Chairs"],
            "Product Name": ["Phone X", "Chair Y", "Phone X", "Paper Z", "Chair Y"],
            "Sales": [500.0, 300.0, 450.0, 20.0, 310.0],
            "Quantity": [2, 1, 2, 5, 1],
            "Discount": [0.0, 0.1, 0.2, 0.0, 0.3],
            "Profit": [100.0, -20.0, 90.0, 5.0, -50.0],
            "Shipping Cost": [15.0, 25.0, 10.0, 2.0, 30.0],
            "Order Priority": ["High", "High", "Medium", "Low", "Critical"],
        }
    )
