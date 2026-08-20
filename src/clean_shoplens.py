from pathlib import Path
import pandas as pd


# ============================================================
# SHOPLENS - DATA CLEANING
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[1]

RAW_FILE = ROOT_DIR / "data" / "raw" / "shoplens_products.csv"

OUTPUT_DIR = ROOT_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "shoplens_products_clean.csv"


# ============================================================
# HELPERS
# ============================================================

def clean_text(series):
    """
    Normalize whitespace and convert empty strings to NA.
    """
    return (
        series.astype("string")
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
        .replace("", pd.NA)
    )


def clean_numeric(series):
    """
    Convert values to numeric.
    """
    return pd.to_numeric(series, errors="coerce")


# ============================================================
# LOAD DATA
# ============================================================

print("=" * 60)
print("SHOPLENS - DATA CLEANING")
print("=" * 60)

print("\n[1/7] Loading raw dataset...")
print(f"File: {RAW_FILE}")

if not RAW_FILE.exists():
    raise FileNotFoundError(
        f"Raw dataset not found: {RAW_FILE}"
    )

df = pd.read_csv(
    RAW_FILE,
    encoding="utf-8-sig"
)

print(f"Raw shape: {df.shape}")
print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")


# ============================================================
# REQUIRED COLUMNS
# ============================================================

print("\n[2/7] Validating required columns...")

required_columns = [
    "product_id",
    "product_name",
    "brand",
    "gender",
    "category",
    "subcategory",
    "description",
    "material",
    "color",
    "size",
    "price",
    "rating",
    "review_count",
    "availability",
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

print("Required columns: OK")


# ============================================================
# CLEAN TEXT COLUMNS
# ============================================================

print("\n[3/7] Cleaning text columns...")

text_columns = [
    "product_id",
    "product_name",
    "brand",
    "gender",
    "category",
    "subcategory",
    "description",
    "material",
    "color",
    "size",
    "availability",
]

for column in text_columns:
    df[column] = clean_text(df[column])

print(f"Text columns cleaned: {len(text_columns)}")


# ============================================================
# CLEAN NUMERIC COLUMNS
# ============================================================

print("\n[4/7] Cleaning numeric columns...")

numeric_columns = [
    "price",
    "rating",
    "review_count",
]

for column in numeric_columns:
    df[column] = clean_numeric(df[column])

print(f"Numeric columns cleaned: {len(numeric_columns)}")


# ============================================================
# VALIDATION
# ============================================================

print("\n[5/7] Validating dataset...")

# ------------------------------------------------------------
# Product ID
# ------------------------------------------------------------

missing_product_id = df["product_id"].isna().sum()

if missing_product_id > 0:
    raise ValueError(
        f"Found {missing_product_id} products without product_id."
    )

duplicate_ids = df["product_id"].duplicated().sum()

if duplicate_ids > 0:
    raise ValueError(
        f"Found {duplicate_ids} duplicate product IDs."
    )


# ------------------------------------------------------------
# Product Name
# ------------------------------------------------------------

missing_product_name = df["product_name"].isna().sum()

if missing_product_name > 0:
    raise ValueError(
        f"Found {missing_product_name} products without product_name."
    )


# ------------------------------------------------------------
# Price
# ------------------------------------------------------------

invalid_prices = (
    df["price"].isna()
    | df["price"].le(0)
).sum()

if invalid_prices > 0:
    raise ValueError(
        f"Found {invalid_prices} invalid prices."
    )


# ------------------------------------------------------------
# Rating
# ------------------------------------------------------------

invalid_ratings = (
    df["rating"].isna()
    | ~df["rating"].between(0, 5)
).sum()

if invalid_ratings > 0:
    raise ValueError(
        f"Found {invalid_ratings} ratings outside 0-5."
    )


# ------------------------------------------------------------
# Review Count
# ------------------------------------------------------------

invalid_review_count = (
    df["review_count"].isna()
    | df["review_count"].lt(0)
).sum()

if invalid_review_count > 0:
    raise ValueError(
        f"Found {invalid_review_count} invalid review counts."
    )


# ------------------------------------------------------------
# Categorical Required Fields
# ------------------------------------------------------------

categorical_required = [
    "brand",
    "gender",
    "category",
    "subcategory",
    "material",
    "color",
    "size",
    "availability",
]

missing_categorical = {}

for column in categorical_required:
    missing_count = df[column].isna().sum()

    if missing_count > 0:
        missing_categorical[column] = missing_count

if missing_categorical:
    raise ValueError(
        f"Missing categorical values: {missing_categorical}"
    )


print("Validation: OK")


# ============================================================
# DATASET QUALITY REPORT
# ============================================================

print("\n[6/7] Dataset quality report...")

print(f"Rows                  : {len(df):,}")
print(f"Columns               : {len(df.columns)}")
print(f"Duplicate product IDs : {duplicate_ids}")
print(f"Missing product IDs   : {missing_product_id}")
print(f"Invalid prices        : {invalid_prices}")
print(f"Invalid ratings       : {invalid_ratings}")
print(f"Invalid review count  : {invalid_review_count}")


# ------------------------------------------------------------
# Category Distribution
# ------------------------------------------------------------

print("\nCategory distribution:")

print(
    df["category"]
    .value_counts(dropna=False)
    .to_string()
)


# ------------------------------------------------------------
# Subcategory Distribution
# ------------------------------------------------------------

print("\nSubcategory distribution:")

print(
    df["subcategory"]
    .value_counts(dropna=False)
    .to_string()
)


# ------------------------------------------------------------
# Brand Distribution
# ------------------------------------------------------------

print("\nBrand distribution:")

print(
    df["brand"]
    .value_counts(dropna=False)
    .to_string()
)


# ------------------------------------------------------------
# Gender Distribution
# ------------------------------------------------------------

print("\nGender distribution:")

print(
    df["gender"]
    .value_counts(dropna=False)
    .to_string()
)


# ============================================================
# SAVE CLEAN DATASET
# ============================================================

print("\n[7/7] Saving cleaned dataset...")

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nSaved to:")
print(OUTPUT_FILE)


# ============================================================
# PREVIEW
# ============================================================

print("\nFinal dataset preview:")

print(
    df.head(5).to_string(index=False)
)


print("\nFinal shape:", df.shape)


# ============================================================
# NUMERIC STATISTICS
# ============================================================

print("\nPrice statistics:")

print(
    df["price"]
    .describe()
    .to_string()
)


print("\nRating statistics:")

print(
    df["rating"]
    .describe()
    .to_string()
)


print("\nReview count statistics:")

print(
    df["review_count"]
    .describe()
    .to_string()
)


print("\n" + "=" * 60)
print("CLEANING COMPLETED SUCCESSFULLY")
print("=" * 60)