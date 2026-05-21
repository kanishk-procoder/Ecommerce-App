from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
CLEANED_DATA_DIR = BASE_DIR / "data" / "cleaned"


def load_cleaned_data():
    products = pd.read_csv(CLEANED_DATA_DIR / "products.csv")
    users = pd.read_csv(CLEANED_DATA_DIR / "users.csv")
    ratings = pd.read_csv(CLEANED_DATA_DIR / "ratings.csv")
    orders = pd.read_csv(CLEANED_DATA_DIR / "orders.csv")
    return products, users, ratings, orders

