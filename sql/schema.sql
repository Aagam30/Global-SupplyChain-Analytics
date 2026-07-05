-- =============================================================================
-- SupplyChainX :: schema.sql
-- PostgreSQL-compatible schema for the featured Global Superstore dataset.
-- Load data/processed/featured_superstore.csv into this table (e.g. via
-- \copy in psql, or any ETL tool) before running views.sql / the query files.
-- =============================================================================

DROP TABLE IF EXISTS superstore_orders CASCADE;

CREATE TABLE superstore_orders (
    row_id                   INTEGER PRIMARY KEY,
    order_id                 VARCHAR(50)     NOT NULL,
    order_date               DATE            NOT NULL,
    ship_date                DATE            NOT NULL,
    ship_mode                VARCHAR(50),
    customer_id              VARCHAR(50),
    customer_name            TEXT,
    segment                  VARCHAR(50),
    city                     TEXT,
    state                    TEXT,
    country                  TEXT,
    postal_code              INTEGER,
    market                   VARCHAR(20),
    region                   VARCHAR(50),
    product_id               VARCHAR(50),
    category                 VARCHAR(50),
    sub_category              VARCHAR(50),
    product_name             TEXT,

    -- Core measures
    sales                    NUMERIC(12, 2)  NOT NULL,
    quantity                 INTEGER         NOT NULL,
    discount                 NUMERIC(5, 4),
    profit                   NUMERIC(12, 2)  NOT NULL,
    shipping_cost            NUMERIC(12, 2),
    order_priority           VARCHAR(20),

    -- Engineered features (produced by python/feature_engineering.py)
    delivery_days            INTEGER,
    late_delivery            BOOLEAN,
    fast_shipping            BOOLEAN,
    shipping_category        VARCHAR(20),
    profit_margin            NUMERIC(8, 4),
    is_profitable            BOOLEAN,
    loss_order                BOOLEAN,
    average_item_price       NUMERIC(12, 2),
    shipping_percentage      NUMERIC(8, 4),
    discount_band            VARCHAR(20),
    high_discount            BOOLEAN,
    demand_level             VARCHAR(20),
    season                   VARCHAR(10),
    weekend_order            BOOLEAN,
    order_year               INTEGER,
    order_month              INTEGER,
    order_quarter             INTEGER,
    order_week                 INTEGER,
    order_year_month           VARCHAR(10),
    order_year_quarter          VARCHAR(10),
    customer_lifetime_sales     NUMERIC(14, 2),
    customer_order_count        INTEGER,
    product_sales                NUMERIC(14, 2),
    product_profit                NUMERIC(14, 2),
    region_sales                   NUMERIC(14, 2),
    market_sales                    NUMERIC(14, 2)
);

COMMENT ON TABLE superstore_orders IS
    'Cleaned and feature-engineered Global Superstore order line items, one row per Row ID.';
