from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler


# ============================================================
# SHOPLENS - FEATURE ENGINEERING
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "shoplens_products_clean.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_PATH = (
    OUTPUT_DIR
    / "shoplens_features.csv"
)


# ============================================================
# HELPERS
# ============================================================

def normalize_minmax(series):
    """
    Normalize a numeric series to 0-1.
    """

    series = series.fillna(0)

    scaler = MinMaxScaler()

    return scaler.fit_transform(
        series.to_numpy().reshape(-1, 1)
    ).ravel()


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("SHOPLENS - FEATURE ENGINEERING")
    print("=" * 70)

    # ========================================================
    # 1. LOAD DATA
    # ========================================================

    print("\n[1/6] Loading cleaned dataset...")

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Input dataset not found:\n{INPUT_PATH}"
        )

    df = pd.read_csv(
        INPUT_PATH,
        encoding="utf-8-sig"
    )

    print(f"Shape: {df.shape}")
    print(f"Rows : {len(df):,}")

    # ========================================================
    # 2. VALIDATE REQUIRED COLUMNS
    # ========================================================

    print("\n[2/6] Validating feature columns...")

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

    # ========================================================
    # 3. TEXT FEATURES
    # ========================================================

    print("\n[3/6] Preparing text features...")

    text_features = [
        "product_name",
        "brand",
        "gender",
        "category",
        "subcategory",
        "description",
        "material",
        "color",
        "size",
    ]

    for column in text_features:
        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    # Combined text feature for recommendation model.
    #
    # Product name receives the strongest semantic signal
    # through the recommendation model's TF-IDF weighting.
    df["combined_text"] = (
        df["product_name"] + " "
        + df["brand"] + " "
        + df["gender"] + " "
        + df["category"] + " "
        + df["subcategory"] + " "
        + df["description"] + " "
        + df["material"] + " "
        + df["color"] + " "
        + df["size"]
    )

    # ========================================================
    # 4. RATING + REVIEW FEATURES
    # ========================================================

    print("\n[4/6] Creating rating and review features...")

    # --------------------------------------------------------
    # RATING
    # --------------------------------------------------------

    df["rating"] = pd.to_numeric(
        df["rating"],
        errors="coerce"
    ).fillna(0)

    df["rating_score"] = normalize_minmax(
        df["rating"]
    )

    # --------------------------------------------------------
    # REVIEW COUNT
    # --------------------------------------------------------

    df["review_count"] = pd.to_numeric(
        df["review_count"],
        errors="coerce"
    ).fillna(0)

    # Log transformation prevents products with extremely
    # large review counts from dominating the score.
    df["log_review_count"] = np.log1p(
        df["review_count"]
    )

    df["review_score"] = normalize_minmax(
        df["log_review_count"]
    )

    # ========================================================
    # 5. PRICE + POPULARITY FEATURES
    # ========================================================

    print("\n[5/6] Creating price and popularity features...")

    # --------------------------------------------------------
    # PRICE
    # --------------------------------------------------------

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    ).fillna(0)

    df["log_price"] = np.log1p(
        df["price"].clip(lower=0)
    )

    price_normalized = normalize_minmax(
        df["log_price"]
    )

    # Higher score = cheaper product.
    df["price_score"] = (
        1 - price_normalized
    )

    # --------------------------------------------------------
    # POPULARITY
    # --------------------------------------------------------

    df["popularity_score"] = (
        0.6 * df["rating_score"]
        + 0.4 * df["review_score"]
    )

    # --------------------------------------------------------
    # AVAILABILITY
    # --------------------------------------------------------

    df["availability_score"] = (
        df["availability"]
        .str.lower()
        .str.strip()
        .eq("tersedia")
        .astype(int)
    )

    # ========================================================
    # 6. SAVE FEATURES
    # ========================================================

    print("\n[6/6] Saving feature dataset...")

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"\nOutput: {OUTPUT_PATH}"
    )

    print(
        f"Shape : {df.shape}"
    )

    new_features = [
        "combined_text",
        "rating_score",
        "log_review_count",
        "review_score",
        "log_price",
        "price_score",
        "popularity_score",
        "availability_score",
    ]

    print("\nNew features:")

    for feature in new_features:
        print(f"- {feature}")

    # ========================================================
    # PREVIEW
    # ========================================================

    print("\nFeature preview:")

    preview_columns = [
        "product_id",
        "product_name",
        "category",
        "subcategory",
        "price",
        "rating",
        "review_count",
        "rating_score",
        "review_score",
        "price_score",
        "popularity_score",
        "availability_score",
    ]

    print(
        df[preview_columns]
        .head(10)
        .to_string(index=False)
    )

    print("\n" + "=" * 70)
    print("FEATURE ENGINEERING COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()