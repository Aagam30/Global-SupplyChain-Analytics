# SupplyChainX — Power BI Data Model & Dashboard Blueprint

> **Why this file exists instead of a `.pbix`:** a `.pbix` is a proprietary
> binary produced by Power BI Desktop's own compression/VertiPaq engine —
> it can't be authored outside the application itself. This document plus
> `dax_measures.txt` and `SupplyChainX_Theme.json` are a complete build
> package: import the data, apply the theme, paste the measures, follow
> the page-by-page spec below, and you have a genuine, working `.pbix` in
> 1–2 hours instead of a fabricated file that would fail to open.

## 1. Data source

Import `data/processed/featured_superstore.csv` (or `.parquet`) via
**Get Data ▸ Text/CSV** or **Get Data ▸ Parquet**. Then apply the star
schema split below in Power Query for cleaner DAX and better performance
than one flat 50+ column table.

## 2. Star schema

```
                     ┌───────────────┐
                     │   Dim_Date    │
                     └───────┬───────┘
                             │
┌───────────────┐    ┌───────┴────────┐    ┌────────────────┐
│  Dim_Customer  ├────┤  Fact_Orders   ├────┤  Dim_Product   │
└───────────────┘    └───────┬────────┘    └────────────────┘
                             │
                     ┌───────┴───────┐
                     │  Dim_Geography │
                     └───────────────┘
```

| Table | Grain | Key Columns |
|---|---|---|
| `Fact_Orders` | 1 row per order line item | Order_ID, Product_ID, Customer_ID, Sales, Profit, Discount, Quantity, Shipping_Cost, Delivery_Days, Late_Delivery, Order_Priority |
| `Dim_Date` | 1 row per calendar date | Date, Year, Quarter, Month, MonthName, Week, IsWeekend |
| `Dim_Customer` | 1 row per customer | Customer_ID, Customer_Name, Segment |
| `Dim_Product` | 1 row per product | Product_ID, Product_Name, Category, Sub_Category |
| `Dim_Geography` | 1 row per city | City, State, Country, Region, Market |

**Relationships** (all single-direction, `Dim → Fact`):
- `Fact_Orders[Customer_ID]` → `Dim_Customer[Customer_ID]`
- `Fact_Orders[Product_ID]` → `Dim_Product[Product_ID]`
- `Fact_Orders[Order_Date]` → `Dim_Date[Date]`
- `Fact_Orders[City]` → `Dim_Geography[City]`

Build `Dim_Date` with:

```dax
Dim_Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2011, 1, 1 ), DATE ( 2015, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & FORMAT ( [Date], "Q" ),
    "MonthNumber", MONTH ( [Date] ),
    "MonthName", FORMAT ( [Date], "MMMM" ),
    "YearMonth", FORMAT ( [Date], "YYYY-MM" ),
    "IsWeekend", WEEKDAY ( [Date], 2 ) > 5
)
```

Mark it as a **Date Table** (Table tools ▸ Mark as date table) so
`TOTALYTD`, `SAMEPERIODLASTYEAR`, `DATEADD`, etc. work correctly.

## 3. Apply the theme

**View ▸ Themes ▸ Browse for themes ▸** select `SupplyChainX_Theme.json`.
This sets the exact requested palette (Primary `#2563EB`, Secondary
`#0F172A`, Success `#10B981`, Warning `#F59E0B`, Danger `#EF4444`,
Background `#F8FAFC`) across every visual, plus rounded card corners,
soft drop shadows, and consistent typography — so you don't hand-style
each visual individually.

## 4. Global slicer panel (synced across all 8 pages)

Place on a locked left rail or top bar, then **Format ▸ Sync slicers** to
every page:

- Date (between), Year, Quarter, Month
- Market, Country, Region
- Category, Sub-Category
- Customer Segment
- Order Priority

## 5. Page-by-page blueprint

### Page 1 — Executive Overview
- KPI cards (top row): Total Sales, Total Profit, Profit Margin %, Total
  Orders, Average Order Value.
- Line chart: Monthly Sales with `Sales YTD` reference line.
- Map (bubble): Sales by Country.
- Donut: Sales by Market.
- Gauge: Profit Margin % vs. a 15% target.
- Dynamic title using a measure (e.g. `"Executive Overview — " & SELECTEDVALUE(Dim_Date[Year], "All Years")`).

