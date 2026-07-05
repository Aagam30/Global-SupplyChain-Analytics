"""
Feature engineering layer for SupplyChainX.

Derives every business feature consumed by the KPI, EDA, and reporting
layers: delivery performance, profitability ratios, customer/product
rollups, and calendar features. Each feature group is implemented as an
independent, testable method on ``FeatureEngineer`` so new features can
be added without touching unrelated logic.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import RULES
from logger import get_logger

logger = get_logger(__name__)


class FeatureEngineer:
    """Builds derived business features on top of a cleaned orders dataframe."""

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply every feature group in sequence and return the enriched dataframe."""
        df = df.copy()
        df = self._add_delivery_features(df)
        df = self._add_profitability_features(df)
        df = self._add_pricing_features(df)
        df = self._add_discount_features(df)
        df = self._add_calendar_features(df)
        df = self._add_demand_features(df)
        df = self._add_customer_rollups(df)
        df = self._add_product_rollups(df)
        df = self._add_geo_rollups(df)
        logger.info("Feature engineering complete: %s columns produced", df.shape[1])
        return df

    # ------------------------------------------------------------------ #
    # Delivery & fulfillment
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_delivery_features(df: pd.DataFrame) -> pd.DataFrame:
        if not {"Ship_Date", "Order_Date"}.issubset(df.columns):
            return df

        df["Delivery_Days"] = (df["Ship_Date"] - df["Order_Date"]).dt.days.clip(lower=0)
        df["Late_Delivery"] = df["Delivery_Days"] > RULES.late_delivery_days
        df["Fast_Shipping"] = df["Delivery_Days"] <= RULES.fast_shipping_days

        df["Shipping_Category"] = np.select(
            condlist=[
                df["Delivery_Days"] <= RULES.fast_shipping_days,
                df["Delivery_Days"] <= RULES.late_delivery_days,
            ],
            choicelist=["Fast", "Standard"],
            default="Delayed",
        )

        if "Ship_Mode" in df.columns:
            mode_median = df.groupby("Ship_Mode")["Delivery_Days"].transform("median")
            df["Delivery_vs_Mode_Median"] = df["Delivery_Days"] - mode_median

        return df

    # ------------------------------------------------------------------ #
    # Profitability
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_profitability_features(df: pd.DataFrame) -> pd.DataFrame:
        if not {"Sales", "Profit"}.issubset(df.columns):
            return df

        df["Profit_Margin"] = np.where(df["Sales"] != 0, df["Profit"] / df["Sales"], 0.0)
        df["Is_Profitable"] = df["Profit"] > 0
        df["Loss_Order"] = df["Profit"] < 0
        return df

    # ------------------------------------------------------------------ #
    # Pricing & shipping economics
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_pricing_features(df: pd.DataFrame) -> pd.DataFrame:
        if {"Sales", "Quantity"}.issubset(df.columns):
            df["Average_Item_Price"] = np.where(
                df["Quantity"] != 0, df["Sales"] / df["Quantity"], 0.0
            )

        if {"Sales", "Shipping_Cost"}.issubset(df.columns):
            df["Shipping_Percentage"] = np.where(
                df["Sales"] != 0, df["Shipping_Cost"] / df["Sales"], 0.0
            )

        return df

    # ------------------------------------------------------------------ #
    # Discounting behaviour
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_discount_features(df: pd.DataFrame) -> pd.DataFrame:
        if "Discount" not in df.columns:
            return df

        df["Discount_Band"] = pd.cut(
            df["Discount"],
            bins=[-0.01, 0, 0.1, 0.2, 1.0],
            labels=["None", "Low", "Medium", "High"],
        )
        df["High_Discount"] = df["Discount"] >= RULES.high_discount_threshold
        return df

    # ------------------------------------------------------------------ #
    # Calendar / time features
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_calendar_features(df: pd.DataFrame) -> pd.DataFrame:
        if "Order_Date" not in df.columns:
            return df

        order_date = df["Order_Date"]
        df["Order_Year"] = order_date.dt.year
        df["Order_Month"] = order_date.dt.month
        df["Order_Quarter"] = order_date.dt.quarter
        df["Order_Week"] = order_date.dt.isocalendar().week.astype("Int64")
        df["Order_YearMonth"] = order_date.dt.to_period("M").astype(str)
        df["Order_YearQuarter"] = order_date.dt.to_period("Q").astype(str)
        df["Weekend_Order"] = order_date.dt.dayofweek >= 5

        month_to_season = {
            12: "Winter", 1: "Winter", 2: "Winter",
            3: "Spring", 4: "Spring", 5: "Spring",
            6: "Summer", 7: "Summer", 8: "Summer",
            9: "Autumn", 10: "Autumn", 11: "Autumn",
        }
        df["Season"] = df["Order_Month"].map(month_to_season)
        return df

    # ------------------------------------------------------------------ #
    # Demand classification
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_demand_features(df: pd.DataFrame) -> pd.DataFrame:
        if "Quantity" not in df.columns:
            return df

        df["Demand_Level"] = pd.cut(
            df["Quantity"],
            bins=list(RULES.demand_bins),
            labels=list(RULES.demand_labels),
            right=False,
        )
        return df

    # ------------------------------------------------------------------ #
    # Customer rollups (lifetime metrics joined back onto each row)
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_customer_rollups(df: pd.DataFrame) -> pd.DataFrame:
        if "Customer_ID" not in df.columns or "Sales" not in df.columns:
            return df

        lifetime_sales = df.groupby("Customer_ID")["Sales"].transform("sum")
        order_count = (
            df.groupby("Customer_ID")["Order_ID"].transform("nunique")
            if "Order_ID" in df.columns
            else df.groupby("Customer_ID")["Sales"].transform("count")
        )
        df["Customer_Lifetime_Sales"] = lifetime_sales
        df["Customer_Order_Count"] = order_count
        return df

    # ------------------------------------------------------------------ #
    # Product rollups
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_product_rollups(df: pd.DataFrame) -> pd.DataFrame:
        if "Product_ID" not in df.columns:
            return df

        if "Sales" in df.columns:
            df["Product_Sales"] = df.groupby("Product_ID")["Sales"].transform("sum")
        if "Profit" in df.columns:
            df["Product_Profit"] = df.groupby("Product_ID")["Profit"].transform("sum")
        return df

    # ------------------------------------------------------------------ #
    # Geographic / market rollups
    # ------------------------------------------------------------------ #
    @staticmethod
    def _add_geo_rollups(df: pd.DataFrame) -> pd.DataFrame:
        if "Sales" not in df.columns:
            return df

        if "Region" in df.columns:
            df["Region_Sales"] = df.groupby("Region")["Sales"].transform("sum")
        if "Market" in df.columns:
            df["Market_Sales"] = df.groupby("Market")["Sales"].transform("sum")
        return df


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Convenience wrapper preserving the original functional API."""
    return FeatureEngineer().transform(df)
