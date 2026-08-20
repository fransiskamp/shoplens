# ShopLens - Exploratory Data Analysis

import pandas as pd


# ============================================================
# SHOPLENS - DATA EDA
# ============================================================

FILE = "data/processed/shoplens_products_clean.csv"

print("=" * 60)
print("SHOPLENS - DATA EDA")
print("=" * 60)


# ============================================================
# [1] LOAD DATASET
# ============================================================

print("\n[1/10] Loading cleaned dataset...")

df = pd.read_csv(FILE)

print(f"Shape   : {df.shape}")
print(f"Rows    : {len(df):,}")
print(f"Columns : {len(df.columns)}")


# ============================================================
# [2] DATASET INFORMATION
# ============================================================

print("\n[2/10] Dataset columns...")

print("\nColumns:")
for i, column in enumerate(df.columns, start=1):
    print(f"{i:2}. {column}")

print("\nData types:")
print(df.dtypes.to_string())


# ============================================================
# [3] MISSING VALUES
# ============================================================

print("\n[3/10] Missing values...")

missing = df.isna().sum()
missing_pct = (missing / len(df) * 100).round(2)

missing_report = pd.DataFrame({
    "missing": missing,
    "missing_pct": missing_pct
})

missing_report = (
    missing_report[missing_report["missing"] > 0]
    .sort_values("missing", ascending=False)
)

if len(missing_report) == 0:
    print("No missing values.")
else:
    print(missing_report.to_string())


# ============================================================
# [4] DUPLICATE ANALYSIS
# ============================================================

print("\n[4/10] Duplicate analysis...")

duplicate_product_id = df["product_id"].duplicated().sum()
duplicate_product_name = df["product_name"].duplicated().sum()

print(f"Duplicate product_id   : {duplicate_product_id}")
print(f"Duplicate product_name : {duplicate_product_name}")

if duplicate_product_id == 0:
    print("Product ID uniqueness: OK")


# ============================================================
# [5] NUMERIC STATISTICS
# ============================================================

print("\n[5/10] Numeric statistics...")

numeric_cols = [
    "price",
    "rating",
    "review_count"
]

print(
    df[numeric_cols]
    .describe()
    .round(2)
    .to_string()
)


# ============================================================
# [6] CATEGORY & PRODUCT ATTRIBUTE ANALYSIS
# ============================================================

print("\n[6/10] Category and product attribute analysis...")


# ------------------------------------------------------------
# Category
# ------------------------------------------------------------

print("\nCategory distribution:")

category_counts = (
    df["category"]
    .fillna("Unknown")
    .value_counts()
)

print(category_counts.to_string())


# ------------------------------------------------------------
# Subcategory
# ------------------------------------------------------------

print("\nSubcategory distribution:")

subcategory_counts = (
    df["subcategory"]
    .fillna("Unknown")
    .value_counts()
)

print(subcategory_counts.to_string())


# ------------------------------------------------------------
# Gender
# ------------------------------------------------------------

print("\nGender distribution:")

gender_counts = (
    df["gender"]
    .fillna("Unknown")
    .value_counts()
)

print(gender_counts.to_string())


# ------------------------------------------------------------
# Brand
# ------------------------------------------------------------

print("\nBrand distribution:")

brand_counts = (
    df["brand"]
    .fillna("Unknown")
    .value_counts()
)

print(brand_counts.to_string())


# ------------------------------------------------------------
# Material
# ------------------------------------------------------------

print("\nMaterial distribution:")

material_counts = (
    df["material"]
    .fillna("Unknown")
    .value_counts()
)

print(material_counts.to_string())


# ------------------------------------------------------------
# Color
# ------------------------------------------------------------

print("\nColor distribution:")

color_counts = (
    df["color"]
    .fillna("Unknown")
    .value_counts()
)

print(color_counts.to_string())


# ------------------------------------------------------------
# Size
# ------------------------------------------------------------

print("\nSize distribution:")

size_counts = (
    df["size"]
    .fillna("Unknown")
    .value_counts()
)

print(size_counts.to_string())


# ------------------------------------------------------------
# Availability
# ------------------------------------------------------------

print("\nAvailability distribution:")

availability_counts = (
    df["availability"]
    .fillna("Unknown")
    .value_counts()
)

print(availability_counts.to_string())


# ============================================================
# [7] PRICE ANALYSIS
# ============================================================

print("\n[7/10] Price analysis...")

print("\nPrice statistics:")

print(
    df["price"]
    .describe()
    .round(2)
    .to_string()
)


# ------------------------------------------------------------
# Price range
# ------------------------------------------------------------

print("\nPrice distribution:")

price_bins = [
    0,
    500_000,
    1_000_000,
    1_500_000,
    2_000_000,
    2_500_000,
    float("inf")
]

price_labels = [
    "<= Rp500K",
    "Rp500K - Rp1M",
    "Rp1M - Rp1.5M",
    "Rp1.5M - Rp2M",
    "Rp2M - Rp2.5M",
    "> Rp2.5M"
]

df["price_range"] = pd.cut(
    df["price"],
    bins=price_bins,
    labels=price_labels,
    include_lowest=True
)

price_distribution = (
    df["price_range"]
    .value_counts()
    .sort_index()
)

print(price_distribution.to_string())


# ------------------------------------------------------------
# Average price by category
# ------------------------------------------------------------

print("\nAverage price by category:")

avg_price_category = (
    df.groupby("category", observed=True)["price"]
    .agg(["count", "mean", "median"])
    .sort_values("mean", ascending=False)
)

print(
    avg_price_category
    .round(2)
    .to_string()
)


