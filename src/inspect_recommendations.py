import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# SHOPLENS - RECOMMENDATION INSPECTION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PRODUCT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "amazon_features.csv"
)

RECOMMENDATION_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "recommendations.csv"
)


def main():

    print("=" * 70)
    print("SHOPLENS - RECOMMENDATION INSPECTION")
    print("=" * 70)

    # ========================================================
    # 1. LOAD DATA
    # ========================================================

    products = pd.read_csv(PRODUCT_PATH)
    recommendations = pd.read_csv(RECOMMENDATION_PATH)

    print(f"\nProducts        : {len(products)}")
    print(f"Recommendations : {len(recommendations)}")

    # ========================================================
    # 2. CREATE PRODUCT LOOKUP
    # ========================================================

    product_lookup = products.set_index("product_id")

    # ========================================================
    # 3. SELECT RANDOM PRODUCTS
    # ========================================================

    print("\nSelecting random products...")

    random_product_ids = (
        products["product_id"]
        .sample(n=5, random_state=42)
        .tolist()
    )

    # ========================================================
    # 4. DISPLAY RECOMMENDATIONS
    # ========================================================

    for i, product_id in enumerate(
        random_product_ids,
        start=1
    ):

        source = product_lookup.loc[product_id]

        print("\n" + "=" * 70)
        print(f"PRODUCT SAMPLE #{i}")
        print("=" * 70)

        print(f"\nSOURCE PRODUCT")
        print(f"Title    : {source['title']}")
        print(f"Brand    : {source['brand']}")
        print(f"Category : {source['category_main']}")
        print(f"Price    : ${source['price']:.2f}")
        print(f"Rating   : {source['rating']}")

        recs = (
            recommendations[
                recommendations["product_id"] == product_id
            ]
            .sort_values("rank")
        )

        print("\nTOP 5 RECOMMENDATIONS")
        print("-" * 70)

        for _, rec in recs.iterrows():

            recommended_id = rec[
                "recommended_product_id"
            ]

            recommended = product_lookup.loc[
                recommended_id
            ]

            print(
                f"\n#{int(rec['rank'])} "
                f"(similarity: {rec['similarity_score']:.4f})"
            )

            print(
                f"Product  : {recommended['title']}"
            )

            print(
                f"Brand    : {recommended['brand']}"
            )

            print(
                f"Category : {recommended['category_main']}"
            )

            print(
                f"Price    : ${recommended['price']:.2f}"
            )

            print(
                f"Rating   : {recommended['rating']}"
            )

    # ========================================================
    # 5. SUMMARY
    # ========================================================

    print("\n" + "=" * 70)
    print("INSPECTION COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()