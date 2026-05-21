# E-Commerce Recommendation System - Phase 1 Dataset

Files:
- products.csv  : Product catalog (100 products)
- users.csv     : 500 users
- ratings.csv   : 10,000 user-product ratings
- orders.csv    : 3,000 purchase records

Recommended usage:
1. Load products and ratings.
2. Create user-item matrix.
3. Build popularity-based recommendations.
4. Build content-based filtering using product descriptions.
5. Build collaborative filtering using ratings.

Primary Keys:
- products.product_id
- users.user_id
- orders.order_id

Foreign Keys:
- ratings.user_id -> users.user_id
- ratings.product_id -> products.product_id
- orders.user_id -> users.user_id
- orders.product_id -> products.product_id
