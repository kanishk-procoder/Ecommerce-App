def get_popular_products(products, ratings, orders, top_n=10):
    rating_stats = ratings.groupby("product_id").agg(
        average_rating=("rating", "mean"),
        rating_count=("rating", "count"),
    ).reset_index()

    order_stats = orders.groupby("product_id").agg(
        order_count=("order_id", "count"),
    ).reset_index()

    popular = products.merge(rating_stats, on="product_id", how="left")
    popular = popular.merge(order_stats, on="product_id", how="left")

    popular["average_rating"] = popular["average_rating"].fillna(0)
    popular["rating_count"] = popular["rating_count"].fillna(0)
    popular["order_count"] = popular["order_count"].fillna(0)

    popular["popularity_score"] = (
        0.5 * popular["average_rating"]
        + 0.3 * popular["rating_count"]
        + 0.2 * popular["order_count"]
    )

    return popular.sort_values("popularity_score", ascending=False).head(top_n)

