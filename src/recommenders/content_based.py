from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def build_product_text(products):
    products = products.copy()

    products["name"] = products["name"].fillna("")
    products["category"] = products["category"].fillna("")
    products["brand"] = products["brand"].fillna("")
    products["description"] = products["description"].fillna("")

    products["combined_text"] = (
        products["name"] + " "
        + products["category"] + " "
        + products["brand"] + " "
        + products["description"]
    )

    return products


def get_similar_products(products, product_id, top_n=5):
    products = build_product_text(products)

    tfidf = TfidfVectorizer(stop_words="english")
    tfidf_matrix = tfidf.fit_transform(products["combined_text"])

    similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)

    product_index = products[products["product_id"] == product_id].index

    if len(product_index) == 0:
        return []

    product_index = product_index[0]

    similarity_scores = list(enumerate(similarity_matrix[product_index]))

    similarity_scores = sorted(
        similarity_scores,
        key=lambda item: item[1],
        reverse=True
    )

    similar_indices = [
        index for index, score in similarity_scores[1:top_n + 1]
    ]

    result = products.iloc[similar_indices].copy()
    result["similarity_score"] = [
        score for index, score in similarity_scores[1:top_n + 1]
    ]

    return result