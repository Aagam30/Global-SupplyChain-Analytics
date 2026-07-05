"""
Generates dashboard MOCKUP PREVIEWS for dashboards/screenshots/.

These are layout wireframes built from real pipeline output (kpis.json,
featured_superstore.csv) to preview what each Power BI page will show —
they are explicitly watermarked "MOCKUP PREVIEW" and are NOT exported
from an actual .pbix file, because none exists yet in this project. See
powerbi/data_model.md to build the real dashboard, then replace these
files with true Power BI screenshots (same filenames).

This script is a one-off asset generator, not part of the production
pipeline in python/, so it lives outside python/ and is not imported by
main.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))

OUT_DIR = ROOT / "dashboards" / "screenshots"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DF = pd.read_csv(ROOT / "data" / "processed" / "featured_superstore.csv", low_memory=False)
with open(ROOT / "reports" / "kpis.json", encoding="utf-8") as f:
    KPIS = json.load(f)

NAVY = "#0B2545"
TEAL = "#13A6A6"
GOLD = "#F2C811"
GREY = "#8C97A8"
BG = "#F4F6F9"


def _watermark(fig) -> None:
    fig.text(
        0.5, 0.5, "MOCKUP PREVIEW — build in Power BI Desktop",
        fontsize=26, color="grey", alpha=0.18, ha="center", va="center", rotation=28,
    )


def _kpi_card(ax, label: str, value: str, color: str = NAVY) -> None:
    ax.set_facecolor("white")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#DDE3EA")
    ax.text(0.06, 0.68, label.upper(), fontsize=10, color=GREY, fontweight="bold")
    ax.text(0.06, 0.28, value, fontsize=22, color=color, fontweight="bold")


def _title_bar(fig, title: str, subtitle: str) -> None:
    fig.text(0.02, 0.965, title, fontsize=20, color=NAVY, fontweight="bold")
    fig.text(0.02, 0.935, subtitle, fontsize=11, color=GREY)
    fig.text(0.98, 0.965, "SupplyChainX", fontsize=12, color=TEAL, fontweight="bold", ha="right")


def executive_dashboard() -> None:
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    _title_bar(fig, "Executive Dashboard", "Company-wide performance overview")
    gs = fig.add_gridspec(3, 4, top=0.88, bottom=0.06, left=0.04, right=0.97, hspace=0.55, wspace=0.35)

    cards = [
        ("Total Sales", f"${KPIS['total_sales']:,.0f}"),
        ("Total Profit", f"${KPIS['total_profit']:,.0f}"),
        ("Profit Margin", f"{KPIS['overall_profit_margin']*100:.1f}%"),
        ("Total Orders", f"{KPIS['total_orders']:,}"),
    ]
    for i, (label, value) in enumerate(cards):
        ax = fig.add_subplot(gs[0, i])
        _kpi_card(ax, label, value, TEAL if i % 2 == 0 else NAVY)

    ax_trend = fig.add_subplot(gs[1:, :2])
    monthly = DF.groupby("Order_YearMonth")["Sales"].sum().sort_index()
    ax_trend.plot(range(len(monthly)), monthly.values, color=TEAL, linewidth=2)
    ax_trend.fill_between(range(len(monthly)), monthly.values, color=TEAL, alpha=0.15)
    ax_trend.set_title("Monthly Sales Trend", fontsize=12, color=NAVY, loc="left")
    ax_trend.set_xticks([])
    ax_trend.spines[["top", "right"]].set_visible(False)

    ax_region = fig.add_subplot(gs[1, 2:])
    region = DF.groupby("Region")["Sales"].sum().sort_values(ascending=False)
    ax_region.bar(region.index, region.values, color=NAVY)
    ax_region.set_title("Sales by Region", fontsize=12, color=NAVY, loc="left")
    ax_region.spines[["top", "right"]].set_visible(False)

    ax_cat = fig.add_subplot(gs[2, 2:])
    cat = DF.groupby("Category")["Profit"].sum().sort_values()
    ax_cat.barh(cat.index, cat.values, color=GOLD)
    ax_cat.set_title("Profit by Category", fontsize=12, color=NAVY, loc="left")
    ax_cat.spines[["top", "right"]].set_visible(False)

    _watermark(fig)
    fig.savefig(OUT_DIR / "Executive_Dashboard.png", dpi=130, facecolor=BG)
    plt.close(fig)


def sales_dashboard() -> None:
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    _title_bar(fig, "Sales Analytics", "Trends, categories, and geography")
    gs = fig.add_gridspec(2, 2, top=0.88, bottom=0.07, left=0.05, right=0.97, hspace=0.4, wspace=0.3)

    ax1 = fig.add_subplot(gs[0, :])
    quarterly = DF.groupby("Order_YearQuarter")["Sales"].sum().sort_index()
    ax1.bar(range(len(quarterly)), quarterly.values, color=TEAL)
    ax1.set_title("Quarterly Sales", fontsize=12, color=NAVY, loc="left")
    ax1.set_xticks([])
    ax1.spines[["top", "right"]].set_visible(False)

    ax2 = fig.add_subplot(gs[1, 0])
    sub = DF.groupby("Sub_Category")["Sales"].sum().sort_values(ascending=False).head(8)
    ax2.barh(sub.index[::-1], sub.values[::-1], color=NAVY)
    ax2.set_title("Top Sub-Categories", fontsize=12, color=NAVY, loc="left")
    ax2.spines[["top", "right"]].set_visible(False)

    ax3 = fig.add_subplot(gs[1, 1])
    market = DF.groupby("Market")["Sales"].sum().sort_values(ascending=False)
    ax3.pie(market.values, labels=market.index, autopct="%1.0f%%",
            colors=[TEAL, NAVY, GOLD, GREY, "#5A7CA8"][: len(market)])
    ax3.set_title("Sales Share by Market", fontsize=12, color=NAVY, loc="left")

    _watermark(fig)
    fig.savefig(OUT_DIR / "Sales_Dashboard.png", dpi=130, facecolor=BG)
    plt.close(fig)


def inventory_dashboard() -> None:
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    _title_bar(fig, "Inventory & Product Analytics", "Demand, ABC classification, product velocity")
    gs = fig.add_gridspec(2, 2, top=0.88, bottom=0.07, left=0.05, right=0.97, hspace=0.4, wspace=0.3)

    ax1 = fig.add_subplot(gs[0, 0])
    demand = DF["Demand_Level"].value_counts()
    ax1.bar(demand.index.astype(str), demand.values, color=GOLD)
    ax1.set_title("Order Volume by Demand Level", fontsize=12, color=NAVY, loc="left")
    ax1.spines[["top", "right"]].set_visible(False)

    ax2 = fig.add_subplot(gs[0, 1])
    top_products = DF.groupby("Product_Name")["Sales"].sum().sort_values(ascending=False).head(8)
    ax2.barh(top_products.index[::-1], top_products.values[::-1], color=TEAL)
    ax2.set_title("Top Products by Sales", fontsize=12, color=NAVY, loc="left")
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.tick_params(axis="y", labelsize=8)

    ax3 = fig.add_subplot(gs[1, :])
    product_sales = DF.groupby("Product_Name")["Sales"].sum().sort_values(ascending=False)
    cum_share = product_sales.cumsum() / product_sales.sum()
    ax3.plot(range(len(cum_share)), cum_share.values * 100, color=NAVY)
    ax3.axhline(80, color=GREY, linestyle="--")
    ax3.set_title("Pareto Curve — Cumulative Sales Share by Product", fontsize=12, color=NAVY, loc="left")
    ax3.set_xticks([])
    ax3.spines[["top", "right"]].set_visible(False)

    _watermark(fig)
    fig.savefig(OUT_DIR / "Inventory_Dashboard.png", dpi=130, facecolor=BG)
    plt.close(fig)


def customer_dashboard() -> None:
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    _title_bar(fig, "Customer Insights", "Segments, lifetime value, top accounts")
    gs = fig.add_gridspec(2, 2, top=0.88, bottom=0.07, left=0.05, right=0.97, hspace=0.4, wspace=0.3)

    ax1 = fig.add_subplot(gs[0, 0])
    segment = DF.groupby("Segment")["Sales"].sum().sort_values(ascending=False)
    ax1.bar(segment.index, segment.values, color=TEAL)
    ax1.set_title("Sales by Segment", fontsize=12, color=NAVY, loc="left")
    ax1.spines[["top", "right"]].set_visible(False)

    ax2 = fig.add_subplot(gs[0, 1])
    clv = DF.groupby("Customer_ID")["Sales"].sum()
    ax2.hist(clv.values, bins=25, color=NAVY)
    ax2.set_title("Customer Lifetime Value Distribution", fontsize=12, color=NAVY, loc="left")
    ax2.spines[["top", "right"]].set_visible(False)

    ax3 = fig.add_subplot(gs[1, :])
    top_customers = DF.groupby("Customer_Name")["Sales"].sum().sort_values(ascending=False).head(10)
    ax3.barh(top_customers.index[::-1], top_customers.values[::-1], color=GOLD)
    ax3.set_title("Top 10 Customers by Sales", fontsize=12, color=NAVY, loc="left")
    ax3.spines[["top", "right"]].set_visible(False)

    _watermark(fig)
    fig.savefig(OUT_DIR / "Customer_Dashboard.png", dpi=130, facecolor=BG)
    plt.close(fig)


def shipping_dashboard() -> None:
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    _title_bar(fig, "Shipping & Fulfillment", "Delivery performance and cost efficiency")
    gs = fig.add_gridspec(2, 2, top=0.88, bottom=0.07, left=0.05, right=0.97, hspace=0.4, wspace=0.3)

    ax1 = fig.add_subplot(gs[0, 0])
    ship_mode = DF["Ship_Mode"].value_counts()
    ax1.pie(ship_mode.values, labels=ship_mode.index, autopct="%1.0f%%",
            colors=[TEAL, NAVY, GOLD, GREY])
    ax1.set_title("Orders by Ship Mode", fontsize=12, color=NAVY, loc="left")

    ax2 = fig.add_subplot(gs[0, 1])
    delivery_by_mode = DF.groupby("Ship_Mode")["Delivery_Days"].mean().sort_values()
    ax2.barh(delivery_by_mode.index, delivery_by_mode.values, color=NAVY)
    ax2.set_title("Avg Delivery Days by Ship Mode", fontsize=12, color=NAVY, loc="left")
    ax2.spines[["top", "right"]].set_visible(False)

    ax3 = fig.add_subplot(gs[1, :])
    late = DF.groupby("Order_YearMonth")["Late_Delivery"].mean().sort_index() * 100
    ax3.plot(range(len(late)), late.values, color=GOLD, linewidth=2)
    ax3.set_title("Late Delivery Rate Over Time (%)", fontsize=12, color=NAVY, loc="left")
    ax3.set_xticks([])
    ax3.spines[["top", "right"]].set_visible(False)

    _watermark(fig)
    fig.savefig(OUT_DIR / "Shipping_Dashboard.png", dpi=130, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    executive_dashboard()
    sales_dashboard()
    inventory_dashboard()
    customer_dashboard()
    shipping_dashboard()
    print(f"Generated 5 dashboard mockups in {OUT_DIR}")
