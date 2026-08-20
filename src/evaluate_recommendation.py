from pathlib import Path

import pandas as pd


# ============================================================
# SHOPLENS - RECOMMENDATION EVALUATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PRODUCT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "shoplens_features.csv"
)

RECOMMENDATION_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "recommendations_v3.csv"
)

OUTPUT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "recommendation_evaluation.csv"
)


# ============================================================
# CONFIGURATION
# ============================================================

TOP_K = 5


# ============================================================
# HELPERS
# ============================================================

def validate_columns(df, required_columns, dataset_name):
    """
    Validate required columns in a dataframe.
    """

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{dataset_name} is missing required columns: "
            f"{missing_columns}"
        )


def calculate_category_match(row):
    """
    Check whether recommended product belongs to the
    same main category as the source product.
    """

    return (
        row["source_category"]
        == row["recommended_category"]
    )


def calculate_subcategory_match(row):
    """
    Check whether recommended product belongs to the
    same subcategory as the source product.
    """

    return (
        row["source_subcategory"]
        == row["recommended_subcategory"]
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("SHOPLENS - RECOMMENDATION EVALUATION")
    print("=" * 70)

    # ========================================================
    # 1. LOAD DATA
    # ========================================================

    print("\n[1/5] Loading data...")

    if not PRODUCT_PATH.exists():
        raise FileNotFoundError(
            f"Feature dataset not found:\n{PRODUCT_PATH}"
        )

    if not RECOMMENDATION_PATH.exists():
        raise FileNotFoundError(
            f"Recommendation dataset not found:\n"
            f"{RECOMMENDATION_PATH}"
        )

    products = pd.read_csv(
        PRODUCT_PATH,
        encoding="utf-8-sig"
    )

    recommendations = pd.read_csv(
        RECOMMENDATION_PATH,
        encoding="utf-8-sig"
    )

    print(f"Products        : {len(products):,}")
    print(f"Recommendations : {len(recommendations):,}")

    # ========================================================
    # 2. VALIDATE DATA
    # ========================================================

    print("\n[2/5] Validating evaluation columns...")

    product_columns = [
        "product_id",
        "product_name",
        "brand",
        "category",
        "subcategory",
        "price",
        "rating",
        "review_count",
    ]

    recommendation_columns = [
        "product_id",
        "product_title",
        "source_brand",
        "source_category",
        "source_subcategory",
        "recommended_product_id",
        "recommended_product",
        "recommended_brand",
        "recommended_category",
        "recommended_subcategory",
        "recommended_price",
        "recommended_rating",
        "similarity_score",
        "rank",
    ]

    validate_columns(
        products,
        product_columns,
        "Feature dataset"
    )

    validate_columns(
        recommendations,
        recommendation_columns,
        "Recommendation dataset"
    )

    print("Required columns: OK")

    # ========================================================
    # 3. BASIC RECOMMENDATION VALIDATION
    # ========================================================

    print("\n[3/5] Evaluating recommendation quality...")

    total_products = len(products)
    total_recommendations = len(recommendations)

    expected_recommendations = (
        total_products * TOP_K
    )

    print(
        f"Expected recommendations : "
        f"{expected_recommendations:,}"
    )

    print(
        f"Actual recommendations   : "
        f"{total_recommendations:,}"
    )

    # --------------------------------------------------------
    # SOURCE PRODUCT COVERAGE
    # --------------------------------------------------------

    source_product_ids = set(
        products["product_id"]
        .astype(str)
    )

    recommendation_source_ids = set(
        recommendations["product_id"]
        .astype(str)
    )

    covered_products = (
        source_product_ids
        & recommendation_source_ids
    )

    coverage = (
        len(covered_products)
        / total_products
        if total_products > 0
        else 0
    )

    # --------------------------------------------------------
    # SELF RECOMMENDATION
    # --------------------------------------------------------

    recommendations["is_self_recommendation"] = (
        recommendations["product_id"].astype(str)
        ==
        recommendations["recommended_product_id"].astype(str)
    )

    self_recommendations = int(
        recommendations["is_self_recommendation"].sum()
    )

    # --------------------------------------------------------
    # CATEGORY MATCH
    # --------------------------------------------------------

    recommendations["category_match"] = (
        recommendations.apply(
            calculate_category_match,
            axis=1
        )
    )

    recommendations["subcategory_match"] = (
        recommendations.apply(
            calculate_subcategory_match,
            axis=1
        )
    )

    category_match_rate = (
        recommendations["category_match"].mean()
        if len(recommendations) > 0
        else 0
    )

    subcategory_match_rate = (
        recommendations["subcategory_match"].mean()
        if len(recommendations) > 0
        else 0
    )

    # ========================================================
    # 4. TOP-K EVALUATION
    # ========================================================

    print("\n[4/5] Calculating Top-K metrics...")

    # --------------------------------------------------------
    # SIMILARITY SCORE
    # --------------------------------------------------------

    recommendations["similarity_score"] = pd.to_numeric(
        recommendations["similarity_score"],
        errors="coerce"
    ).fillna(0)

    recommendations["rank"] = pd.to_numeric(
        recommendations["rank"],
        errors="coerce"
    ).fillna(0)

    mean_similarity = (
        recommendations["similarity_score"].mean()
        if len(recommendations) > 0
        else 0
    )

    min_similarity = (
        recommendations["similarity_score"].min()
        if len(recommendations) > 0
        else 0
    )

    max_similarity = (
        recommendations["similarity_score"].max()
        if len(recommendations) > 0
        else 0
    )

    # --------------------------------------------------------
    # TOP-1
    # --------------------------------------------------------

    top_1 = recommendations[
        recommendations["rank"] == 1
    ].copy()

    top_1_category_match_rate = (
        top_1["category_match"].mean()
        if len(top_1) > 0
        else 0
    )

    top_1_subcategory_match_rate = (
        top_1["subcategory_match"].mean()
        if len(top_1) > 0
        else 0
    )

    top_1_mean_similarity = (
        top_1["similarity_score"].mean()
        if len(top_1) > 0
        else 0
    )

    # --------------------------------------------------------
    # TOP-5
    # --------------------------------------------------------

    top_5 = recommendations[
        recommendations["rank"] <= TOP_K
    ].copy()

    top_5_category_match_rate = (
        top_5["category_match"].mean()
        if len(top_5) > 0
        else 0
    )

    top_5_subcategory_match_rate = (
        top_5["subcategory_match"].mean()
        if len(top_5) > 0
        else 0
    )

    top_5_mean_similarity = (
        top_5["similarity_score"].mean()
        if len(top_5) > 0
        else 0
    )

    # ========================================================
    # DUPLICATE RECOMMENDATIONS
    # ========================================================

    duplicate_pairs = recommendations.duplicated(
        subset=[
            "product_id",
            "recommended_product_id"
        ]
    ).sum()

    # ========================================================
    # 5. REPORT
    # ========================================================

    print("\n" + "=" * 70)
    print("RECOMMENDATION EVALUATION RESULTS")
    print("=" * 70)

    print(
        f"\nDataset statistics"
    )

    print(
        f"Total products              : "
        f"{total_products:,}"
    )

    print(
        f"Total recommendations       : "
        f"{total_recommendations:,}"
    )

    print(
        f"Expected recommendations    : "
        f"{expected_recommendations:,}"
    )

    print(
        f"Product coverage            : "
        f"{coverage:.2%}"
    )

    print(
        f"Self recommendations        : "
        f"{self_recommendations:,}"
    )

    print(
        f"Duplicate recommendation pairs : "
        f"{duplicate_pairs:,}"
    )

    print(
        f"\nOverall similarity"
    )

    print(
        f"Mean similarity score       : "
        f"{mean_similarity:.4f}"
    )

    print(
        f"Minimum similarity score    : "
        f"{min_similarity:.4f}"
    )

    print(
        f"Maximum similarity score    : "
        f"{max_similarity:.4f}"
    )

    print(
        f"\nOverall category consistency"
    )

    print(
        f"Same main category          : "
        f"{category_match_rate:.2%}"
    )

    print(
        f"Same subcategory            : "
        f"{subcategory_match_rate:.2%}"
    )

    print(
        f"\nTop-1 evaluation"
    )

    print(
        f"Top-1 category match        : "
        f"{top_1_category_match_rate:.2%}"
    )

    print(
        f"Top-1 subcategory match     : "
        f"{top_1_subcategory_match_rate:.2%}"
    )

    print(
        f"Top-1 mean similarity        : "
        f"{top_1_mean_similarity:.4f}"
    )

    print(
        f"\nTop-{TOP_K} evaluation"
    )

    print(
        f"Top-{TOP_K} category match   : "
        f"{top_5_category_match_rate:.2%}"
    )

    print(
        f"Top-{TOP_K} subcategory match: "
        f"{top_5_subcategory_match_rate:.2%}"
    )

    print(
        f"Top-{TOP_K} mean similarity   : "
        f"{top_5_mean_similarity:.4f}"
    )

    # ========================================================
    # SAVE SUMMARY
    # ========================================================

    evaluation_summary = pd.DataFrame([
        {
            "metric": "total_products",
            "value": total_products,
        },
        {
            "metric": "total_recommendations",
            "value": total_recommendations,
        },
        {
            "metric": "expected_recommendations",
            "value": expected_recommendations,
        },
        {
            "metric": "product_coverage",
            "value": coverage,
        },
        {
            "metric": "self_recommendations",
            "value": self_recommendations,
        },
        {
            "metric": "duplicate_recommendation_pairs",
            "value": duplicate_pairs,
        },
        {
            "metric": "mean_similarity",
            "value": mean_similarity,
        },
        {
            "metric": "min_similarity",
            "value": min_similarity,
        },
        {
            "metric": "max_similarity",
            "value": max_similarity,
        },
        {
            "metric": "category_match_rate",
            "value": category_match_rate,
        },
        {
            "metric": "subcategory_match_rate",
            "value": subcategory_match_rate,
        },
        {
            "metric": "top1_category_match_rate",
            "value": top_1_category_match_rate,
        },
        {
            "metric": "top1_subcategory_match_rate",
            "value": top_1_subcategory_match_rate,
        },
        {
            "metric": "top1_mean_similarity",
            "value": top_1_mean_similarity,
        },
        {
            "metric": "top5_category_match_rate",
            "value": top_5_category_match_rate,
        },
        {
            "metric": "top5_subcategory_match_rate",
            "value": top_5_subcategory_match_rate,
        },
        {
            "metric": "top5_mean_similarity",
            "value": top_5_mean_similarity,
        },
    ])

    evaluation_summary.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"\nEvaluation report saved to:"
        f"\n{OUTPUT_PATH}"
    )

    # ========================================================
    # PREVIEW
    # ========================================================

    print("\nEvaluation preview:")

    preview_columns = [
        "product_title",
        "recommended_product",
        "source_category",
        "recommended_category",
        "source_subcategory",
        "recommended_subcategory",
        "similarity_score",
        "rank",
    ]

    print(
        recommendations[
            preview_columns
        ]
        .head(10)
        .to_string(index=False)
    )

    print("\n" + "=" * 70)
    print("RECOMMENDATION EVALUATION COMPLETED SUCCESSFULLY")
    print("=" * 70)


if __name__ == "__main__":
    main()