# ------------------------------------------------------------
# Average price by brand
# ------------------------------------------------------------

print("\nAverage price by brand:")

avg_price_brand = (
    df.groupby("brand", observed=True)["price"]
    .agg(["count", "mean", "median"])
    .sort_values("mean", ascending=False)
)

print(
    avg_price_brand
    .round(2)
    .to_string()
)


# ============================================================
# [8] RATING & REVIEW ANALYSIS
# ============================================================

print("\n[8/10] Rating and review analysis...")


# ------------------------------------------------------------
# Rating distribution
# ------------------------------------------------------------

print("\nRating distribution:")

rating_distribution = (
    df["rating"]
    .round(1)
    .value_counts()
    .sort_index()
)

print(rating_distribution.to_string())


# ------------------------------------------------------------
# Average rating by category
# ------------------------------------------------------------

print("\nAverage rating by category:")

rating_category = (
    df.groupby("category", observed=True)["rating"]
    .agg(["count", "mean", "median"])
    .sort_values("mean", ascending=False)
)

print(
    rating_category
    .round(2)
    .to_string()
)


# ------------------------------------------------------------
# Review count statistics
# ------------------------------------------------------------

print("\nReview count statistics:")

print(
    df["review_count"]
    .describe()
    .round(2)
    .to_string()
)


# ------------------------------------------------------------
# Top products by reviews
# ------------------------------------------------------------

print("\nTop 20 products by review count:")

top_reviews = (
    df.nlargest(20, "review_count")
    [
        [
            "product_id",
            "product_name",
            "brand",
            "category",
            "price",
            "rating",
            "review_count"
        ]
    ]
)

print(
    top_reviews
    .to_string(index=False)
)


# ------------------------------------------------------------
# Top products by rating
# ------------------------------------------------------------

print("\nTop 20 products by rating:")

top_rating = (
    df.nlargest(20, "rating")
    [
        [
            "product_id",
            "product_name",
            "brand",
            "category",
            "price",
            "rating",
            "review_count"
        ]
    ]
)

print(
    top_rating
    .to_string(index=False)
)


# ============================================================
# [9] BRAND & CATEGORY PERFORMANCE
# ============================================================

print("\n[9/10] Brand and category performance...")


# ------------------------------------------------------------
# Brand performance
# ------------------------------------------------------------

print("\nBrand performance:")

brand_performance = (
    df.groupby("brand", observed=True)
    .agg(
        products=("product_id", "count"),
        avg_price=("price", "mean"),
        avg_rating=("rating", "mean"),
        avg_reviews=("review_count", "mean")
    )
    .sort_values("products", ascending=False)
)

print(
    brand_performance
    .round(2)
    .to_string()
)


# ------------------------------------------------------------
# Category performance
# ------------------------------------------------------------

print("\nCategory performance:")

category_performance = (
    df.groupby("category", observed=True)
    .agg(
        products=("product_id", "count"),
        avg_price=("price", "mean"),
        avg_rating=("rating", "mean"),
        avg_reviews=("review_count", "mean")
    )
    .sort_values("products", ascending=False)
)

print(
    category_performance
    .round(2)
    .to_string()
)


# ------------------------------------------------------------
# Subcategory performance
# ------------------------------------------------------------

print("\nTop subcategories by average rating:")

subcategory_performance = (
    df.groupby("subcategory", observed=True)
    .agg(
        products=("product_id", "count"),
        avg_price=("price", "mean"),
        avg_rating=("rating", "mean"),
        avg_reviews=("review_count", "mean")
    )
    .sort_values("avg_rating", ascending=False)
)

print(
    subcategory_performance
    .round(2)
    .head(20)
    .to_string()
)


# ============================================================
# [10] RELATIONSHIP ANALYSIS
# ============================================================

print("\n[10/10] Relationship analysis...")


# ------------------------------------------------------------
# Correlation
# ------------------------------------------------------------

print("\nNumeric correlation matrix:")

correlation_cols = [
    "price",
    "rating",
    "review_count"
]

correlation = (
    df[correlation_cols]
    .corr()
    .round(3)
)

print(correlation.to_string())


# ------------------------------------------------------------
# Price vs rating
# ------------------------------------------------------------

print("\nAverage rating by price range:")

rating_by_price = (
    df.groupby("price_range", observed=True)["rating"]
    .agg(["count", "mean", "median"])
)

print(
    rating_by_price
    .round(2)
    .to_string()
)


# ------------------------------------------------------------
# Price vs review count
# ------------------------------------------------------------

print("\nAverage review count by price range:")

reviews_by_price = (
    df.groupby("price_range", observed=True)["review_count"]
    .agg(["count", "mean", "median"])
)

print(
    reviews_by_price
    .round(2)
    .to_string()
)


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("EDA COMPLETED")
print("=" * 60)

print(f"""
Dataset:
- Products            : {len(df):,}
- Columns             : {len(df.columns)}
- Duplicate IDs       : {df["product_id"].duplicated().sum()}
- Missing values      : {df.isna().sum().sum()}
- Price range         : Rp{df["price"].min():,.0f} - Rp{df["price"].max():,.0f}
- Median price        : Rp{df["price"].median():,.0f}
- Mean price          : Rp{df["price"].mean():,.0f}
- Median rating       : {df["rating"].median():.1f}
- Mean rating         : {df["rating"].mean():.2f}
- Median reviews      : {df["review_count"].median():,.0f}
- Mean reviews        : {df["review_count"].mean():,.0f}
- Categories          : {df["category"].nunique()}
- Subcategories       : {df["subcategory"].nunique()}
- Brands              : {df["brand"].nunique()}
""")

print("=" * 60)