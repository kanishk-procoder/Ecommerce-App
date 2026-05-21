from pathlib import Path
import shutil
import sys


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import app
from src.billing import (
    BILL_ITEMS_PATH,
    BILLS_PATH,
    CLEANED_PRODUCTS_PATH,
    CUSTOMERS_PATH,
    ORDERS_PATH,
    RAW_PRODUCTS_PATH,
)
from src.data_loader import load_cleaned_data
from src.recommenders.collaborative import get_user_recommendations
from src.recommenders.content_based import get_similar_products
from src.recommenders.hybrid import get_hybrid_recommendations
from src.recommenders.popularity import get_popular_products
from src.recommenders.purchase_based import get_frequently_bought_together


def assert_non_empty(name, frame):
    if frame is None or len(frame) == 0:
        raise AssertionError(f"{name} returned no results")
    print(f"OK: {name} returned {len(frame)} results")


def verify_data():
    products, users, ratings, orders = load_cleaned_data()

    assert len(products) == 100
    assert len(users) == 500
    assert len(ratings) == 10000
    assert len(orders) == 3000

    print("OK: dataset row counts are correct")
    return products, users, ratings, orders


def verify_recommenders(products, ratings, orders):
    assert_non_empty(
        "popularity recommender",
        get_popular_products(products, ratings, orders, top_n=5),
    )
    assert_non_empty(
        "content-based recommender",
        get_similar_products(products, product_id=1, top_n=5),
    )
    assert_non_empty(
        "collaborative recommender",
        get_user_recommendations(products, ratings, user_id=1, top_n=5),
    )
    assert_non_empty(
        "purchase-based recommender",
        get_frequently_bought_together(products, orders, product_id=1, top_n=5),
    )
    assert_non_empty(
        "hybrid recommender",
        get_hybrid_recommendations(
            products,
            ratings,
            orders,
            user_id=1,
            product_id=1,
            top_n=5,
        ),
    )


def verify_routes():
    client = app.test_client()
    routes = [
        "/",
        "/login",
        "/billing",
        "/products",
        "/dashboard",
        "/bills",
        "/customers",
        "/recommend/product/1",
        "/recommend/user/1",
        "/recommend/purchase/product/1",
        "/recommend/hybrid?user_id=1&product_id=1",
        "/api/popular",
        "/api/recommend/product/1",
        "/api/recommend/user/1",
        "/api/recommend/purchase/product/1",
        "/api/recommend/hybrid?user_id=1&product_id=1",
    ]

    for route in routes:
        response = client.get(route)
        if response.status_code != 200:
            raise AssertionError(f"{route} failed with {response.status_code}")
        print(f"OK: {route}")


def verify_billing_api_without_changing_data():
    client = app.test_client()
    backup_dir = PROJECT_ROOT / ".verify_backup"
    backup_dir.mkdir(exist_ok=True)
    paths = [
        ORDERS_PATH,
        BILLS_PATH,
        BILL_ITEMS_PATH,
        CUSTOMERS_PATH,
        RAW_PRODUCTS_PATH,
        CLEANED_PRODUCTS_PATH,
    ]
    backups = {}

    try:
        for path in paths:
            if path.exists():
                backup = backup_dir / path.name
                shutil.copy2(path, backup)
                backups[path] = backup

        response = client.post(
            "/api/billing",
            json={
                "customer_name": "Verification Customer",
                "customer_phone": "0000000000",
                "customer_email": "verify@example.com",
                "user_id": 1,
                "items": [{"product_id": 1, "quantity": 1}],
            },
        )
        if response.status_code != 201:
            raise AssertionError(f"/api/billing failed with {response.status_code}")
        print("OK: /api/billing")
    finally:
        for path in paths:
            if path in backups:
                shutil.copy2(backups[path], path)
            elif path.exists():
                path.unlink()

        if backup_dir.exists():
            for backup in backup_dir.iterdir():
                backup.unlink()
            backup_dir.rmdir()


if __name__ == "__main__":
    products, users, ratings, orders = verify_data()
    verify_recommenders(products, ratings, orders)
    verify_routes()
    verify_billing_api_without_changing_data()
    print("Project verification completed successfully")
