from flask import Flask, jsonify, render_template, request
import pandas as pd

from src.billing import (
    RAW_PRODUCTS_PATH,
    create_bill,
    get_bill_detail,
    get_bills,
    get_customers,
    get_dashboard_stats,
    sync_raw_to_cleaned,
)
from src.recommenders.collaborative import get_user_recommendations
from src.recommenders.content_based import get_similar_products
from src.data_loader import load_cleaned_data
from src.recommenders.hybrid import get_hybrid_recommendations
from src.recommenders.popularity import get_popular_products
from src.recommenders.purchase_based import get_frequently_bought_together


app = Flask(__name__)


def records(frame):
    if frame is None or len(frame) == 0:
        return []

    clean_frame = frame.where(pd.notnull(frame), None)
    return clean_frame.to_dict(orient="records")


def dataset_stats(products, users, ratings, orders):
    return {
        "products": len(products),
        "users": len(users),
        "ratings": len(ratings),
        "orders": len(orders),
    }


@app.route("/")
def home():
    products, users, ratings, orders = load_cleaned_data()
    popular_products = get_popular_products(products, ratings, orders, top_n=10)

    return render_template(
        "index.html",
        stats=dataset_stats(products, users, ratings, orders),
        popular_products=records(popular_products),
    )


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/products")
def products_catalog():
    products = pd.read_csv(RAW_PRODUCTS_PATH).sort_values("name")
    categories = sorted(products["category"].dropna().unique())
    brands = sorted(products["brand"].dropna().unique())
    return render_template(
        "products.html",
        products=records(products),
        categories=categories,
        brands=brands,
    )


@app.route("/dashboard")
def dashboard():
    stats = get_dashboard_stats()
    return render_template(
        "dashboard.html",
        summary=stats["summary"],
        top_products=records(stats["top_products"]),
        low_stock=records(stats["low_stock"]),
        recent_bills=records(stats["recent_bills"]),
    )


@app.route("/bills")
def bills():
    return render_template("bills.html", bills=records(get_bills()))


@app.route("/bill/<int:bill_id>")
def bill_detail(bill_id):
    detail = get_bill_detail(bill_id)
    if detail is None:
        return render_template("bill_detail.html", bill=None, items=[]), 404

    return render_template(
        "bill_detail.html",
        bill=detail["bill"],
        items=detail["items"],
    )


@app.route("/customers")
def customers():
    return render_template("customers.html", customers=records(get_customers()))


@app.route("/sync-data", methods=["POST"])
def sync_data():
    sync_raw_to_cleaned()
    return jsonify({"message": "Raw products and orders synced to cleaned data."})


@app.route("/billing")
def billing():
    products = pd.read_csv(RAW_PRODUCTS_PATH)
    return render_template(
        "billing.html",
        products=records(products.sort_values("name")),
    )


@app.route("/api/billing", methods=["POST"])
def api_billing():
    products, users, ratings, orders = load_cleaned_data()
    payload = request.get_json(silent=True) or {}

    try:
        result = create_bill(
            products=products,
            customer_name=payload.get("customer_name", "Walk-in Customer").strip() or "Walk-in Customer",
            user_id=int(payload.get("user_id") or 0),
            items=payload.get("items", []),
            customer_phone=payload.get("customer_phone", "").strip(),
            customer_email=payload.get("customer_email", "").strip(),
        )
    except (TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(result), 201


@app.route("/recommend/product/<int:product_id>")
def recommend_product(product_id):
    products, users, ratings, orders = load_cleaned_data()

    similar_products = get_similar_products(
        products=products,
        product_id=product_id,
        top_n=5
    )

    return render_template(
        "similar_products.html",
        product_id=product_id,
        similar_products=records(similar_products),
    )


@app.route("/recommend/user/<int:user_id>")
def recommend_user(user_id):
    products, users, ratings, orders = load_cleaned_data()

    user_recommendations = get_user_recommendations(
        products=products,
        ratings=ratings,
        user_id=user_id,
        top_n=5,
    )

    return render_template(
        "user_recommendations.html",
        user_id=user_id,
        recommendations=records(user_recommendations),
    )


@app.route("/recommend/purchase/product/<int:product_id>")
def recommend_purchase_product(product_id):
    products, users, ratings, orders = load_cleaned_data()

    purchase_recommendations = get_frequently_bought_together(
        products=products,
        orders=orders,
        product_id=product_id,
        top_n=5,
    )

    return render_template(
        "purchase_recommendations.html",
        product_id=product_id,
        recommendations=records(purchase_recommendations),
    )


@app.route("/recommend/hybrid")
def recommend_hybrid():
    products, users, ratings, orders = load_cleaned_data()

    user_id = request.args.get("user_id", type=int)
    product_id = request.args.get("product_id", type=int)

    hybrid_recommendations = get_hybrid_recommendations(
        products=products,
        ratings=ratings,
        orders=orders,
        user_id=user_id,
        product_id=product_id,
        top_n=10,
    )

    return render_template(
        "hybrid_recommendations.html",
        user_id=user_id,
        product_id=product_id,
        recommendations=records(hybrid_recommendations),
    )


@app.route("/api/popular")
def api_popular():
    products, users, ratings, orders = load_cleaned_data()
    popular_products = get_popular_products(products, ratings, orders, top_n=10)
    return jsonify(records(popular_products))


@app.route("/api/recommend/product/<int:product_id>")
def api_recommend_product(product_id):
    products, users, ratings, orders = load_cleaned_data()
    similar_products = get_similar_products(products, product_id, top_n=5)
    return jsonify(records(similar_products))


@app.route("/api/recommend/user/<int:user_id>")
def api_recommend_user(user_id):
    products, users, ratings, orders = load_cleaned_data()
    user_recommendations = get_user_recommendations(products, ratings, user_id, top_n=5)
    return jsonify(records(user_recommendations))


@app.route("/api/recommend/purchase/product/<int:product_id>")
def api_recommend_purchase_product(product_id):
    products, users, ratings, orders = load_cleaned_data()
    purchase_recommendations = get_frequently_bought_together(
        products,
        orders,
        product_id,
        top_n=5,
    )
    return jsonify(records(purchase_recommendations))


@app.route("/api/recommend/hybrid")
def api_recommend_hybrid():
    products, users, ratings, orders = load_cleaned_data()
    user_id = request.args.get("user_id", type=int)
    product_id = request.args.get("product_id", type=int)
    hybrid_recommendations = get_hybrid_recommendations(
        products,
        ratings,
        orders,
        user_id=user_id,
        product_id=product_id,
        top_n=10,
    )
    return jsonify(records(hybrid_recommendations))

if __name__ == "__main__":
    app.run(debug=True)
