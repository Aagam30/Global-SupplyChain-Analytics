"""
Exploratory data analysis layer for SupplyChainX.

Produces the full analytical breakdown consumed by the business insights
report and Power BI: trend analysis (monthly/quarterly/yearly), dimensional
breakdowns (category, region, market, geography, segment), profitability
diagnostics (Pareto/ABC, outliers, discount impact), and leaderboards
(top/bottom products, customers, geographies).
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from config import EDA_JSON, EDA_SUMMARY, RULES
from logger import get_logger
from utils import classify_abc, detect_outliers_iqr, to_records, top_n_by

logger = get_logger(__name__)


class ExploratoryAnalyzer:
    """Runs the full SupplyChainX exploratory analysis suite on featured data."""

    def __init__(self, df: pd.DataFrame, top_n: int = RULES.top_n_default) -> None:
        self.df = df
        self.top_n = top_n

    def run(self) -> dict:
        """Execute every analysis group and merge results into one dict."""
        insights: dict = {}
        insights.update(self._trend_analysis())
        insights.update(self._dimensional_analysis())
        insights.update(self._profitability_analysis())
        insights.update(self._pareto_and_abc_analysis())
        insights.update(self._outlier_analysis())
        insights.update(self._leaderboards())
        logger.info("EDA complete: %s insight sections generated", len(insights))
        return insights

    # ------------------------------------------------------------------ #
    # Trend analysis: monthly / quarterly / yearly
    # ------------------------------------------------------------------ #
    def _trend_analysis(self) -> dict:
        df = self.df
        insights: dict = {}

        if "Order_YearMonth" in df.columns:
            monthly = df.groupby("Order_YearMonth")[["Sales", "Profit"]].sum().sort_index()
            insights["monthly_sales_trend"] = to_records(monthly["Sales"])
            insights["monthly_profit_trend"] = to_records(monthly["Profit"])

        if "Order_YearQuarter" in df.columns:
            quarterly = df.groupby("Order_YearQuarter")[["Sales", "Profit"]].sum().sort_index()
            insights["quarterly_sales_trend"] = to_records(quarterly["Sales"])
            insights["quarterly_profit_trend"] = to_records(quarterly["Profit"])

        if "Order_Year" in df.columns:
            yearly = df.groupby("Order_Year")[["Sales", "Profit"]].sum().sort_index()
            insights["yearly_sales_trend"] = to_records(yearly["Sales"])
            insights["yearly_profit_trend"] = to_records(yearly["Profit"])

        return insights

    # ------------------------------------------------------------------ #
    # Dimensional breakdowns
    # ------------------------------------------------------------------ #
    def _dimensional_analysis(self) -> dict:
        df = self.df
        insights: dict = {}

        dimension_specs = [
            ("category_analysis", "Category"),
            ("subcategory_analysis", "Sub_Category"),
            ("region_analysis", "Region"),
            ("country_analysis", "Country"),
            ("city_analysis", "City"),
            ("market_analysis", "Market"),
            ("customer_segment_analysis", "Segment"),
        ]
        for insight_key, column in dimension_specs:
            if column not in df.columns:
                continue
            grouped = df.groupby(column, observed=True).agg(
                Sales=("Sales", "sum"),
                Profit=("Profit", "sum"),
                Orders=("Order_ID", "nunique") if "Order_ID" in df.columns else ("Sales", "count"),
            ).sort_values("Sales", ascending=False)
            insights[insight_key] = to_records(grouped.reset_index())

        if "Shipping_Cost" in df.columns:
            insights["shipping_cost_analysis"] = {
                "total_shipping_cost": float(df["Shipping_Cost"].sum()),
                "average_shipping_cost": float(df["Shipping_Cost"].mean()),
                "shipping_cost_by_ship_mode": (
                    to_records(df.groupby("Ship_Mode")["Shipping_Cost"].mean())
                    if "Ship_Mode" in df.columns
                    else None
                ),
            }

        if "Discount_Band" in df.columns:
            insights["discount_analysis"] = to_records(
                df.groupby("Discount_Band", observed=True).agg(
                    Avg_Profit_Margin=("Profit_Margin", "mean"),
                    Total_Profit=("Profit", "sum"),
                    Orders=("Sales", "count"),
                ).reset_index()
            )

        return insights

    # ------------------------------------------------------------------ #
    # Profitability diagnostics
    # ------------------------------------------------------------------ #
    def _profitability_analysis(self) -> dict:
        df = self.df
        insights: dict = {}

        if "Profit" in df.columns:
            insights["profit_analysis"] = {
                "total_profit": float(df["Profit"].sum()),
                "average_profit_per_order": float(df["Profit"].mean()),
                "profitable_share": (
                    float(df["Is_Profitable"].mean()) if "Is_Profitable" in df.columns else None
                ),
            }

        if "Sales" in df.columns:
            insights["sales_analysis"] = {
                "total_sales": float(df["Sales"].sum()),
                "average_sale_value": float(df["Sales"].mean()),
                "median_sale_value": float(df["Sales"].median()),
            }

        if {"Sales", "Category"}.issubset(df.columns):
            correlation_cols = [
                c
                for c in (
                    "Sales", "Profit", "Discount", "Quantity", "Shipping_Cost", "Delivery_Days"
                )
                if c in df.columns
            ]
            insights["correlation_matrix"] = df[correlation_cols].corr().round(4).to_dict()

        return insights

    # ------------------------------------------------------------------ #
    # Pareto (80/20) and ABC classification
    # ------------------------------------------------------------------ #
    def _pareto_and_abc_analysis(self) -> dict:
        df = self.df
        insights: dict = {}

        if {"Product_Name", "Sales"}.issubset(df.columns):
            abc = classify_abc(
                df, "Product_Name", "Sales", RULES.abc_class_a_share, RULES.abc_class_b_share
            )
            insights["abc_analysis_products"] = to_records(abc.head(50))
            class_summary = abc["abc_class"].value_counts().to_dict()
            insights["abc_class_distribution"] = class_summary

            products_for_80pct = int((abc["cumulative_share"] <= RULES.abc_class_a_share).sum())
            insights["pareto_analysis"] = {
                "total_products": int(len(abc)),
                "products_driving_80pct_sales": products_for_80pct,
                "products_driving_80pct_sales_share": (
                    products_for_80pct / len(abc) if len(abc) else 0
                ),
            }

        return insights

    # ------------------------------------------------------------------ #
    # Outlier detection
    # ------------------------------------------------------------------ #
    def _outlier_analysis(self) -> dict:
        df = self.df
        insights: dict = {}

        for column in ("Sales", "Profit", "Discount", "Shipping_Cost"):
            if column not in df.columns:
                continue
            mask = detect_outliers_iqr(df[column], RULES.outlier_iqr_multiplier)
            insights[f"outliers_{column.lower()}"] = {
                "count": int(mask.sum()),
                "share_of_rows": float(mask.mean()),
            }

        return insights

    # ------------------------------------------------------------------ #
    # Leaderboards: top/bottom N
    # ------------------------------------------------------------------ #
    def _leaderboards(self) -> dict:
        df = self.df
        insights: dict = {}
        n = self.top_n

        leaderboard_specs = [
            ("top_products", "Product_Name", "Sales", False),
            ("bottom_products", "Product_Name", "Profit", True),
            ("top_customers", "Customer_Name", "Sales", False),
            ("top_countries", "Country", "Sales", False),
            ("top_cities", "City", "Sales", False),
            ("top_markets", "Market", "Sales", False),
            ("top_categories", "Category", "Sales", False),
            ("top_subcategories", "Sub_Category", "Sales", False),
        ]
        for key, group_col, value_col, ascending in leaderboard_specs:
            if group_col in df.columns and value_col in df.columns:
                result = top_n_by(df, group_col, value_col, n=n, ascending=ascending)
                insights[key] = to_records(result)

        return insights


def run_eda(df: pd.DataFrame, top_n: int = RULES.top_n_default) -> dict:
    """Convenience wrapper preserving the original functional API."""
    return ExploratoryAnalyzer(df, top_n=top_n).run()


def save_eda_summary(
    insights: dict, text_path: Path = EDA_SUMMARY, json_path: Path = EDA_JSON
) -> None:
    """Persist the EDA insights as a human-readable text file and structured JSON."""
    text_path.parent.mkdir(parents=True, exist_ok=True)

    lines = ["SupplyChainX — Exploratory Data Analysis Summary", "=" * 55, ""]
    for section, data in insights.items():
        lines.append(section.replace("_", " ").title())
        lines.append("-" * 45)
        if isinstance(data, list):
            for item in data[:20]:
                lines.append(str(item))
        elif isinstance(data, dict):
            for key, value in list(data.items())[:20]:
                if isinstance(value, float):
                    lines.append(f"  {key}: {value:,.4f}")
                else:
                    lines.append(f"  {key}: {value}")
        else:
            lines.append(f"  {data}")
        lines.append("")

    text_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Saved EDA text summary to %s", text_path)

    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(insights, handle, indent=2, default=str)
    logger.info("Saved EDA JSON summary to %s", json_path)
