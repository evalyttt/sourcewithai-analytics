"""
Baseline keyword search using TF-IDF.
"""

import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KeywordSearch:
    """TF-IDF based keyword search engine."""

    def __init__(self, products: list[dict]):
        self.products = products
        self.product_ids = [p["id"] for p in products]
        corpus = [self._build_doc(p) for p in products]
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=5000,
            ngram_range=(1, 2)
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)

    def _build_doc(self, product: dict) -> str:
        return " ".join([
            product["title"],
            product["description"],
            product["category"],
            product["material"],
            " ".join(product["attributes"])
        ])

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        top_indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for idx in top_indices:
            results.append({
                "product_id": self.product_ids[idx],
                "score": float(scores[idx]),
                "title": self.products[idx]["title"],
                "category": self.products[idx]["category"]
            })
        return results
