import pandas as pd

from src.recommenders.collaborative import get_user_recommendations
from src.recommenders.content_based import get_similar_products
from src.recommenders.popularity import get_popular_products
from src.recommenders.purchase_based import get_frequently_bought_together


def _add_candidates(candidate_scores, frame, score_column, source, weight):
    if frame is None or len(frame) == 0 or score_column not in frame.columns:
        return

    max_score = frame[score_column].max()
    if pd.isna(max_score) or max_score == 0:
        return

    for row in frame.to_dict(orient="records"):
        product_id = row["product_id"]
        normalized_score = row[score_column] / max_score

        if product_id not in candidate_scores:
            candidate_scores[product_id] = {
                "hybrid_score": 0,
                "sources": set(),
            }

        candidate_scores[product_id]["hybrid_score"] += normalized_score * weight
        candidate_scores[product_id]["sources"].add(source)


def get_hybrid_recommendations(
    products,
    ratings,
    orders,
    user_id=None,
    product_id=None,
    top_n=10,
):
    candidate_scores = {}

    if user_id is not None:
        collaborative = get_user_recommendations(
            products=products,
            ratings=ratings,
            user_id=user_id,
            top_n=20,
        )
        _add_candidates(
            candidate_scores,
            collaborative,
            "predicted_rating",
            "Collaborative filtering",
            0.40,
        )

    if product_id is not None:
        content_based = get_similar_products(
            products=products,
            product_id=product_id,
            top_n=20,
        )
        _add_candidates(
            candidate_scores,
            content_based,
            "similarity_score",
            "Content-based similarity",
            0.30,
        )

        purchase_based = get_frequently_bought_together(
            products=products,
            orders=orders,
            product_id=product_id,
            top_n=20,
        )
        _add_candidates(
            candidate_scores,
            purchase_based,
            "purchase_score",
            "Purchase behavior",
            0.20,
        )

    popular = get_popular_products(
        products=products,
        ratings=ratings,
        orders=orders,
        top_n=20,
    )
    _add_candidates(
        candidate_scores,
        popular,
        "popularity_score",
        "Popularity",
        0.10,
    )

    if product_id in candidate_scores:
        del candidate_scores[product_id]

    if not candidate_scores:
        return pd.DataFrame()

    scored_products = products[
        products["product_id"].isin(candidate_scores.keys())
    ].copy()

    scored_products["hybrid_score"] = scored_products["product_id"].map(
        lambda item_id: candidate_scores[item_id]["hybrid_score"]
    )
    scored_products["recommendation_sources"] = scored_products["product_id"].map(
        lambda item_id: ", ".join(sorted(candidate_scores[item_id]["sources"]))
    )

    return scored_products.sort_values(
        "hybrid_score",
        ascending=False,
    ).head(top_n)
