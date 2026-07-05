"""
KPI generation layer for SupplyChainX.

Computes the enterprise KPI suite consumed by the executive summary,
Power BI dashboard, and business insights report. KPIs are grouped into
logical categories (financial, operational, customer, product) so the
resulting JSON/CSV artifacts map directly onto dashboard sections.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from config import KPI_CSV, KPI_JSON
from logger import get_logger
from utils import format_currency, format_number, format_percent

logger = get_logger(__name__)


class KPIGenerator:
    """Computes and persists the SupplyChainX enterprise KPI suite."""

    def __init__(self, df: pd.DataFrame) -> None:
        self.df = df

    def generate(self) -> dict:
        """Compute every KPI category and merge them into a single flat dict."""
        kpis: dict = {}
        kpis.update(self._financial_kpis())
        kpis.update(self._operational_kpis())
        kpis.update(self._customer_kpis())
        kpis.update(self._product_kpis())
        kpis.update(self._leaderboard_kpis())
        return kpis

    # ------------------------------------------------------------------ #
    def _financial_kpis(self) -> dict:
        df = self.df
        total_sales = float(df["Sales"].sum())
        total_profit = float(df["Profit"].sum())
        order_count = int(df["Order_ID"].nunique()) if "Order_ID" in df.columns else len(df)

        return {
            "total_sales": total_sales,
            "total_profit": total_profit,
            "overall_profit_margin": total_profit / total_sales if total_sales else 0.0,
            "total_orders": order_count,
            "total_line_items": int(len(df)),
            "average_order_value": total_sales / order_count if order_count else 0.0,
            "average_profit_per_order": total_profit / order_count if order_count else 0.0,
            "average_discount": float(df["Discount"].mean()) if "Discount" in df.columns else None,
            "average_shipping_cost": (
                float(df["Shipping_Cost"].mean()) if "Shipping_Cost" in df.columns else None
            ),
            "profitable_line_items_pct": (
                float(df["Is_Profitable"].mean()) if "Is_Profitable" in df.columns else None
            ),
            "loss_making_line_items_pct": (
                float(df["Loss_Order"].mean()) if "Loss_Order" in df.columns else None
            ),
        }

    # ------------------------------------------------------------------ #
    def _operational_kpis(self) -> dict:
        df = self.df
        kpis: dict = {}

        if "Delivery_Days" in df.columns:
            kpis["average_delivery_days"] = float(df["Delivery_Days"].mean())
        if "Late_Delivery" in df.columns:
            kpis["late_delivery_rate"] = float(df["Late_Delivery"].mean())
        if "Fast_Shipping" in df.columns:
            kpis["fast_shipping_rate"] = float(df["Fast_Shipping"].mean())

        # Inventory turnover proxy: total units sold / average distinct SKUs active.
        # True turnover requires inventory-on-hand data, which this dataset lacks,
        # so this proxy uses sales velocity per product as a directional signal.
        if {"Quantity", "Product_ID"}.issubset(df.columns):
            units_sold = float(df["Quantity"].sum())
            distinct_products = df["Product_ID"].nunique()
            kpis["inventory_turnover_proxy"] = (
                units_sold / distinct_products if distinct_products else 0.0
            )

        # Stockout proxy: share of product/region combinations with zero recorded
        # orders in a given month, approximating potential unmet demand windows.
        if {"Product_ID", "Order_YearMonth"}.issubset(df.columns):
            monthly_products = df.groupby("Order_YearMonth")["Product_ID"].nunique()
            total_products = df["Product_ID"].nunique()
            avg_active_ratio = (monthly_products / total_products).mean() if total_products else 0
            kpis["stockout_proxy_rate"] = float(max(0.0, 1 - avg_active_ratio))

        return kpis

    # ------------------------------------------------------------------ #
    def _customer_kpis(self) -> dict:
        df = self.df
        kpis: dict = {}

        if "Customer_ID" in df.columns:
            kpis["unique_customers"] = int(df["Customer_ID"].nunique())

        if {"Customer_ID", "Sales"}.issubset(df.columns):
            clv = df.groupby("Customer_ID")["Sales"].sum()
            kpis["average_customer_lifetime_value"] = float(clv.mean())
            kpis["median_customer_lifetime_value"] = float(clv.median())

        return kpis

    # ------------------------------------------------------------------ #
    def _product_kpis(self) -> dict:
        df = self.df
        kpis: dict = {}
        if "Product_ID" in df.columns:
            kpis["unique_products"] = int(df["Product_ID"].nunique())
        return kpis

    # ------------------------------------------------------------------ #
    def _leaderboard_kpis(self) -> dict:
        df = self.df
        kpis: dict = {}

        leaderboard_specs = [
            ("top_region_by_sales", "Region", "Sales"),
            ("top_market_by_sales", "Market", "Sales"),
            ("top_country_by_sales", "Country", "Sales"),
            ("top_category_by_sales", "Category", "Sales"),
            ("top_category_by_profit", "Category", "Profit"),
            ("top_subcategory_by_sales", "Sub_Category", "Sales"),
        ]
        for kpi_name, group_col, value_col in leaderboard_specs:
            if group_col in df.columns and value_col in df.columns:
                grouped = df.groupby(group_col, observed=True)[value_col].sum()
                kpis[kpi_name] = grouped.idxmax() if not grouped.empty else None

        if {"Product_Name", "Sales"}.issubset(df.columns):
            product_sales = df.groupby("Product_Name")["Sales"].sum()
            kpis["top_product_by_sales"] = (
                product_sales.idxmax() if not product_sales.empty else None
            )

        if {"Customer_Name", "Sales"}.issubset(df.columns):
            customer_sales = df.groupby("Customer_Name")["Sales"].sum()
            kpis["top_customer_by_sales"] = (
                customer_sales.idxmax() if not customer_sales.empty else None
            )

        return kpis


def generate_kpis(df: pd.DataFrame) -> dict:
    """Convenience wrapper preserving the original functional API."""
    return KPIGenerator(df).generate()


def print_kpis(kpis: dict) -> None:
    """Log a human-readable KPI summary to the console/log file."""
    logger.info("--- Key Performance Indicators ---")
    logger.info("Total Sales: %s", format_currency(kpis.get("total_sales")))
    logger.info("Total Profit: %s", format_currency(kpis.get("total_profit")))
    logger.info("Profit Margin: %s", format_percent(kpis.get("overall_profit_margin")))
    logger.info("Total Orders: %s", format_number(kpis.get("total_orders")))
    logger.info("Average Order Value: %s", format_currency(kpis.get("average_order_value")))
    logger.info("Unique Customers: %s", format_number(kpis.get("unique_customers")))
    logger.info(
        "Profitable Line Items: %s", format_percent(kpis.get("profitable_line_items_pct"))
    )
    logger.info("Average Delivery Days: %s", kpis.get("average_delivery_days"))
    logger.info("Top Region: %s", kpis.get("top_region_by_sales"))
    logger.info("Top Category (Sales): %s", kpis.get("top_category_by_sales"))
    logger.info("Top Product: %s", kpis.get("top_product_by_sales"))
    logger.info("Top Customer: %s", kpis.get("top_customer_by_sales"))


def save_kpis(kpis: dict, json_path: Path = KPI_JSON, csv_path: Path = KPI_CSV) -> None:
    """Persist KPIs as both JSON (for apps/dashboards) and CSV (for Power BI import)."""
    json_path.parent.mkdir(parents=True, exist_ok=True)
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(kpis, handle, indent=2, default=str)
    logger.info("Saved KPIs to %s", json_path)

    kpi_frame = pd.DataFrame(
        [{"kpi_name": k, "kpi_value": v} for k, v in kpis.items()]
    )
    kpi_frame.to_csv(csv_path, index=False)
    logger.info("Saved KPIs to %s", csv_path)
