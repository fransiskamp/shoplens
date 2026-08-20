from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler


# ============================================================
# SHOPLENS - CONTENT-BASED RECOMMENDATION MODEL V4
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "shoplens_features.csv"
)

OUTPUT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "recommendations_v3.csv"
)

TOP_N = 5


# ============================================================
# TEXT WEIGHTS
# ============================================================

TITLE_WEIGHT = 0.45
DESCRIPTION_WEIGHT = 0.20
SUBCATEGORY_WEIGHT = 0.20
MAIN_CATEGORY_WEIGHT = 0.10
BRAND_WEIGHT = 0.05


# ============================================================
# NUMERIC WEIGHTS
# ============================================================

RATING_WEIGHT = 0.50
PRICE_WEIGHT = 0.30
DISCOUNT_WEIGHT = 0.20

NUMERIC_RERANK_WEIGHT = 0.10


# ============================================================
# HELPER
# ============================================================

def build_text_similarity(
    df,
    column,
    ngram_range=(1, 2),
    min_df=1
):
    """
    Build TF-IDF matrix and calculate cosine similarity.
    """

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=ngram_range,
        min_df=min_df
    )

    matrix = vectorizer.fit_transform(
        df[column]
        .fillna("")
        .astype(str)
    )

    return cosine_similarity(matrix)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("SHOPLENS - CONTENT-BASED RECOMMENDATION MODEL V4")
    print("=" * 70)

    # ========================================================
    # 1. LOAD FEATURE DATASET
    # ========================================================

    print("\n[1/9] Loading feature dataset...")

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Feature dataset not found:\n{INPUT_PATH}\n\n"
            "Run feature_engineering.py terlebih dahulu."
        )

    df = pd.read_csv(INPUT_PATH)

    print(f"Shape: {df.shape}")
    print(f"Rows : {len(df):,}")

    # ========================================================
    # 2. VALIDATE REQUIRED COLUMNS
    # ========================================================

    print("\n[2/9] Validating recommendation columns...")

    required_columns = [
        "product_id",
        "product_name",
        "category",
        "subcategory",
        "brand",
        "description",
        "price",
        "rating",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns:\n"
            + "\n".join(f"- {column}" for column in missing_columns)
        )

    print("Required columns: OK")

    # ========================================================
    # 3. PREPARE TEXT FEATURES
    # ========================================================

    print("\n[3/9] Preparing text features...")

    df["category_main_v3"] = (
        df["category"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    df["category_sub_v3"] = (
        df["subcategory"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    df["title_text_v3"] = (
        df["product_name"]
        .fillna("")
        .astype(str)
    )

    df["description_text_v3"] = (
        df["description"]
        .fillna("")
        .astype(str)
    )

    df["subcategory_text_v3"] = (
        df["category_sub_v3"]
        .fillna("")
        .astype(str)
    )

    df["main_category_text_v3"] = (
        df["category_main_v3"]
        .fillna("")
        .astype(str)
    )

    df["brand_text_v3"] = (
        df["brand"]
        .fillna("")
        .astype(str)
    )

    # ========================================================
    # 4. CALCULATE TEXT SIMILARITIES
    # ========================================================

    print("\n[4/9] Calculating text similarities...")

    print("  - Title similarity...")
    title_similarity = build_text_similarity(
        df,
        "title_text_v3",
        ngram_range=(1, 2)
    )

    print("  - Description similarity...")
    description_similarity = build_text_similarity(
        df,
        "description_text_v3",
        ngram_range=(1, 2)
    )

    print("  - Subcategory similarity...")
    subcategory_similarity = build_text_similarity(
        df,
        "subcategory_text_v3",
        ngram_range=(1, 1)
    )

    print("  - Main category similarity...")
    main_category_similarity = build_text_similarity(
        df,
        "main_category_text_v3",
        ngram_range=(1, 1)
    )

    print("  - Brand similarity...")
    brand_similarity = build_text_similarity(
        df,
        "brand_text_v3",
        ngram_range=(1, 1)
    )

    text_similarity = (
        TITLE_WEIGHT * title_similarity
        + DESCRIPTION_WEIGHT * description_similarity
        + SUBCATEGORY_WEIGHT * subcategory_similarity
        + MAIN_CATEGORY_WEIGHT * main_category_similarity
        + BRAND_WEIGHT * brand_similarity
    )

    # ========================================================
    # 5. PREPARE NUMERIC FEATURES
    # ========================================================

    print("\n[5/9] Preparing numeric features...")

    df["rating"] = pd.to_numeric(
        df["rating"],
        errors="coerce"
    ).fillna(4.5)

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    ).fillna(0)

    # --------------------------------------------------------
    # Rating score
    # --------------------------------------------------------

    scaler = MinMaxScaler()

    df["rating_score"] = scaler.fit_transform(
        df[["rating"]]
    ).ravel()

    # --------------------------------------------------------
    # Price score
    # Harga lebih murah = score lebih tinggi
    # --------------------------------------------------------

    price_normalized = scaler.fit_transform(
        df[["price"]]
    ).ravel()

    df["price_score"] = 1 - price_normalized

    # --------------------------------------------------------
    # Discount score
    # --------------------------------------------------------

    if "discount_score" in df.columns:

        df["discount_score"] = pd.to_numeric(
            df["discount_score"],
            errors="coerce"
        ).fillna(0)

        # Pastikan tetap 0-1
        discount_min = df["discount_score"].min()
        discount_max = df["discount_score"].max()

        if discount_max > discount_min:
            df["discount_score"] = (
                (df["discount_score"] - discount_min)
                / (discount_max - discount_min)
            )
        else:
            df["discount_score"] = 0.0

    else:
        df["discount_score"] = 0.0

    # --------------------------------------------------------
    # Numeric score
    # --------------------------------------------------------

    numeric_score = (
        RATING_WEIGHT * df["rating_score"]
        + PRICE_WEIGHT * df["price_score"]
        + DISCOUNT_WEIGHT * df["discount_score"]
    ).to_numpy()

    # Pastikan 0-1
    numeric_score = np.clip(
        numeric_score,
        0.0,
        1.0
    )

    # ========================================================
    # 6. CATEGORY-AWARE CANDIDATES
    # ========================================================

    print("\n[6/9] Preparing category-aware candidates...")

    recommendations = []

    total_products = len(df)

    for idx in range(total_products):

        source_product_id = df.iloc[idx]["product_id"]
        source_main_category = df.iloc[idx]["category_main_v3"]
        source_subcategory = df.iloc[idx]["category_sub_v3"]

        # ----------------------------------------------------
        # Candidate filtering
        # ----------------------------------------------------

        same_subcategory = (
            df["category_sub_v3"] == source_subcategory
        )

        same_main_category = (
            df["category_main_v3"] == source_main_category
        )

        # Priority 1:
        # Same main category + same subcategory
        candidates = np.where(
            same_subcategory & same_main_category
        )[0]

        candidates = [
            i for i in candidates
            if i != idx
        ]

        # Priority 2:
        # Same main category
        if len(candidates) < TOP_N:

            candidates = np.where(
                same_main_category
            )[0]

            candidates = [
                i for i in candidates
                if i != idx
            ]

        # Priority 3:
        # Entire dataset
        if len(candidates) < TOP_N:

            candidates = [
                i
                for i in range(total_products)
                if i != idx
            ]

        # ====================================================
        # 7. RERANK CANDIDATES
        # ====================================================

        candidate_scores = []

        for candidate in candidates:

            text_score = float(
                text_similarity[idx, candidate]
            )

            numeric_bonus = float(
                numeric_score[candidate]
            )

            # ------------------------------------------------
            # Base score
            # ------------------------------------------------

            base_score = (
                (1 - NUMERIC_RERANK_WEIGHT)
                * text_score
                +
                NUMERIC_RERANK_WEIGHT
                * numeric_bonus
            )

            # ------------------------------------------------
            # Category bonus
            # ------------------------------------------------

            category_bonus = 0.0

            if (
                df.iloc[candidate]["category_main_v3"]
                == source_main_category
            ):
                category_bonus += 0.03

            if (
                df.iloc[candidate]["category_sub_v3"]
                == source_subcategory
            ):
                category_bonus += 0.05

            # ------------------------------------------------
            # Final score
            # ------------------------------------------------

            final_score = base_score + category_bonus

            # ------------------------------------------------
            # IMPORTANT:
            # Normalize/clip final score to 0-1
            # ------------------------------------------------

            final_score = float(
                np.clip(
                    final_score,
                    0.0,
                    1.0
                )
            )

            candidate_scores.append(
                (
                    candidate,
                    final_score
                )
            )

        # ----------------------------------------------------
        # Sort by final score
        # ----------------------------------------------------

        candidate_scores.sort(
            key=lambda x: x[1],
            reverse=True
        )

        top_candidates = candidate_scores[:TOP_N]

        # ====================================================
        # SAVE TOP-N
        # ====================================================

        for rank, (rec_idx, score) in enumerate(
            top_candidates,
            start=1
        ):

            recommendations.append({

                "product_id":
                    source_product_id,

                "product_title":
                    df.iloc[idx]["product_name"],

                "source_brand":
                    df.iloc[idx]["brand"],

                "source_category":
                    source_main_category,

                "source_subcategory":
                    source_subcategory,

                "recommended_product_id":
                    df.iloc[rec_idx]["product_id"],

                "recommended_product":
                    df.iloc[rec_idx]["product_name"],

                "recommended_brand":
                    df.iloc[rec_idx]["brand"],

                "recommended_category":
                    df.iloc[rec_idx]["category_main_v3"],

                "recommended_subcategory":
                    df.iloc[rec_idx]["category_sub_v3"],

                "recommended_price":
                    df.iloc[rec_idx]["price"],

                "recommended_rating":
                    df.iloc[rec_idx]["rating"],

                "similarity_score":
                    round(score, 4),

                "rank":
                    rank
            })

    # ========================================================
    # 8. SAVE RESULT
    # ========================================================

    print("\n[8/9] Saving recommendations...")

    recommendation_df = pd.DataFrame(
        recommendations
    )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    recommendation_df.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nOutput: {OUTPUT_PATH}")
    print(f"Shape : {recommendation_df.shape}")

    # ========================================================
    # 9. VALIDATION + PREVIEW
    # ========================================================

    print("\n[9/9] Validating recommendation output...")

    expected_rows = (
        total_products * TOP_N
    )

    actual_rows = len(
        recommendation_df
    )

    print(
        f"Expected recommendations : "
        f"{expected_rows:,}"
    )

    print(
        f"Actual recommendations   : "
        f"{actual_rows:,}"
    )

    # --------------------------------------------------------
    # Basic validation
    # --------------------------------------------------------

    self_recommendations = (
        recommendation_df["product_id"]
        ==
        recommendation_df["recommended_product_id"]
    ).sum()

    duplicate_pairs = (
        recommendation_df[
            [
                "product_id",
                "recommended_product_id"
            ]
        ]
        .duplicated()
        .sum()
    )

    invalid_scores = (
        (recommendation_df["similarity_score"] < 0)
        |
        (recommendation_df["similarity_score"] > 1)
    ).sum()

    invalid_ranks = (
        ~recommendation_df["rank"].between(
            1,
            TOP_N
        )
    ).sum()

    print(
        f"Self recommendations     : "
        f"{self_recommendations}"
    )

    print(
        f"Duplicate pairs          : "
        f"{duplicate_pairs}"
    )

    print(
        f"Invalid similarity score : "
        f"{invalid_scores}"
    )

    print(
        f"Invalid ranks            : "
        f"{invalid_ranks}"
    )

    # --------------------------------------------------------
    # Preview
    # --------------------------------------------------------

    print("\nRecommendation preview:")

    print(
        recommendation_df[
            [
                "product_title",
                "recommended_product",
                "recommended_category",
                "recommended_subcategory",
                "similarity_score",
                "rank"
            ]
        ]
        .head(10)
        .to_string(index=False)
    )

    # --------------------------------------------------------
    # Similarity statistics
    # --------------------------------------------------------

    print("\nSimilarity statistics:")

    print(
        f"Mean similarity : "
        f"{recommendation_df['similarity_score'].mean():.4f}"
    )

    print(
        f"Minimum         : "
        f"{recommendation_df['similarity_score'].min():.4f}"
    )

    print(
        f"Maximum         : "
        f"{recommendation_df['similarity_score'].max():.4f}"
    )

    # ========================================================
    # COMPLETED
    # ========================================================

    print("\n" + "=" * 70)
    print(
        "RECOMMENDATION MODEL V4 "
        "COMPLETED SUCCESSFULLY"
    )
    print("=" * 70)


if __name__ == "__main__":
    main()