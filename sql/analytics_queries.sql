-- =============================================================================
-- SupplyChainX :: analytics_queries.sql
-- Advanced analytical queries: window functions, CTEs, ranking, running
-- totals, cohort/segmentation logic. Intended for analysts and the
-- Power BI semantic model's DirectQuery scenarios.
-- =============================================================================

-- 1. Running total (cumulative) monthly sales, using a window function -------
SELECT
    order_year_month,
    SUM(sales) AS monthly_sales,
    SUM(SUM(sales)) OVER (ORDER BY order_year_month) AS running_total_sales
FROM superstore_orders
GROUP BY order_year_month
ORDER BY order_year_month;

-- 2. Top 5 products per category by sales, using RANK() ----------------------
WITH product_sales AS (
    SELECT
        category,
        product_name,
        SUM(sales) AS total_sales,
        RANK() OVER (PARTITION BY category ORDER BY SUM(sales) DESC) AS rank_in_category
    FROM superstore_orders
    GROUP BY category, product_name
)
SELECT category, product_name, total_sales, rank_in_category
FROM product_sales
WHERE rank_in_category <= 5
ORDER BY category, rank_in_category;

-- 3. Customer segmentation via RFM-style quartiles (recency, frequency, monetary)
WITH customer_metrics AS (
    SELECT
        customer_id,
        customer_name,
        MAX(order_date)          AS last_order_date,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(sales)                AS monetary
    FROM superstore_orders
    GROUP BY customer_id, customer_name
),
scored AS (
    SELECT
        *,
        NTILE(4) OVER (ORDER BY last_order_date) AS recency_score,
        NTILE(4) OVER (ORDER BY frequency)        AS frequency_score,
        NTILE(4) OVER (ORDER BY monetary)         AS monetary_score
    FROM customer_metrics
)
SELECT
    customer_id,
    customer_name,
    recency_score,
    frequency_score,
    monetary_score,
    (recency_score + frequency_score + monetary_score) AS rfm_total_score
FROM scored
ORDER BY rfm_total_score DESC
LIMIT 50;

-- 4. Month-over-month profit change per region --------------------------------
WITH monthly_region AS (
    SELECT
        region,
        order_year_month,
        SUM(profit) AS monthly_profit
    FROM superstore_orders
    GROUP BY region, order_year_month
)
SELECT
    region,
    order_year_month,
    monthly_profit,
    monthly_profit - LAG(monthly_profit) OVER (
        PARTITION BY region ORDER BY order_year_month
    ) AS profit_change_mom
FROM monthly_region
ORDER BY region, order_year_month;

-- 5. Pareto / ABC analysis: cumulative sales share per product ----------------
WITH product_totals AS (
    SELECT product_name, SUM(sales) AS total_sales
    FROM superstore_orders
    GROUP BY product_name
),
ranked AS (
    SELECT
        product_name,
        total_sales,
        SUM(total_sales) OVER (ORDER BY total_sales DESC) AS running_sales,
        SUM(total_sales) OVER ()                            AS grand_total_sales
    FROM product_totals
)
SELECT
    product_name,
    total_sales,
    ROUND(running_sales / grand_total_sales, 4) AS cumulative_share,
    CASE
        WHEN running_sales / grand_total_sales <= 0.80 THEN 'A'
        WHEN running_sales / grand_total_sales <= 0.95 THEN 'B'
        ELSE 'C'
    END AS abc_class
FROM ranked
ORDER BY total_sales DESC;

-- 6. Moving average (3-month) of sales, per market -----------------------------
WITH monthly_market AS (
    SELECT market, order_year_month, SUM(sales) AS monthly_sales
    FROM superstore_orders
    GROUP BY market, order_year_month
)
SELECT
    market,
    order_year_month,
    monthly_sales,
    ROUND(
        AVG(monthly_sales) OVER (
            PARTITION BY market
            ORDER BY order_year_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2
    ) AS moving_avg_3mo
FROM monthly_market
ORDER BY market, order_year_month;

-- 7. First and last order date per customer (cohort entry/exit points) --------
SELECT
    customer_id,
    customer_name,
    MIN(order_date) AS first_order_date,
    MAX(order_date) AS last_order_date,
    COUNT(DISTINCT order_id) AS total_orders
FROM superstore_orders
GROUP BY customer_id, customer_name
ORDER BY first_order_date;

-- 8. Percentage of total sales contributed by each region within its market --
SELECT
    market,
    region,
    SUM(sales) AS region_sales,
    ROUND(
        SUM(sales) / SUM(SUM(sales)) OVER (PARTITION BY market) * 100, 2
    ) AS pct_of_market_sales
FROM superstore_orders
GROUP BY market, region
ORDER BY market, pct_of_market_sales DESC;

-- 9. Delivery performance percentile ranking by ship mode ----------------------
SELECT
    ship_mode,
    order_id,
    delivery_days,
    PERCENT_RANK() OVER (PARTITION BY ship_mode ORDER BY delivery_days) AS delivery_percentile
FROM superstore_orders
ORDER BY ship_mode, delivery_percentile;

-- 10. Quarter-over-quarter sales growth, company-wide ---------------------------
WITH quarterly AS (
    SELECT order_year_quarter, SUM(sales) AS quarterly_sales
    FROM superstore_orders
    GROUP BY order_year_quarter
)
SELECT
    order_year_quarter,
    quarterly_sales,
    ROUND(
        (quarterly_sales - LAG(quarterly_sales) OVER (ORDER BY order_year_quarter))
        / NULLIF(LAG(quarterly_sales) OVER (ORDER BY order_year_quarter), 0) * 100, 2
    ) AS qoq_growth_pct
FROM quarterly
ORDER BY order_year_quarter;
