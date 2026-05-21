# AI-Powered E-Commerce Recommendation System

This Flask project recommends e-commerce products using four approaches:

1. Popularity-based recommendation
2. Content-based recommendation
3. Collaborative filtering
4. Purchase-based recommendation
5. Hybrid recommendation

## Dataset

Datasets used in this project are created by ChatGPT to explore the project.
Raw data is placed in `data/raw/`.
Cleaned data is placed in `data/cleaned/`.

Expected files:

```text
products.csv
users.csv
ratings.csv
orders.csv
```

Current dataset size:

```text
products.csv  : 100+ products
users.csv     : 500+ users
ratings.csv   : 10,000+ ratings
orders.csv    : 3,000+ orders
```

## Project Structure

```text
app.py
requirements.txt
data/
  raw/
  cleaned/
src/
  data_loader.py
  recommenders/
    popularity.py
    content_based.py
    collaborative.py
    purchase_based.py
    hybrid.py
templates/
static/
scripts/
docs/
```

## Setup

Create a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the app:

```bash
.venv\Scripts\python.exe app.py
```

Open:

```text
http://localhost:5000/
```

## Main Pages

```text
/                                      Homepage and popular products
/login                                 Customer login placeholder
/billing                               E-billing system
/recommend/product/1                   Similar product recommendations
/recommend/user/1                      Personalized user recommendations
/recommend/purchase/product/1          Frequently bought together
/recommend/hybrid?user_id=1&product_id=1
```

## CURRENTLY WORKING ON
I am trying to develop
```text
1. Customer Login
2. Admin page
3. billing system
4. inventory management
5. recommendation during billing of products.
```

## UI Theme

The app uses a modern storefront theme with:

```text
Sticky header
Store logo and store name
Customer Login button
Interactive product cards
Recommendation forms
Future-ready login page
E-billing page for customer purchases
```

## API Endpoints

```text
/api/popular
/api/billing
/api/recommend/product/1
/api/recommend/user/1
/api/recommend/purchase/product/1
/api/recommend/hybrid?user_id=1&product_id=1
```

## E-Billing Storage

When a bill is saved, the app stores data in `data/raw/`:

```text
orders.csv       Existing recommendation-friendly purchase records
bills.csv        Bill-level customer and total details
bill_items.csv   Product-level bill item details
```

Each billed product is appended to `orders.csv`, so future recommendation models can learn from real store purchases.
