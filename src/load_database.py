import os
import re
import math
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime


# ============================================================
# CONFIGURATION
# ============================================================

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "shoplens",
    "user": "postgres",
    "password": os.getenv("SHOPLENS_DB_PASSWORD", "postgres"),
}

CSV_PATH = "data/processed/shoplens_products.csv"

BATCH_SIZE = 1000


# ============================================================
# HELPERS
# ============================================================

def clean_value(value):
    """Convert pandas NaN/NaT to Python None."""
    if pd.isna(value):
        return None

    return value


def clean_int(value):
    value = clean_value(value)

    if value is None:
        return None

    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def clean_float(value):
    value = clean_value(value)

    if value is None:
        return None

    try:
        value = float(value)

        if math.isnan(value) or math.isinf(value):
            return None

        return value

    except (ValueError, TypeError):
        return None


def clean_bool(value):
    value = clean_value(value)

    if value is None:
        return None

    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float)):
        return bool(value)

    value = str(value).strip().lower()

    if value in ("true", "1", "yes"):
        return True

    if value in ("false", "0", "no"):
        return False

    return None


def parse_date(value):
    value = clean_value(value)

    if value is None:
        return None

    try:
        return pd.to_datetime(value).date()
    except Exception:
        return None


def parse_timestamp(value):
    value = clean_value(value)

    if value is None:
        return None

    try:
        return pd.to_datetime(value).to_pydatetime()
    except Exception:
        return None


def parse_category(categories):
    """
    Dataset category format can vary.
    We use the first category as the primary category.
    """

    categories = clean_value(categories)

    if categories is None:
        return "Unknown"

    categories = str(categories).strip()

    if not categories:
        return "Unknown"

    # Try common separators
    parts = re.split(r"[>/|,;]+", categories)

    parts = [
        p.strip()
        for p in parts
        if p.strip()
    ]

    if not parts:
        return "Unknown"

    return parts[-1][:500]


# ============================================================
# DATABASE CONNECTION
# ============================================================

def connect_database():

    print("=" * 70)
    print("SHOPLENS DATABASE LOADER")
    print("=" * 70)

    try:

        conn = psycopg2.connect(**DB_CONFIG)

        print("PostgreSQL connection: OK")
        print(f"Database: {DB_CONFIG['database']}")

        return conn

    except psycopg2.Error as e:

        print("ERROR: Cannot connect to PostgreSQL.")
        print(e)

        print("\nIf your PostgreSQL password is different, run:")
        print(
            '$env:SHOPLENS_DB_PASSWORD="YOUR_PASSWORD"'
        )

        raise


# ============================================================
# LOAD CSV
# ============================================================

def load_csv():

    print("\nLoading cleaned dataset...")

    if not os.path.exists(CSV_PATH):

        raise FileNotFoundError(
            f"Dataset not found: {CSV_PATH}"
        )

    df = pd.read_csv(
        CSV_PATH,
        low_memory=False
    )

    print(f"Records loaded: {len(df):,}")
    print(f"Columns detected: {len(df.columns)}")

    return df


# ============================================================
# INSERT SHOPS
# ============================================================

def insert_shops(cursor, df):

    print("\n[1/4] Loading shops...")

    shop_columns = [
        "shopId",
        "shopName",
        "shopLocation",
        "shopRating",
        "shopResponseRate",
        "shopResponseTime",
        "shopFollowerCount",
        "shopItemCount",
        "shopCreatedAt",
        "isOfficialShop",
        "isShopeeVerified",
        "isIndividualSeller",
        "isMart",
    ]

    shops = (
        df[shop_columns]
        .drop_duplicates(subset=["shopId"])
        .copy()
    )

    values = []

    for _, row in shops.iterrows():

        shop_id = clean_int(row["shopId"])

        if shop_id is None:
            continue

        values.append((
            shop_id,
            clean_value(row["shopName"]),
            clean_value(row["shopLocation"]),
            clean_float(row["shopRating"]),
            clean_float(row["shopResponseRate"]),
            clean_value(row["shopResponseTime"]),
            clean_int(row["shopFollowerCount"]),
            clean_int(row["shopItemCount"]),
            parse_timestamp(row["shopCreatedAt"]),
            clean_bool(row["isOfficialShop"]),
            clean_bool(row["isShopeeVerified"]),
            clean_bool(row["isIndividualSeller"]),
            clean_bool(row["isMart"]),
        ))

    query = """
        INSERT INTO shops (
            shop_id,
            shop_name,
            shop_location,
            shop_rating,
            shop_response_rate,
            shop_response_time,
            shop_follower_count,
            shop_item_count,
            shop_created_at,
            is_official_shop,
            is_shopee_verified,
            is_individual_seller,
            is_mart
        )
        VALUES %s
        ON CONFLICT (shop_id)
        DO NOTHING;
    """

    execute_values(
        cursor,
        query,
        values,
        page_size=BATCH_SIZE
    )

    print(f"Shops inserted: {len(values):,}")


