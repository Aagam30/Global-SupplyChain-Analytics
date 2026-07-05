"""
Visualization layer for SupplyChainX.

Generates the full set of PNG charts consumed by the business insights
report and README screenshots: trends, dimensional breakdowns, outlier
diagnostics, and Pareto/ABC visuals. Each chart function is independent
and defensive (skips gracefully if a required column is absent), so the
suite degrades cleanly against partial datasets.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # noqa: E402  (headless backend, must precede pyplot import)

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from config import FIGURES_DIR, RULES  # noqa: E402
from logger import get_logger  # noqa: E402
from utils import classify_abc, ensure_dir  # noqa: E402

logger = get_logger(__name__)

sns.set_theme(style="whitegrid", palette="muted")


class ChartGenerator:
    """Produces the SupplyChainX PNG chart suite from a featured dataframe."""

    def __init__(self, df: pd.DataFrame, output_dir=FIGURES_DIR) -> None:
        self.df = df
        self.output_dir = ensure_dir(output_dir)

    def generate_all(self) -> list[str]:
        """Run every chart-generating method and return the list of files written."""
        chart_methods = [
            self.sales_by_region,
            self.monthly_sales_trend,
            self.quarterly_sales_trend,
            self.yearly_sales_trend,
            self.profit_by_category,
            self.sales_vs_profit_by_segment,
            self.top_states_by_sales,
            self.ship_mode_analysis,
            self.discount_impact_on_profit_margin,
            self.region_category_heatmap,
            self.correlation_matrix,
            self.outlier_boxplots,
            self.pareto_chart,
            self.abc_distribution,
            self.market_analysis,
            self.top_products_chart,
            self.top_customers_chart,
        ]
        generated = []
        for method in chart_methods:
            try:
                result = method()
                if result:
                    generated.append(result)
            except Exception:  # noqa: BLE001 - one bad chart should not break the run
                logger.exception("Chart generation failed for %s", method.__name__)
        logger.info("Generated %s charts in %s", len(generated), self.output_dir)
        return generated

    def _save(self, filename: str) -> str:
        plt.tight_layout()
        path = self.output_dir / filename
        plt.savefig(path, dpi=150, bbox_inches="tight")
        plt.close()
        logger.info("Saved chart: %s", filename)
        return str(path)

    # ------------------------------------------------------------------ #
    def sales_by_region(self) -> str | None:
        if "Region" not in self.df.columns:
            return None
        grouped = self.df.groupby("Region")["Sales"].sum().sort_values(ascending=False)
        ax = grouped.plot(kind="bar", color="steelblue", edgecolor="black", figsize=(9, 5))
        ax.set_title("Total Sales by Region")
        ax.set_xlabel("Region")
        ax.set_ylabel("Sales ($)")
        return self._save("sales_by_region.png")

    def monthly_sales_trend(self) -> str | None:
        if "Order_YearMonth" not in self.df.columns:
            return None
        monthly = self.df.groupby("Order_YearMonth")["Sales"].sum().sort_index()
        ax = monthly.plot(kind="line", marker="o", color="darkgreen", figsize=(12, 5))
        ax.set_title("Monthly Sales Trend")
        ax.set_xlabel("Month")
        ax.set_ylabel("Sales ($)")
        ax.tick_params(axis="x", rotation=90, labelsize=7)
        return self._save("monthly_sales.png")

    def quarterly_sales_trend(self) -> str | None:
        if "Order_YearQuarter" not in self.df.columns:
            return None
        quarterly = self.df.groupby("Order_YearQuarter")["Sales"].sum().sort_index()
        ax = quarterly.plot(kind="bar", color="slateblue", figsize=(10, 5))
        ax.set_title("Quarterly Sales Trend")
        ax.set_xlabel("Quarter")
        ax.set_ylabel("Sales ($)")
        ax.tick_params(axis="x", rotation=45)
        return self._save("quarterly_sales_trend.png")

    def yearly_sales_trend(self) -> str | None:
        if "Order_Year" not in self.df.columns:
            return None
        yearly = self.df.groupby("Order_Year")[["Sales", "Profit"]].sum().sort_index()
        ax = yearly.plot(kind="bar", figsize=(9, 5))
        ax.set_title("Yearly Sales & Profit Trend")
        ax.set_xlabel("Year")
        ax.set_ylabel("Amount ($)")
        ax.tick_params(axis="x", rotation=0)
        return self._save("yearly_trend.png")

    def profit_by_category(self) -> str | None:
        if "Category" not in self.df.columns:
            return None
        grouped = self.df.groupby("Category")["Profit"].sum().sort_values()
        ax = grouped.plot(kind="barh", color="teal", figsize=(8, 5))
        ax.set_title("Total Profit by Category")
        ax.set_xlabel("Profit ($)")
        return self._save("profit_by_category.png")

    def sales_vs_profit_by_segment(self) -> str | None:
        if "Segment" not in self.df.columns:
            return None
        segment_metrics = self.df.groupby("Segment")[["Sales", "Profit"]].sum()
        segment_metrics.plot(kind="bar", figsize=(8, 5))
        plt.title("Sales vs Profit by Customer Segment")
        plt.xlabel("Segment")
        plt.ylabel("Amount ($)")
        plt.xticks(rotation=0)
        return self._save("sales_vs_profit_by_segment.png")

    def top_states_by_sales(self, top_n: int = RULES.top_n_default) -> str | None:
        if "State" not in self.df.columns:
            return None
        top_states = self.df.groupby("State")["Sales"].sum().nlargest(top_n).sort_values()
        ax = top_states.plot(kind="barh", color="coral", figsize=(8, 6))
        ax.set_title(f"Top {top_n} States by Sales")
        ax.set_xlabel("Sales ($)")
        return self._save("top_states_by_sales.png")

    def ship_mode_analysis(self) -> str | None:
        if "Ship_Mode" not in self.df.columns:
            return None
        fig, axes = plt.subplots(1, 2, figsize=(13, 5))

        ship_counts = self.df["Ship_Mode"].value_counts()
        ship_counts.plot(kind="pie", autopct="%1.1f%%", ax=axes[0])
        axes[0].set_title("Order Share by Ship Mode")
        axes[0].set_ylabel("")

        if "Delivery_Days" in self.df.columns:
            self.df.boxplot(column="Delivery_Days", by="Ship_Mode", ax=axes[1])
            axes[1].set_title("Delivery Days by Ship Mode")
            axes[1].set_xlabel("Ship Mode")
            axes[1].set_ylabel("Days")
            plt.suptitle("")

        return self._save("ship_mode_analysis.png")

    def discount_impact_on_profit_margin(self) -> str | None:
        if "Discount_Band" not in self.df.columns:
            return None
        grouped = self.df.groupby("Discount_Band", observed=True)["Profit_Margin"].mean()
        ax = grouped.plot(kind="bar", color="purple", edgecolor="black", figsize=(8, 5))
        ax.set_title("Average Profit Margin by Discount Band")
        ax.set_xlabel("Discount Band")
        ax.set_ylabel("Profit Margin")
        ax.axhline(0, color="red", linestyle="--", linewidth=1)
        return self._save("discount_impact_on_profit_margin.png")

    def region_category_heatmap(self) -> str | None:
        if not {"Region", "Category"}.issubset(self.df.columns):
            return None
        pivot = self.df.pivot_table(
            index="Region", columns="Category", values="Sales", aggfunc="sum", fill_value=0
        )
        plt.figure(figsize=(10, 6))
        sns.heatmap(pivot, annot=True, fmt=",.0f", cmap="YlGnBu")
        plt.title("Sales Heatmap: Region x Category")
        return self._save("region_category_heatmap.png")

    def correlation_matrix(self) -> str | None:
        numeric_cols = [
            c for c in ("Sales", "Profit", "Discount", "Quantity", "Shipping_Cost", "Delivery_Days")
            if c in self.df.columns
        ]
        if len(numeric_cols) < 2:
            return None
        corr = self.df[numeric_cols].corr()
        plt.figure(figsize=(8, 6))
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1)
        plt.title("Correlation Matrix — Key Numeric Fields")
        return self._save("correlation_matrix.png")

    def outlier_boxplots(self) -> str | None:
        numeric_cols = [
            c for c in ("Sales", "Profit", "Discount", "Shipping_Cost") if c in self.df.columns
        ]
        if not numeric_cols:
            return None
        fig, axes = plt.subplots(1, len(numeric_cols), figsize=(4 * len(numeric_cols), 5))
        if len(numeric_cols) == 1:
            axes = [axes]
        for ax, col in zip(axes, numeric_cols):
            sns.boxplot(y=self.df[col], ax=ax, color="lightblue")
            ax.set_title(f"{col} Outliers")
        return self._save("outlier_detection.png")

    def pareto_chart(self, top_n: int = 20) -> str | None:
        if not {"Product_Name", "Sales"}.issubset(self.df.columns):
            return None
        abc = classify_abc(self.df, "Product_Name", "Sales")
        top = abc.head(top_n)

        fig, ax1 = plt.subplots(figsize=(12, 6))
        ax1.bar(range(len(top)), top["Sales"], color="steelblue")
        ax1.set_ylabel("Sales ($)")
        ax1.set_xlabel(f"Top {top_n} Products (ranked)")
        ax1.set_xticks([])

        ax2 = ax1.twinx()
        ax2.plot(range(len(top)), top["cumulative_share"] * 100, color="red", marker="o")
        ax2.axhline(80, color="grey", linestyle="--", linewidth=1)
        ax2.set_ylabel("Cumulative Sales Share (%)")

        plt.title(f"Pareto Analysis — Top {top_n} Products by Sales")
        return self._save("pareto_analysis.png")

    def abc_distribution(self) -> str | None:
        if not {"Product_Name", "Sales"}.issubset(self.df.columns):
            return None
        abc = classify_abc(self.df, "Product_Name", "Sales")
        counts = abc["abc_class"].value_counts().sort_index()
        ax = counts.plot(kind="bar", color=["#2ca02c", "#ff7f0e", "#d62728"], figsize=(7, 5))
        ax.set_title("ABC Classification — Product Count by Class")
        ax.set_xlabel("ABC Class")
        ax.set_ylabel("Number of Products")
        return self._save("abc_classification.png")

    def market_analysis(self) -> str | None:
        if "Market" not in self.df.columns:
            return None
        grouped = (
            self.df.groupby("Market")[["Sales", "Profit"]]
            .sum()
            .sort_values("Sales", ascending=False)
        )
        grouped.plot(kind="bar", figsize=(9, 5))
        plt.title("Sales & Profit by Market")
        plt.xlabel("Market")
        plt.ylabel("Amount ($)")
        plt.xticks(rotation=45)
        return self._save("market_analysis.png")

    def top_products_chart(self, top_n: int = RULES.top_n_default) -> str | None:
        if not {"Product_Name", "Sales"}.issubset(self.df.columns):
            return None
        top = self.df.groupby("Product_Name")["Sales"].sum().nlargest(top_n).sort_values()
        ax = top.plot(kind="barh", color="darkcyan", figsize=(9, 6))
        ax.set_title(f"Top {top_n} Products by Sales")
        ax.set_xlabel("Sales ($)")
        return self._save("top_products.png")

    def top_customers_chart(self, top_n: int = RULES.top_n_default) -> str | None:
        if not {"Customer_Name", "Sales"}.issubset(self.df.columns):
            return None
        top = self.df.groupby("Customer_Name")["Sales"].sum().nlargest(top_n).sort_values()
        ax = top.plot(kind="barh", color="indianred", figsize=(9, 6))
        ax.set_title(f"Top {top_n} Customers by Sales")
        ax.set_xlabel("Sales ($)")
        return self._save("top_customers.png")


def generate_all_charts(df: pd.DataFrame) -> list[str]:
    """Convenience wrapper preserving the original functional API."""
    return ChartGenerator(df).generate_all()
