from pathlib import Path

import pandas as pd
from flask import Flask, render_template, request


# ============================================================
# PATH CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
RECOMMENDATION_PATH = DATA_DIR / "recommendations_v3.csv"

TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"


# ============================================================
# FLASK APP
# ============================================================

app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR),
)


# ============================================================
# LOAD RECOMMENDATION DATA
# ============================================================

if not RECOMMENDATION_PATH.exists():
    raise FileNotFoundError(
        f"File rekomendasi tidak ditemukan: {RECOMMENDATION_PATH}"
    )


recommendations = pd.read_csv(RECOMMENDATION_PATH)

# Bersihkan nama kolom
recommendations.columns = recommendations.columns.str.strip()


# ============================================================
# DATA CLEANING
# ============================================================

# Pastikan kolom numerik benar-benar numerik
recommendations["similarity_score"] = pd.to_numeric(
    recommendations["similarity_score"],
    errors="coerce",
)

recommendations["rank"] = pd.to_numeric(
    recommendations["rank"],
    errors="coerce",
)

recommendations["recommended_price"] = pd.to_numeric(
    recommendations["recommended_price"],
    errors="coerce",
)

recommendations["recommended_rating"] = pd.to_numeric(
    recommendations["recommended_rating"],
    errors="coerce",
)


# Hapus data yang tidak memiliki informasi utama
recommendations = recommendations.dropna(
    subset=[
        "product_id",
        "product_title",
        "recommended_product",
        "similarity_score",
        "rank",
    ]
)


# ============================================================
# PRODUCT LIST
# ============================================================

# Satu produk hanya muncul sekali di dropdown
products = (
    recommendations[
        [
            "product_id",
            "product_title",
            "source_brand",
            "source_category",
            "source_subcategory",
        ]
    ]
    .drop_duplicates(subset=["product_id"])
    .sort_values("product_title")
    .to_dict("records")
)


# ============================================================
# STATISTICS
# ============================================================

total_products = recommendations["product_id"].nunique()

total_recommendations = len(recommendations)


# ============================================================
# EVALUATION METRICS
# ============================================================

precision_at_1 = "99.69%"
precision_at_5 = "98.98%"
subcategory_precision_at_5 = "86.19%"
category_overlap = "99.04%"


# ============================================================
# DASHBOARD ROUTE
# ============================================================

@app.route("/", methods=["GET"])
def index():

    # Ambil product_id dari URL
    selected_product_id = request.args.get(
        "product_id",
        ""
    ).strip()

    # Default
    selected_product = None
    selected_recommendations = []


    # ========================================================
    # FIND SELECTED PRODUCT
    # ========================================================

    if selected_product_id:

        selected_rows = recommendations[
            recommendations["product_id"].astype(str)
            == selected_product_id
        ]


        # ====================================================
        # PRODUCT FOUND
        # ====================================================

        if not selected_rows.empty:

            first_row = selected_rows.iloc[0]


            # Data produk acuan
            selected_product = {
                "product_id": first_row["product_id"],
                "product_title": first_row["product_title"],
                "brand": first_row["source_brand"],
                "category": first_row["source_category"],
                "subcategory": first_row["source_subcategory"],
            }


            # =================================================
            # TOP 5 RECOMMENDATIONS
            # =================================================

            selected_recommendations_df = (
                selected_rows
                .sort_values("rank")
                .head(5)
                .copy()
            )


            # Konversi similarity score menjadi persen
            selected_recommendations_df["similarity_percent"] = (
                selected_recommendations_df["similarity_score"] * 100
            ).round(2)


            # Konversi DataFrame menjadi list of dictionaries
            selected_recommendations = (
                selected_recommendations_df
                .to_dict("records")
            )


    # ========================================================
    # RENDER DASHBOARD
    # ========================================================

    return render_template(
        "index.html",

        # Product dropdown
        products=products,

        # Selected product
        selected_product_id=selected_product_id,
        selected_product=selected_product,

        # Recommendations
        recommendations=selected_recommendations,

        # Statistics
        total_products=total_products,
        total_recommendations=total_recommendations,

        # Evaluation metrics
        precision_at_1=precision_at_1,
        precision_at_5=precision_at_5,
        subcategory_precision_at_5=subcategory_precision_at_5,
        category_overlap=category_overlap,
    )


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("SHOPLENS - DASHBOARD REKOMENDASI PRODUK")
    print("=" * 70)

    print(f"Jumlah Produk        : {total_products}")
    print(f"Jumlah Rekomendasi   : {total_recommendations}")
    print(f"Sumber Data          : {RECOMMENDATION_PATH}")

    print("=" * 70)

    app.run(
        debug=False,
        host="0.0.0.0",
        port=5000,
    )   