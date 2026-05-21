import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


def get_user_recommendations(products, ratings, user_id, top_n=5):
    if user_id not in ratings["user_id"].values:
        return pd.DataFrame()

    user_product_matrix = ratings.pivot_table(
        index="user_id",
        columns="product_id",
        values="rating",
        fill_value=0,
    )

    if user_id not in user_product_matrix.index:
        return pd.DataFrame()

    user_similarity = cosine_similarity(user_product_matrix)
    user_similarity_df = pd.DataFrame(
        user_similarity,
        index=user_product_matrix.index,
        columns=user_product_matrix.index,
    )

    similar_users = (
        user_similarity_df[user_id]
        .drop(index=user_id)
        .sort_values(ascending=False)
        .head(10)
    )

    if similar_users.empty:
        return pd.DataFrame()

    similar_user_ratings = user_product_matrix.loc[similar_users.index]
    rated_mask = similar_user_ratings.gt(0).astype(int)

    weighted_scores = similar_user_ratings.T.dot(similar_users)
    similarity_totals = rated_mask.T.dot(similar_users).replace(0, pd.NA)
    recommendation_scores = (weighted_scores / similarity_totals).dropna()

    rated_product_ids = ratings.loc[
        ratings["user_id"] == user_id,
        "product_id",
    ].unique()

    recommendation_scores = recommendation_scores.drop(
        labels=rated_product_ids,
        errors="ignore",
    )

    top_scores = recommendation_scores.sort_values(ascending=False).head(top_n)

    recommendations = products[
        products["product_id"].isin(top_scores.index)
    ].copy()

    recommendations["predicted_rating"] = recommendations["product_id"].map(
        top_scores
    )

    return recommendations.sort_values("predicted_rating", ascending=False)