# ============================================================
# INSERT CATEGORIES
# ============================================================

def insert_categories(cursor, df):

    print("\n[2/4] Loading categories...")

    category_names = (
        df["categories"]
        .apply(parse_category)
        .drop_duplicates()
        .tolist()
    )

    values = [
        (index + 1, category)
        for index, category
        in enumerate(category_names)
    ]

    query = """
        INSERT INTO categories (
            category_id,
            category_name
        )
        VALUES %s
        ON CONFLICT (category_id)
        DO NOTHING;
    """

    execute_values(
        cursor,
        query,
        values,
        page_size=BATCH_SIZE
    )

    print(
        f"Categories inserted: {len(values):,}"
    )

    return {
        category: index + 1
        for index, category
        in enumerate(category_names)
    }


# ============================================================
# INSERT PRODUCTS
# ============================================================

def insert_products(cursor, df, category_map):

    print("\n[3/4] Loading products...")

    values = []

    for _, row in df.iterrows():

        item_id = clean_int(row["itemId"])
        shop_id = clean_int(row["shopId"])

        if item_id is None:
            continue

        category_name = parse_category(
            row["categories"]
        )

        category_id = category_map.get(
            category_name
        )

        values.append((
            item_id,
            shop_id,

            clean_value(row["title"]),
            clean_value(row["description"]),

            clean_value(row["status"]),
            clean_value(row["condition"]),

            category_id,

            clean_value(row["brand"]),
            clean_int(row["brandId"]),

            clean_value(row["currency"]),

            clean_float(row["effective_price"]),
            clean_float(row["priceMin"]),
            clean_float(row["priceMax"]),

            clean_float(row["priceBeforeDiscount"]),
            clean_float(row["priceMinBeforeDiscount"]),
            clean_float(row["priceMaxBeforeDiscount"]),

            clean_float(row["discount"]),

            clean_float(row["ratingAvg"]),
            clean_int(row["ratingCount"]),
            clean_int(row["commentCount"]),
            clean_int(row["likedCount"]),

            clean_bool(row["isAdult"]),
            clean_bool(row["isPreOrder"]),

            clean_int(row["estimatedDays"]),

            clean_bool(row["isFreeShipping"]),
            clean_bool(row["isServiceByShopee"]),

            clean_float(row["shippingFeeMin"]),

            clean_int(row["modelsCount"]),

            clean_value(row["productUrl"]),

            parse_timestamp(row["createdAt"]),
        ))

    query = """
        INSERT INTO products (
            item_id,
            shop_id,
            title,
            description,
            status,
            condition,
            category_id,
            brand,
            brand_id,
            currency,
            price,
            price_min,
            price_max,
            price_before_discount,
            price_min_before_discount,
            price_max_before_discount,
            discount,
            rating_avg,
            rating_count,
            comment_count,
            liked_count,
            is_adult,
            is_pre_order,
            estimated_days,
            is_free_shipping,
            is_service_by_shopee,
            shipping_fee_min,
            models_count,
            product_url,
            created_at
        )
        VALUES %s
        ON CONFLICT (item_id)
        DO UPDATE SET
            title = EXCLUDED.title,
            price = EXCLUDED.price,
            rating_avg = EXCLUDED.rating_avg,
            rating_count = EXCLUDED.rating_count;
    """

    for start in range(
        0,
        len(values),
        BATCH_SIZE
    ):

        batch = values[
            start:start + BATCH_SIZE
        ]

        execute_values(
            cursor,
            query,
            batch,
            page_size=BATCH_SIZE
        )

        processed = min(
            start + BATCH_SIZE,
            len(values)
        )

        print(
            f"Products: {processed:,}/{len(values):,}",
            end="\r"
        )

    print()
    print(
        f"Products processed: {len(values):,}"
    )