### Page 2 — Sales Performance
- KPI cards: Total Sales, Monthly Sales, YoY Growth %, MoM Growth %.
- Line + clustered column combo: monthly Sales vs. Profit.
- Ribbon chart: category rank changes over quarters.
- Waterfall: quarter-over-quarter sales bridge.
- Matrix: Region x Category x Sub-Category with Sales/Profit, conditional
  formatting on Profit Margin %.

### Page 3 — Inventory Analytics
- KPI cards: Product Count, Inventory Turnover Proxy, Stockout Proxy Rate.
- Treemap: Sales by Category → Sub-Category → Product.
- Decomposition tree: Sales broken down by Category / Region / Segment
  (AI visual, root measure = Total Sales).
- Bar chart: Demand Level distribution.
- Table: ABC classification with `ABC Class` measure and conditional icons.

### Page 4 — Regional Performance
- KPI cards: Country Count, Market Count, Top Region, Top Market.
- Filled map: Profit by Country.
- Clustered bar: Sales & Profit by Region.
- Scatter plot: Region bubbles — X = Average Discount, Y = Profit Margin
  %, size = Total Sales.
- Drill-through page: "Region Detail" — right-click a region bubble/bar
  to jump to a page pre-filtered by that region and market.

### Page 5 — Customer Analytics
- KPI cards: Customer Count, Average CLV, Top Customer.
- Donut: Sales by Segment.
- Scatter (RFM): X = Frequency, Y = Monetary, size = Recency score.
- Table: Top 10 customers with `Customer Sales Rank` conditional bars.
- Key Influencers visual: what drives `Is_Profitable` (AI visual).

### Page 6 — Product Performance
- KPI cards: Top Product, Total Line Items, Avg Item Price.
- Bar chart: Top 10 Products by Sales.
- Pareto combo (bar + line): cumulative product sales share with an 80%
  reference line.
- Matrix: Product x Month sales, drill-through to "Product Detail".
- Dynamic tooltip page: hovering a product shows a mini trend + margin
  card (Format ▸ Tooltip ▸ Report page).

### Page 7 — Shipping & Logistics
- KPI cards: Average Delivery Days, Late Delivery %, Average Shipping Cost.
- Box-and-whisker (or clustered column proxy): Delivery Days by Ship Mode.
- Donut: Orders by Ship Mode.
- Line chart: Late Delivery % trend by month.
- Gauge: Late Delivery % vs. a 10% target threshold.

### Page 8 — Profitability Analysis
- KPI cards: Total Profit, Profit Margin %, Loss-Making Line Items %.
- Bar chart: Average Profit Margin by Discount Band (with a zero
  reference line to show where discounting turns unprofitable).
- Waterfall: Profit bridge from Gross Sales → Discounts → Shipping Cost → Net Profit.
- Table: Loss-making products, conditional formatting (red/green icons).
- Bookmark-driven toggle: a button group ("By Category" / "By Region" /
  "By Segment") swapping the matrix's row grouping via bookmarks.

## 6. Interactivity checklist

| Feature | Where |
|---|---|
| Bookmarks | Page 8 view toggle; a "Reset filters" bookmark on every page's top-right corner |
| Buttons + Navigation | Top nav bar (8 icons/buttons, one per page, using bookmarks or page navigation actions) |
| Drill-through | Region bar/bubble → Region Detail; Product table row → Product Detail |
| Cross-filtering | Default (on) between all visuals on a page — verify no visual has "Edit interactions" disabled unintentionally |
| Dynamic titles | Executive Overview, Regional Performance (reflect current slicer selection) |
| Dynamic tooltips | Product Performance page tooltip report |
| Sync slicers | All 11 slicers synced across all 8 pages via the Sync Slicers pane |

## 7. Suggested visual-to-page icon mapping (for the nav bar)

Executive Overview 🏠 · Sales Performance 📈 · Inventory Analytics 📦 ·
Regional Performance 🌍 · Customer Analytics 👥 · Product Performance 🏷️ ·
Shipping & Logistics 🚚 · Profitability Analysis 💰

Use a consistent icon set (e.g. Fluent UI icons) rather than mixed emoji
in the actual build — emoji above are just placeholders for the mapping.
