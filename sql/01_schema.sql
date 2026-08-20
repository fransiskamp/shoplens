-- ============================================================
-- SHOPLENS DATABASE SCHEMA
-- Consumer Intelligence & E-Commerce Analytics
-- ============================================================

DROP TABLE IF EXISTS fact_product_snapshot CASCADE;
DROP TABLE IF EXISTS dim_product CASCADE;
DROP TABLE IF EXISTS dim_seller CASCADE;
DROP TABLE IF EXISTS dim_category CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;


-- ============================================================
-- DIMENSION: DATE
-- ============================================================

CREATE TABLE dim_date (
    date_key        INTEGER PRIMARY KEY,
    full_date       DATE NOT NULL UNIQUE,
    year            INTEGER NOT NULL,
    month           INTEGER NOT NULL,
    month_name      VARCHAR(20) NOT NULL,
    day             INTEGER NOT NULL,
    day_name        VARCHAR(20) NOT NULL,
    week_of_year    INTEGER NOT NULL,
    quarter         INTEGER NOT NULL
);


-- ============================================================
-- DIMENSION: CATEGORY
-- ============================================================

CREATE TABLE dim_category (
    category_key    SERIAL PRIMARY KEY,
    cat_id          VARCHAR(100),
    category_name   TEXT NOT NULL,
    UNIQUE(cat_id)
);


-- ============================================================
-- DIMENSION: SELLER
-- ============================================================

CREATE TABLE dim_seller (
    seller_key          SERIAL PRIMARY KEY,

    shop_id             VARCHAR(100) NOT NULL UNIQUE,

    shop_name           TEXT,

    shop_location       TEXT,

    shop_rating         NUMERIC(5,2),

    shop_response_rate  NUMERIC(5,2),

    shop_follower_count BIGINT,

    shop_item_count     INTEGER,

    is_official_shop    BOOLEAN,

    is_shopee_verified  BOOLEAN,

    is_individual_seller BOOLEAN,

    is_mart             BOOLEAN
);


-- ============================================================
-- DIMENSION: PRODUCT
-- ============================================================

CREATE TABLE dim_product (

    product_key        SERIAL PRIMARY KEY,

    item_id            VARCHAR(100) NOT NULL UNIQUE,

    shop_id            VARCHAR(100),

    title              TEXT NOT NULL,

    brand              TEXT,

    condition          VARCHAR(50),

    currency           VARCHAR(10),

    category_key       INTEGER,

    product_url        TEXT,

    is_adult           BOOLEAN,

    is_pre_order       BOOLEAN,

    is_service_by_shopee BOOLEAN,

    created_at         TIMESTAMP,

    CONSTRAINT fk_product_category
        FOREIGN KEY (category_key)
        REFERENCES dim_category(category_key)
);


-- ============================================================
-- FACT: PRODUCT SNAPSHOT
-- ============================================================

CREATE TABLE fact_product_snapshot (

    snapshot_key       BIGSERIAL PRIMARY KEY,

    product_key        INTEGER NOT NULL,

    seller_key         INTEGER,

    date_key           INTEGER NOT NULL,

    price              NUMERIC(18,2),

    price_min          NUMERIC(18,2),

    price_max          NUMERIC(18,2),

    original_price     NUMERIC(18,2),

    discount           NUMERIC(8,2),

    effective_price    NUMERIC(18,2),

    price_range        NUMERIC(18,2),

    rating_avg         NUMERIC(5,2),

    rating_count       BIGINT,

    comment_count      BIGINT,

    liked_count        BIGINT,

    review_engagement  BIGINT,

    is_free_shipping   BOOLEAN,

    shipping_fee_min   NUMERIC(18,2),

    models_count       INTEGER,

    CONSTRAINT fk_snapshot_product
        FOREIGN KEY (product_key)
        REFERENCES dim_product(product_key),

    CONSTRAINT fk_snapshot_seller
        FOREIGN KEY (seller_key)
        REFERENCES dim_seller(seller_key),

    CONSTRAINT fk_snapshot_date
        FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);


-- ============================================================
-- INDEXES
-- ============================================================

CREATE INDEX idx_product_shop
ON dim_product(shop_id);


CREATE INDEX idx_product_category
ON dim_product(category_key);


CREATE INDEX idx_snapshot_product
ON fact_product_snapshot(product_key);


CREATE INDEX idx_snapshot_seller
ON fact_product_snapshot(seller_key);


CREATE INDEX idx_snapshot_date
ON fact_product_snapshot(date_key);


CREATE INDEX idx_snapshot_price
ON fact_product_snapshot(effective_price);


CREATE INDEX idx_snapshot_product_date
ON fact_product_snapshot(product_key, date_key);


-- ============================================================
-- DATA QUALITY CONSTRAINTS
-- ============================================================

ALTER TABLE fact_product_snapshot
ADD CONSTRAINT chk_effective_price_positive
CHECK (
    effective_price IS NULL
    OR effective_price >= 0
);


ALTER TABLE fact_product_snapshot
ADD CONSTRAINT chk_rating_valid
CHECK (
    rating_avg IS NULL
    OR rating_avg BETWEEN 0 AND 5
);


ALTER TABLE fact_product_snapshot
ADD CONSTRAINT chk_discount_valid
CHECK (
    discount IS NULL
    OR discount BETWEEN 0 AND 100
);


-- ============================================================
-- END OF SCHEMA
-- ============================================================