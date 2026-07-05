-- =============================================================================
-- SupplyChainX :: indexes.sql
-- Indexes tuned for the query patterns used in business_queries.sql,
-- analytics_queries.sql, and the Power BI DirectQuery/import model.
-- Run after schema.sql and after the initial bulk load, since building
-- indexes before a large \copy load is slower than building them after.
-- =============================================================================

CREATE INDEX IF NOT EXISTS idx_orders_region        ON superstore_orders (region);
CREATE INDEX IF NOT EXISTS idx_orders_market         ON superstore_orders (market);
CREATE INDEX IF NOT EXISTS idx_orders_category       ON superstore_orders (category);
CREATE INDEX IF NOT EXISTS idx_orders_sub_category   ON superstore_orders (sub_category);
CREATE INDEX IF NOT EXISTS idx_orders_order_date     ON superstore_orders (order_date);
CREATE INDEX IF NOT EXISTS idx_orders_customer       ON superstore_orders (customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_product        ON superstore_orders (product_id);
CREATE INDEX IF NOT EXISTS idx_orders_ship_mode      ON superstore_orders (ship_mode);
CREATE INDEX IF NOT EXISTS idx_orders_segment        ON superstore_orders (segment);
CREATE INDEX IF NOT EXISTS idx_orders_country        ON superstore_orders (country);

-- Composite index accelerating the common "trend by dimension" query shape
-- (e.g. monthly sales filtered/grouped by region or category).
CREATE INDEX IF NOT EXISTS idx_orders_date_region    ON superstore_orders (order_date, region);
CREATE INDEX IF NOT EXISTS idx_orders_date_category  ON superstore_orders (order_date, category);

-- Partial index for the loss-making-orders drill-down query, which only
-- ever scans profit < 0 rows.
CREATE INDEX IF NOT EXISTS idx_orders_loss_making
    ON superstore_orders (product_name, category)
    WHERE profit < 0;
