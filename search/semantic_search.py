"""
Semantic search using Sentence-BERT embeddings.
"""

import numpy as np
from sentence_transformers import SentenceTransformer


class SemanticSearch:
    """Sentence-BERT based semantic search engine."""

    def __init__(self, products: list[dict], model_name: str = "all-MiniLM-L6-v2"):
        self.products = products
        self.product_ids = [p["id"] for p in products]
        self.model = SentenceTransformer(model_name)

        corpus = [self._build_doc(p) for p in products]
        print(f"Encoding {len(corpus)} products with {model_name}...")
        self.embeddings = self.model.encode(corpus, show_progress_bar=True,
                                             normalize_embeddings=True)
        print("Product embeddings ready.")

    def _build_doc(self, product: dict) -> str:
        return " ".join([
            product["title"],
            product["description"],
            product["material"],
            " ".join(product["attributes"])
        ])

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        query_emb = self.model.encode([query], normalize_embeddings=True)
        scores = np.dot(self.embeddings, query_emb.T).flatten()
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
