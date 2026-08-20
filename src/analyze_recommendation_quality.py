from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# SHOPLENS - RECOMMENDATION QUALITY ANALYSIS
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
    / "recommendation_quality_analysis.csv"
)


TOP_N = 5


# ============================================================
# HELPERS
# ============================================================

def safe_mean(series):
    if len(series) == 0:
        return 0.0
    return float(series.mean())


def percentage(value, total):
    if total == 0:
        return 0.0
    return float(value / total * 100)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("SHOPLENS - RECOMMENDATION QUALITY ANALYSIS")
    print("=" * 70)

    # ========================================================
    # 1. LOAD DATA
    # ========================================================

    print("\n[1/7] Loading datasets...")

    if not PRODUCT_PATH.exists():
        raise FileNotFoundError(
            f"Product feature dataset not found:\n{PRODUCT_PATH}"
        )

    if not RECOMMENDATION_PATH.exists():
        raise FileNotFoundError(
            f"Recommendation dataset not found:\n{RECOMMENDATION_PATH}\n\n"
            "Run recommendation_model.py terlebih dahulu."
        )

    products = pd.read_csv(PRODUCT_PATH)
    recommendations = pd.read_csv(RECOMMENDATION_PATH)

    print(f"Products          : {len(products):,}")
    print(f"Recommendations   : {len(recommendations):,}")

    # ========================================================
    # 2. VALIDATE COLUMNS
    # ========================================================

    print("\n[2/7] Validating columns...")

    required_product_columns = [
        "product_id",
        "product_name",
        "brand",
        "category",
        "subcategory",
        "price",
        "rating",
        "review_count",
    ]

    required_recommendation_columns = [
        "product_id",
        "product_title",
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

    missing_products = [
        column
        for column in required_product_columns
        if column not in products.columns
    ]

    missing_recommendations = [
        column
        for column in required_recommendation_columns
        if column not in recommendations.columns
    ]

    if missing_products:
        raise ValueError(
            "Missing product columns:\n"
            + "\n".join(f"- {x}" for x in missing_products)
        )

    if missing_recommendations:
        raise ValueError(
            "Missing recommendation columns:\n"
            + "\n".join(
                f"- {x}" for x in missing_recommendations
            )
        )

    print("Required columns: OK")

    # ========================================================
    # 3. PREPARE DATA
    # ========================================================

    print("\n[3/7] Preparing analysis data...")

    numeric_columns = [
        "price",
        "rating",
        "review_count",
    ]

    for column in numeric_columns:
        products[column] = pd.to_numeric(
            products[column],
            errors="coerce"
        ).fillna(0)

    recommendation_numeric_columns = [
        "recommended_price",
        "recommended_rating",
        "similarity_score",
        "rank",
    ]

    for column in recommendation_numeric_columns:
        recommendations[column] = pd.to_numeric(
            recommendations[column],
            errors="coerce"
        )

    # Product lookup
    product_lookup = (
        products
        .set_index("product_id")
        .to_dict("index")
    )

    # ========================================================
    # 4. RECOMMENDATION DIVERSITY
    # ========================================================

    print("\n[4/7] Analyzing recommendation diversity...")

    source_groups = recommendations.groupby(
        "product_id"
    )

    diversity_results = []

    for source_product_id, group in source_groups:

        unique_brands = group[
            "recommended_brand"
        ].nunique()

        unique_categories = group[
            "recommended_category"
        ].nunique()

        unique_subcategories = group[
            "recommended_subcategory"
        ].nunique()

        unique_products = group[
            "recommended_product_id"
        ].nunique()

        diversity_results.append({

            "product_id":
                source_product_id,

            "unique_recommended_products":
                unique_products,

            "unique_recommended_brands":
                unique_brands,

            "unique_recommended_categories":
                unique_categories,

            "unique_recommended_subcategories":
                unique_subcategories,

            "mean_similarity":
                safe_mean(
                    group["similarity_score"]
                ),

            "min_similarity":
                group["similarity_score"].min(),

            "max_similarity":
                group["similarity_score"].max(),
        })

    diversity_df = pd.DataFrame(
        diversity_results
    )

    # ========================================================
    # 5. BRAND + PRICE ANALYSIS
    # ========================================================

    print("\n[5/7] Analyzing brand and price diversity...")

    # --------------------------------------------------------
    # Brand analysis
    # --------------------------------------------------------

    total_recommendations = len(
        recommendations
    )

    brand_counts = (
        recommendations[
            "recommended_brand"
        ]
        .value_counts()
    )

    top_brand = (
        brand_counts.index[0]
        if len(brand_counts) > 0
        else "N/A"
    )

    top_brand_count = (
        int(brand_counts.iloc[0])
        if len(brand_counts) > 0
        else 0
    )

    top_brand_percentage = percentage(
        top_brand_count,
        total_recommendations
    )

    # --------------------------------------------------------
    # Product recommendation concentration
    # --------------------------------------------------------

    product_counts = (
        recommendations[
            "recommended_product_id"
        ]
        .value_counts()
    )

    unique_recommended_products = (
        recommendations[
            "recommended_product_id"
        ]
        .nunique()
    )

    most_recommended_product = (
        product_counts.index[0]
        if len(product_counts) > 0
        else "N/A"
    )

    most_recommended_product_count = (
        int(product_counts.iloc[0])
        if len(product_counts) > 0
        else 0
    )

    most_recommended_product_percentage = percentage(
        most_recommended_product_count,
        total_recommendations
    )

    # --------------------------------------------------------
    # Price analysis
    # --------------------------------------------------------

    recommendations["recommended_price"] = (
        pd.to_numeric(
            recommendations["recommended_price"],
            errors="coerce"
        )
    )

    price_stats = (
        recommendations[
            "recommended_price"
        ]
        .describe()
    )

    # ========================================================
    # 6. SOURCE VS RECOMMENDED PRICE
    # ========================================================

    print("\n[6/7] Comparing source and recommended prices...")

    source_prices = []

    for _, row in recommendations.iterrows():

        source_id = row["product_id"]

        source_product = product_lookup.get(
            source_id
        )

        if source_product is None:
            source_prices.append(np.nan)
        else:
            source_prices.append(
                source_product["price"]
            )

    recommendations[
        "source_price"
    ] = source_prices

    recommendations[
        "price_difference"
    ] = (
        recommendations["recommended_price"]
        -
        recommendations["source_price"]
    )

    recommendations[
        "price_ratio"
    ] = np.where(
        recommendations["source_price"] > 0,
        recommendations["recommended_price"]
        /
        recommendations["source_price"],
        np.nan
    )

    mean_price_ratio = (
        recommendations[
            "price_ratio"
        ]
        .replace(
            [np.inf, -np.inf],
            np.nan
        )
        .mean()
    )

    # --------------------------------------------------------
    # More expensive recommendations
    # --------------------------------------------------------

    more_expensive = (
        recommendations[
            "recommended_price"
        ]
        >
        recommendations[
            "source_price"
        ]
    ).sum()

    cheaper_or_equal = (
        recommendations[
            "recommended_price"
        ]
        <=
        recommendations[
            "source_price"
        ]
    ).sum()

    # ========================================================
    # 7. SUMMARY + SAVE
    # ========================================================

    print("\n[7/7] Generating quality report...")

    mean_unique_products = (
        diversity_df[
            "unique_recommended_products"
        ].mean()
    )

    mean_unique_brands = (
        diversity_df[
            "unique_recommended_brands"
        ].mean()
    )

    mean_unique_subcategories = (
        diversity_df[
            "unique_recommended_subcategories"
        ].mean()
    )

    # --------------------------------------------------------
    # Print report
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("RECOMMENDATION QUALITY RESULTS")
    print("=" * 70)

    print("\nDataset")

    print(
        f"Total products                    : "
        f"{len(products):,}"
    )

    print(
        f"Recommendation slots              : "
        f"{total_recommendations:,}"
    )

    print(
        f"Unique recommended products       : "
        f"{unique_recommended_products:,}"
    )

    print("\nRecommendation diversity")

    print(
        f"Average unique products per Top-{TOP_N} : "
        f"{mean_unique_products:.2f}"
    )

    print(
        f"Average unique brands per Top-{TOP_N}   : "
        f"{mean_unique_brands:.2f}"
    )

    print(
        f"Average unique subcategories           : "
        f"{mean_unique_subcategories:.2f}"
    )

    print("\nBrand concentration")

    print(
        f"Most recommended brand          : "
        f"{top_brand}"
    )

    print(
        f"Top brand recommendation count  : "
        f"{top_brand_count:,}"
    )

    print(
        f"Top brand share                 : "
        f"{top_brand_percentage:.2f}%"
    )

    print("\nProduct concentration")

    print(
        f"Most recommended product       : "
        f"{most_recommended_product}"
    )

    print(
        f"Recommendation count          : "
        f"{most_recommended_product_count:,}"
    )

    print(
        f"Product share                 : "
        f"{most_recommended_product_percentage:.2f}%"
    )

    print("\nPrice analysis")

    print(
        f"Mean recommended price        : "
        f"Rp {price_stats['mean']:,.0f}"
    )

    print(
        f"Minimum recommended price     : "
        f"Rp {price_stats['min']:,.0f}"
    )

    print(
        f"Maximum recommended price     : "
        f"Rp {price_stats['max']:,.0f}"
    )

    print(
        f"Mean recommended/source ratio : "
        f"{mean_price_ratio:.2f}x"
    )

    print(
        f"More expensive recommendations: "
        f"{more_expensive:,} "
        f"({percentage(more_expensive, total_recommendations):.2f}%)"
    )

    print(
        f"Cheaper/equal recommendations : "
        f"{cheaper_or_equal:,} "
        f"({percentage(cheaper_or_equal, total_recommendations):.2f}%)"
    )

    # ========================================================
    # SAVE DETAILED ANALYSIS
    # ========================================================

    diversity_df.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nDetailed quality analysis saved to:")
    print(OUTPUT_PATH)

    print("\nQuality analysis preview:")

    print(
        diversity_df[
            [
                "product_id",
                "unique_recommended_products",
                "unique_recommended_brands",
                "unique_recommended_subcategories",
                "mean_similarity",
            ]
        ]
        .head(10)
        .to_string(index=False)
    )

    print("\n" + "=" * 70)
    print(
        "RECOMMENDATION QUALITY ANALYSIS "
        "COMPLETED SUCCESSFULLY"
    )
    print("=" * 70)


if __name__ == "__main__":
    main()