# ============================================================
# INSERT PRICE SNAPSHOTS
# ============================================================

def insert_price_snapshots(cursor, df):

    print("\n[4/4] Loading price snapshots...")

    values = []

    for _, row in df.iterrows():

        item_id = clean_int(row["itemId"])
        snapshot_date = parse_date(
            row["_snapshot_date"]
        )

        if item_id is None or snapshot_date is None:
            continue

        values.append((
            item_id,
            snapshot_date,

            clean_float(
                row["effective_price"]
            ),

            clean_float(
                row["priceMin"]
            ),

            clean_float(
                row["priceMax"]
            ),

            clean_float(
                row["priceBeforeDiscount"]
            ),

            clean_float(
                row["discount"]
            ),

            clean_float(
                row["shippingFeeMin"]
            ),
        ))

    query = """
        INSERT INTO price_snapshots (
            item_id,
            snapshot_date,
            effective_price,
            price_min,
            price_max,
            price_before_discount,
            discount,
            shipping_fee_min
        )
        VALUES %s
        ON CONFLICT (item_id, snapshot_date)
        DO UPDATE SET
            effective_price =
                EXCLUDED.effective_price,
            price_min =
                EXCLUDED.price_min,
            price_max =
                EXCLUDED.price_max,
            discount =
                EXCLUDED.discount;
    """

    for start in range(
        0,
        len(values),
        BATCH_SIZE
    ):

        batch = values[
            start:start + BATCH_SIZE
        ]

        execute_values(
            cursor,
            query,
            batch,
            page_size=BATCH_SIZE
        )

        processed = min(
            start + BATCH_SIZE,
            len(values)
        )

        print(
            f"Snapshots: {processed:,}/{len(values):,}",
            end="\r"
        )

    print()

    print(
        f"Snapshots processed: {len(values):,}"
    )


# ============================================================
# VERIFICATION
# ============================================================

def verify_database(cursor):

    print("\n" + "=" * 70)
    print("DATABASE VERIFICATION")
    print("=" * 70)

    tables = [
        "categories",
        "shops",
        "products",
        "price_snapshots",
    ]

    for table in tables:

        cursor.execute(
            f"SELECT COUNT(*) FROM {table};"
        )

        count = cursor.fetchone()[0]

        print(
            f"{table:<20}: {count:>10,} rows"
        )


    print("\nSample products:")

    cursor.execute("""
        SELECT
            item_id,
            title,
            price,
            rating_avg,
            rating_count
        FROM products
        ORDER BY rating_count DESC NULLS LAST
        LIMIT 5;
    """)

    for row in cursor.fetchall():

        print(
            f"  {row[0]} | "
            f"{str(row[1])[:45]} | "
            f"Rp {row[2]} | "
            f"Rating {row[3]} | "
            f"Reviews {row[4]}"
        )


# ============================================================
# MAIN
# ============================================================

def main():

    conn = None

    try:

        df = load_csv()

        conn = connect_database()

        cursor = conn.cursor()

        # IMPORTANT:
        # Categories must exist before products.
        insert_shops(
            cursor,
            df
        )

        category_map = insert_categories(
            cursor,
            df
        )

        insert_products(
            cursor,
            df,
            category_map
        )

        insert_price_snapshots(
            cursor,
            df
        )

        conn.commit()

        verify_database(cursor)

        cursor.close()

        print("\n" + "=" * 70)
        print("SHOPLENS DATABASE LOAD COMPLETED")
        print("=" * 70)

    except Exception as e:

        if conn:
            conn.rollback()

        print("\nDATABASE LOAD FAILED")
        print(str(e))

        raise

    finally:

        if conn:
            conn.close()


if __name__ == "__main__":
    main()