"""
Report generation layer for SupplyChainX.

Turns computed KPIs and EDA insights into two stakeholder-facing markdown
deliverables:

* ``executive_summary.md``      — a one-page, leadership-level KPI briefing.
* ``business_insights_report.md`` — a longer analyst-level narrative covering
  trends, profitability diagnostics, and leaderboards, referencing the
  generated chart suite in ``reports/figures``.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from config import BUSINESS_INSIGHTS_MD, EXECUTIVE_SUMMARY_MD
from logger import get_logger
from utils import format_currency, format_number, format_percent


def _format_days(value) -> str:
    """Format a day-count metric to one decimal place, defensively."""
    if value is None:
        return "N/A"
    try:
        return f"{float(value):.1f}"
    except (TypeError, ValueError):
        return str(value)


logger = get_logger(__name__)


class ReportGenerator:
    """Builds markdown business reports from KPI and EDA outputs."""

    def __init__(self, kpis: dict, insights: dict) -> None:
        self.kpis = kpis
        self.insights = insights
        self.today = date.today().isoformat()

    # ------------------------------------------------------------------ #
    def build_executive_summary(self) -> str:
        k = self.kpis
        lines = [
            "# SupplyChainX — Executive Summary",
            f"*Generated {self.today}*",
            "",
            "## Headline Metrics",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Total Sales | {format_currency(k.get('total_sales'))} |",
            f"| Total Profit | {format_currency(k.get('total_profit'))} |",
            f"| Overall Profit Margin | {format_percent(k.get('overall_profit_margin'))} |",
            f"| Total Orders | {format_number(k.get('total_orders'))} |",
            f"| Average Order Value | {format_currency(k.get('average_order_value'))} |",
            f"| Unique Customers | {format_number(k.get('unique_customers'))} |",
            f"| Profitable Line Items | {format_percent(k.get('profitable_line_items_pct'))} |",
            f"| Average Delivery Days | {_format_days(k.get('average_delivery_days'))} |",
            f"| Late Delivery Rate | {format_percent(k.get('late_delivery_rate'))} |",
            "",
            "## Leaders",
            "",
            f"- **Top Region (Sales):** {k.get('top_region_by_sales', 'N/A')}",
            f"- **Top Market (Sales):** {k.get('top_market_by_sales', 'N/A')}",
            f"- **Top Category (Sales):** {k.get('top_category_by_sales', 'N/A')}",
            f"- **Top Category (Profit):** {k.get('top_category_by_profit', 'N/A')}",
            f"- **Top Product:** {k.get('top_product_by_sales', 'N/A')}",
            f"- **Top Customer:** {k.get('top_customer_by_sales', 'N/A')}",
            "",
            "*Full breakdown available in `business_insights_report.md` "
            "and the Power BI dashboard.*",
        ]
        return "\n".join(lines)

    # ------------------------------------------------------------------ #
    def build_business_insights_report(self) -> str:
        lines = [
            "# SupplyChainX — Business Insights Report",
            f"*Generated {self.today}*",
            "",
            "## 1. Sales & Profit Trends",
            "",
            self._trend_narrative(),
            "",
            "## 2. Dimensional Performance",
            "",
            self._dimension_narrative(),
            "",
            "## 3. Profitability Diagnostics",
            "",
            self._profitability_narrative(),
            "",
            "## 4. Pareto & ABC Analysis",
            "",
            self._pareto_narrative(),
            "",
            "## 5. Leaderboards",
            "",
            self._leaderboard_narrative(),
            "",
            "## Supporting Charts",
            "",
            "See `reports/figures/` for the full chart suite, including sales trends, ",
            "regional heatmaps, discount-impact analysis, Pareto curves, and ABC classification.",
        ]
        return "\n".join(lines)

    # ------------------------------------------------------------------ #
    def _trend_narrative(self) -> str:
        monthly = self.insights.get("monthly_sales_trend")
        if not monthly:
            return "_Trend data unavailable._"
        months = list(monthly.keys())
        if not months:
            return "_Trend data unavailable._"
        best_month = max(monthly, key=monthly.get)
        worst_month = min(monthly, key=monthly.get)
        return (
            f"Sales were tracked across {len(months)} monthly periods. "
            f"The strongest month was **{best_month}** "
            f"({format_currency(monthly[best_month])}) and the weakest was "
            f"**{worst_month}** ({format_currency(monthly[worst_month])})."
        )

    def _dimension_narrative(self) -> str:
        region = self.insights.get("region_analysis")
        market = self.insights.get("market_analysis")
        parts = []
        if region:
            top_region = region[0]
            parts.append(
                f"**{top_region.get('Region')}** leads all regions with "
                f"{format_currency(top_region.get('Sales'))} in sales."
            )
        if market:
            top_market = market[0]
            parts.append(
                f"**{top_market.get('Market')}** is the top-performing market by sales "
                f"({format_currency(top_market.get('Sales'))})."
            )
        return " ".join(parts) if parts else "_Dimensional data unavailable._"

    def _profitability_narrative(self) -> str:
        discount = self.insights.get("discount_analysis")
        outliers_profit = self.insights.get("outliers_profit")
        parts = []
        if discount:
            parts.append(
                "Profit margin declines sharply as discount bands increase — see the "
                "discount-impact chart for the exact break-even point."
            )
        if outliers_profit:
            parts.append(
                f"{outliers_profit.get('count', 0)} orders "
                f"({format_percent(outliers_profit.get('share_of_rows'))}) are statistical "
                "profit outliers and warrant manual review."
            )
        return " ".join(parts) if parts else "_Profitability diagnostics unavailable._"

    def _pareto_narrative(self) -> str:
        pareto = self.insights.get("pareto_analysis")
        abc_dist = self.insights.get("abc_class_distribution")
        parts = []
        if pareto:
            parts.append(
                f"Out of {format_number(pareto.get('total_products'))} products, "
                f"just {format_number(pareto.get('products_driving_80pct_sales'))} "
                f"({format_percent(pareto.get('products_driving_80pct_sales_share'))} "
                "of the catalog) "
                "drive roughly 80% of total sales — a classic Pareto concentration."
            )
        if abc_dist:
            parts.append(f"ABC classification split: {abc_dist}.")
        return " ".join(parts) if parts else "_Pareto/ABC data unavailable._"

    def _leaderboard_narrative(self) -> str:
        top_products = self.insights.get("top_products")
        top_customers = self.insights.get("top_customers")
        lines = []
        if top_products:
            lines.append("**Top Products by Sales:**")
            for row in top_products[:5]:
                name = row.get("Product_Name")
                value = format_currency(row.get("Sales"))
                lines.append(f"- {name}: {value}")
        if top_customers:
            lines.append("")
            lines.append("**Top Customers by Sales:**")
            for row in top_customers[:5]:
                name = row.get("Customer_Name")
                value = format_currency(row.get("Sales"))
                lines.append(f"- {name}: {value}")
        return "\n".join(lines) if lines else "_Leaderboard data unavailable._"

    # ------------------------------------------------------------------ #
    def save(
        self,
        executive_path: Path = EXECUTIVE_SUMMARY_MD,
        insights_path: Path = BUSINESS_INSIGHTS_MD,
    ) -> None:
        """Render and write both reports to disk."""
        executive_path.parent.mkdir(parents=True, exist_ok=True)
        executive_path.write_text(self.build_executive_summary(), encoding="utf-8")
        logger.info("Saved executive summary to %s", executive_path)

        insights_path.write_text(self.build_business_insights_report(), encoding="utf-8")
        logger.info("Saved business insights report to %s", insights_path)


def generate_reports(kpis: dict, insights: dict) -> None:
    """Convenience wrapper for pipeline orchestration."""
    ReportGenerator(kpis, insights).save()
