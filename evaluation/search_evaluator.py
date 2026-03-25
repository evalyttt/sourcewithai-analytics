"""
Search quality evaluation framework.

Measures search performance using intuitive metrics:
- Search Accuracy: % of relevant items in top-K results
- First Match Position: how quickly the first relevant result appears
- Quality Score: overall ranking quality (0-100 scale)

Provides per-category and per-query-type breakdowns.
"""

import numpy as np
from collections import defaultdict


class SearchEvaluator:
    """Evaluate search result quality with interpretable metrics."""

    def __init__(self, queries: list[dict]):
        self.queries = queries

    def evaluate_single(self, query: dict, results: list[dict], k: int = 5) -> dict:
        """Evaluate a single query's search results."""
        relevant_ids = set(query["relevant_product_ids"])
        result_ids = [r["product_id"] for r in results[:k]]

        # Search Accuracy: precision@k as percentage
        hits = sum(1 for rid in result_ids if rid in relevant_ids)
        accuracy = (hits / k) * 100 if k > 0 else 0.0

        # First Match Position: reciprocal rank (converted to position)
        first_pos = None
        for i, rid in enumerate(result_ids):
            if rid in relevant_ids:
                first_pos = i + 1
                break
        if first_pos is None:
            # If no match in top-k, set to k+1
            first_pos = k + 1
        mrr = 1.0 / first_pos

        # Quality Score: nDCG@k normalized to 0-100
        dcg = 0.0
        for i, rid in enumerate(result_ids):
            if rid in relevant_ids:
                dcg += 1.0 / np.log2(i + 2)
        # Ideal DCG
        ideal_hits = min(len(relevant_ids), k)
        idcg = sum(1.0 / np.log2(i + 2) for i in range(ideal_hits))
        ndcg = (dcg / idcg) * 100 if idcg > 0 else 0.0

        return {
            "query_id": query["id"],
            "query": query["query"],
            "category": query["category"],
            "type": query["type"],
            "search_accuracy": round(accuracy, 1),
            "first_match_position": first_pos,
            "mrr": round(mrr, 3),
            "quality_score": round(ndcg, 1),
            "hits_in_top_k": hits,
        }

    def evaluate_all(self, queries: list[dict],
                     search_fn, k: int = 5) -> dict:
        """Evaluate all queries against a search function."""
        results_list = []
        for q in queries:
            search_results = search_fn(q["query"], top_k=k)
            eval_result = self.evaluate_single(q, search_results, k)
            results_list.append(eval_result)

        # Aggregate
        overall = {
            "avg_search_accuracy": np.mean([r["search_accuracy"] for r in results_list]),
            "avg_first_match_position": np.mean([r["first_match_position"] for r in results_list]),
            "avg_quality_score": np.mean([r["quality_score"] for r in results_list]),
            "total_queries": len(results_list),
        }

        # Per-category breakdown
        by_category = defaultdict(list)
        for r in results_list:
            by_category[r["category"]].append(r)

        category_stats = {}
        for cat, cat_results in by_category.items():
            category_stats[cat] = {
                "n_queries": len(cat_results),
                "avg_search_accuracy": round(np.mean([r["search_accuracy"] for r in cat_results]), 1),
                "avg_first_match_position": round(np.mean([r["first_match_position"] for r in cat_results]), 1),
                "avg_quality_score": round(np.mean([r["quality_score"] for r in cat_results]), 1),
            }

        # Per-type breakdown
        by_type = defaultdict(list)
        for r in results_list:
            by_type[r["type"]].append(r)

        type_stats = {}
        for qtype, type_results in by_type.items():
            type_stats[qtype] = {
                "n_queries": len(type_results),
                "avg_search_accuracy": round(np.mean([r["search_accuracy"] for r in type_results]), 1),
                "avg_first_match_position": round(np.mean([r["first_match_position"] for r in type_results]), 1),
                "avg_quality_score": round(np.mean([r["quality_score"] for r in type_results]), 1),
            }

        # Identify worst-performing queries
        worst_queries = sorted(results_list, key=lambda x: x["quality_score"])[:10]

        return {
            "overall": overall,
            "by_category": dict(category_stats),
            "by_query_type": dict(type_stats),
            "worst_queries": worst_queries,
            "per_query": results_list,
        }
