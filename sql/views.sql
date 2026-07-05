-- =============================================================================
-- SupplyChainX :: views.sql
-- Reusable analytical views. Power BI, other BI tools, and ad-hoc analysts
-- should query these views rather than the base table, so business logic
-- (e.g. "what counts as an order") stays consistent everywhere.
-- =============================================================================

-- ---------------------------------------------------------------------------
-- vw_monthly_performance: one row per calendar month with sales, profit,
-- order volume, and a running (year-to-date) total via a window function.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_monthly_performance AS
SELECT
    order_year_month,
    order_year,
    order_month,
    SUM(sales)                                   AS monthly_sales,
    SUM(profit)                                   AS monthly_profit,
    COUNT(DISTINCT order_id)                      AS monthly_orders,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0), 4) AS monthly_profit_margin,
    SUM(SUM(sales)) OVER (
        PARTITION BY order_year ORDER BY order_month
    )                                             AS ytd_sales
FROM superstore_orders
GROUP BY order_year_month, order_year, order_month
ORDER BY order_year, order_month;

-- ---------------------------------------------------------------------------
-- vw_category_performance: category / sub-category profitability ranking.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_category_performance AS
SELECT
    category,
    sub_category,
    SUM(sales)                                    AS total_sales,
    SUM(profit)                                   AS total_profit,
    ROUND(AVG(discount), 4)                       AS avg_discount,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0), 4) AS profit_margin,
    RANK() OVER (ORDER BY SUM(profit) DESC)       AS profit_rank
FROM superstore_orders
GROUP BY category, sub_category;

-- ---------------------------------------------------------------------------
-- vw_customer_value: customer-level lifetime value with an RFM-style
-- segmentation column based on total spend quartiles.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_customer_value AS
WITH customer_agg AS (
    SELECT
        customer_id,
        customer_name,
        segment,
        COUNT(DISTINCT order_id)     AS order_count,
        SUM(sales)                   AS lifetime_sales,
        SUM(profit)                  AS lifetime_profit,
        MAX(order_date)               AS last_order_date
    FROM superstore_orders
    GROUP BY customer_id, customer_name, segment
)
SELECT
    *,
    NTILE(4) OVER (ORDER BY lifetime_sales) AS spend_quartile,
    CASE
        WHEN NTILE(4) OVER (ORDER BY lifetime_sales) = 4 THEN 'VIP'
        WHEN NTILE(4) OVER (ORDER BY lifetime_sales) = 3 THEN 'High Value'
        WHEN NTILE(4) OVER (ORDER BY lifetime_sales) = 2 THEN 'Standard'
        ELSE 'Low Value'
    END AS value_tier
FROM customer_agg;

-- ---------------------------------------------------------------------------
-- vw_product_ranking: product performance with sales rank and a running
-- cumulative sales share, used for Pareto (80/20) analysis.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_product_ranking AS
WITH product_agg AS (
    SELECT
        product_id,
        product_name,
        category,
        sub_category,
        SUM(sales)  AS total_sales,
        SUM(profit) AS total_profit
    FROM superstore_orders
    GROUP BY product_id, product_name, category, sub_category
)
SELECT
    *,
    RANK() OVER (ORDER BY total_sales DESC) AS sales_rank,
    SUM(total_sales) OVER (ORDER BY total_sales DESC)
        / SUM(total_sales) OVER ()          AS cumulative_sales_share
FROM product_agg;

-- ---------------------------------------------------------------------------
-- vw_shipping_performance: ship-mode level delivery and cost efficiency.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_shipping_performance AS
SELECT
    ship_mode,
    COUNT(*)                                            AS line_items,
    ROUND(AVG(delivery_days), 2)                        AS avg_delivery_days,
    ROUND(AVG(CASE WHEN late_delivery THEN 1 ELSE 0 END), 4) AS late_delivery_rate,
    ROUND(SUM(shipping_cost), 2)                        AS total_shipping_cost,
    ROUND(AVG(shipping_percentage), 4)                  AS avg_shipping_cost_pct
FROM superstore_orders
GROUP BY ship_mode;

-- ---------------------------------------------------------------------------
-- vw_regional_market_matrix: region x market sales/profit cross-tab,
-- the source view for the Power BI regional heatmap visual.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_regional_market_matrix AS
SELECT
    market,
    region,
    country,
    SUM(sales)  AS total_sales,
    SUM(profit) AS total_profit,
    COUNT(DISTINCT order_id) AS order_count
FROM superstore_orders
GROUP BY market, region, country;
