# AI-Powered E-Commerce Recommendation System

## Objective

The objective of this project is to build a recommendation system for an e-commerce platform. The system recommends products using user ratings, product information, order history, and overall product popularity.

## Dataset

The project uses four CSV files:

```text
products.csv  : product catalog
users.csv     : user details
ratings.csv   : user-product ratings
orders.csv    : purchase records
```

Important relationships:

```text
ratings.user_id -> users.user_id
ratings.product_id -> products.product_id
orders.user_id -> users.user_id
orders.product_id -> products.product_id
```

## Recommendation Methods

### 1. Popularity-Based Recommendation

This method recommends products with strong overall engagement. It uses average rating, number of ratings, and number of orders.

Formula:

```text
popularity_score =
0.5 * average_rating
+ 0.3 * rating_count
+ 0.2 * order_count
```

Use case:

```text
Homepage recommendations and new users.
```

### 2. Content-Based Recommendation

This method recommends products similar to a selected product. It uses product name, category, brand, and description.

Techniques used:

```text
TF-IDF Vectorizer
Cosine Similarity
```

Use case:

```text
Similar products on product detail pages.
```

### 3. Collaborative Filtering

This method recommends products to a user based on similar users' ratings.

Steps:

```text
Create user-product rating matrix
Calculate user similarity using cosine similarity
Find similar users
Recommend products rated highly by similar users
```

Use case:

```text
Personalized recommendations for existing users.
```

### 4. Purchase-Based Recommendation

This method recommends products frequently bought by users who bought the selected product.

Use case:

```text
Frequently bought together recommendations.
```

### 5. Hybrid Recommendation

The hybrid system combines all previous recommendation methods.

Weights:

```text
Collaborative filtering   : 40%
Content-based similarity  : 30%
Purchase behavior         : 20%
Popularity                : 10%
```

Use case:

```text
Final recommendation engine using multiple signals.
```

## Backend

The backend is built using Flask. It provides both HTML pages and JSON API endpoints.

Important routes:

```text
/recommend/product/<product_id>
/recommend/user/<user_id>
/recommend/purchase/product/<product_id>
/recommend/hybrid
/billing
```

## E-Billing System

The project includes an e-billing page for store checkout. The billing system allows the store operator to select products, enter quantity, calculate subtotal, tax, and grand total, and save the bill.

Saved billing data is stored in raw CSV files:

```text
data/raw/orders.csv
data/raw/bills.csv
data/raw/bill_items.csv
```

The important recommendation link is `orders.csv`. Every billed item is appended as an order record, so future recommendation models can use real purchases to improve purchase-based and hybrid recommendations.

## Frontend

The frontend is built using HTML, CSS, and JavaScript. It displays:

```text
Dataset statistics
Popular products
Similar products
Personalized recommendations
Frequently bought together products
Hybrid recommendations
```

## Testing

The project includes a verification script:

```text
scripts/verify_project.py
```

It checks:

```text
Dataset row counts
All recommender outputs
All important Flask routes
All API endpoints
```

## Conclusion

This project demonstrates a complete recommendation system using multiple recommendation strategies. It starts with simple popularity-based recommendations and progresses to a final hybrid model that combines product similarity, user behavior, purchase behavior, and popularity.
