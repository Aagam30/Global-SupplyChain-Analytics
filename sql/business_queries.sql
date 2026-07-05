-- =============================================================================
-- SupplyChainX :: business_queries.sql
-- Stakeholder-facing BI queries answering common leadership questions.
-- Run after schema.sql, indexes.sql, and views.sql are applied.
-- =============================================================================

-- 1. Regional sales and profit performance -----------------------------------
SELECT
    region,
    ROUND(SUM(sales), 2)                                    AS total_sales,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2)     AS profit_margin_pct,
    COUNT(DISTINCT order_id)                                AS order_count
FROM superstore_orders
GROUP BY region
ORDER BY total_sales DESC;

-- 2. Category / sub-category profitability ranking ---------------------------
SELECT
    category,
    sub_category,
    ROUND(SUM(sales), 2)      AS total_sales,
    ROUND(SUM(profit), 2)     AS total_profit,
    ROUND(AVG(discount) * 100, 2) AS avg_discount_pct
FROM superstore_orders
GROUP BY category, sub_category
ORDER BY total_profit DESC;

-- 3. Shipping mode efficiency --------------------------------------------------
SELECT
    ship_mode,
    COUNT(*)                                   AS line_items,
    ROUND(AVG(delivery_days), 2)               AS avg_delivery_days,
    ROUND(SUM(shipping_cost), 2)               AS total_shipping_cost,
    ROUND(AVG(shipping_percentage) * 100, 2)   AS avg_shipping_cost_pct
FROM superstore_orders
GROUP BY ship_mode
ORDER BY avg_delivery_days;

-- 4. Top 10 customers by lifetime value ---------------------------------------
SELECT
    customer_name,
    segment,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(sales), 2)     AS total_sales,
    ROUND(SUM(profit), 2)    AS total_profit
FROM superstore_orders
GROUP BY customer_name, segment
ORDER BY total_sales DESC
LIMIT 10;

-- 5. Discount impact on profitability -----------------------------------------
SELECT
    discount_band,
    COUNT(*)                            AS items,
    ROUND(AVG(profit_margin) * 100, 2)  AS avg_profit_margin_pct,
    ROUND(SUM(profit), 2)               AS total_profit
FROM superstore_orders
GROUP BY discount_band
ORDER BY discount_band;

-- 6. Monthly sales trend --------------------------------------------------------
SELECT
    order_year_month,
    ROUND(SUM(sales), 2)     AS monthly_sales,
    ROUND(SUM(profit), 2)    AS monthly_profit,
    COUNT(DISTINCT order_id) AS orders
FROM superstore_orders
GROUP BY order_year_month
ORDER BY order_year_month;

-- 7. Loss-making products (negative profit) -----------------------------------
SELECT
    product_name,
    category,
    region,
    ROUND(SUM(sales), 2)          AS total_sales,
    ROUND(SUM(profit), 2)         AS total_profit,
    ROUND(AVG(discount) * 100, 2) AS avg_discount_pct
FROM superstore_orders
WHERE profit < 0
GROUP BY product_name, category, region
ORDER BY total_profit ASC
LIMIT 20;

-- 8. Order priority vs delivery performance -----------------------------------
SELECT
    order_priority,
    ship_mode,
    ROUND(AVG(delivery_days), 2) AS avg_delivery_days,
    COUNT(*)                     AS line_items
FROM superstore_orders
GROUP BY order_priority, ship_mode
ORDER BY order_priority, avg_delivery_days;

-- 9. Market-level scorecard (uses vw_regional_market_matrix) ------------------
SELECT
    market,
    ROUND(SUM(total_sales), 2)  AS market_sales,
    ROUND(SUM(total_profit), 2) AS market_profit,
    SUM(order_count)            AS market_orders
FROM vw_regional_market_matrix
GROUP BY market
ORDER BY market_sales DESC;

-- 10. Customer segment mix by category -----------------------------------------
SELECT
    segment,
    category,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    COUNT(DISTINCT customer_id) AS distinct_customers
FROM superstore_orders
GROUP BY segment, category
ORDER BY segment, total_sales DESC;

-- 11. Year-over-year sales growth -----------------------------------------------
WITH yearly AS (
    SELECT order_year, SUM(sales) AS total_sales
    FROM superstore_orders
    GROUP BY order_year
)
SELECT
    order_year,
    total_sales,
    LAG(total_sales) OVER (ORDER BY order_year)                          AS prior_year_sales,
    ROUND(
        (total_sales - LAG(total_sales) OVER (ORDER BY order_year))
        / NULLIF(LAG(total_sales) OVER (ORDER BY order_year), 0) * 100, 2
    )                                                                    AS yoy_growth_pct
FROM yearly
ORDER BY order_year;

-- 12. High-discount orders that are still profitable (pricing edge cases) -----
SELECT
    order_id,
    product_name,
    discount,
    profit_margin,
    sales,
    profit
FROM superstore_orders
WHERE high_discount = TRUE AND is_profitable = TRUE
ORDER BY discount DESC
LIMIT 25;
