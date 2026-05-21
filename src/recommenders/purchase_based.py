import pandas as pd


def get_frequently_bought_together(products, orders, product_id, top_n=5):
    if product_id not in orders["product_id"].values:
        return pd.DataFrame()

    buyer_ids = orders.loc[
        orders["product_id"] == product_id,
        "user_id",
    ].unique()

    related_orders = orders[
        orders["user_id"].isin(buyer_ids)
        & (orders["product_id"] != product_id)
    ]

    if related_orders.empty:
        return pd.DataFrame()

    purchase_stats = related_orders.groupby("product_id").agg(
        co_purchase_count=("order_id", "count"),
        total_quantity=("quantity", "sum"),
    ).reset_index()

    purchase_stats["purchase_score"] = (
        purchase_stats["co_purchase_count"] * 0.7
        + purchase_stats["total_quantity"] * 0.3
    )

    recommendations = products.merge(
        purchase_stats,
        on="product_id",
        how="inner",
    )

    return recommendations.sort_values(
        ["purchase_score", "co_purchase_count"],
        ascending=False,
    ).head(top_n)
