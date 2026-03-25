# AI Search Optimization

Query optimization and semantic search pipeline that improves product search accuracy on a B2B e-commerce platform with 446 SKUs across 8 categories.

## Overview

Built an end-to-end search optimization pipeline that combines query rewriting with semantic search to improve how buyers find products. The system classifies query intent, corrects typos, expands vague queries, and leverages sentence embeddings to match products by meaning rather than exact keywords — improving overall search quality by 18.6% over the keyword baseline.

## Pipeline

The pipeline evaluates four methods incrementally to isolate each optimization's contribution:

1. **Keyword Baseline** — TF-IDF with cosine similarity (standard text matching)
2. **Keyword + Query Optimization** — Adds typo correction, intent classification, and query expansion
3. **Semantic Search** — Sentence-BERT embeddings (all-MiniLM-L6-v2) for meaning-based matching
4. **Full Pipeline** — Semantic search + query optimization (best results)

## Results

| Method | Search Accuracy | First Match Position | Quality Score |
|--------|:-:|:-:|:-:|
| Keyword (TF-IDF) | 65.6% | #2.1 | 66.3 |
| Keyword + Query Opt | 73.3% | #1.7 | 74.4 |
| Semantic (SBERT) | 75.1% | #1.4 | 76.9 |
| **Full Pipeline** | **77.5%** | **#1.4** | **78.6** |

**Improvement: +11.9pp accuracy, +12.3 quality score, first relevant match moves from position 2.1 to 1.4**

### Impact by Query Type

| Query Type | Baseline Quality | Full Pipeline Quality | Improvement |
|------------|:-:|:-:|:-:|
| Vague ("something for food storage") | 39 | 78 | +39 |
| Typo ("corrugted box") | 46 | 84 | +38 |
| Broad ("industrial supplies") | 57 | 67 | +10 |
| Transactional ("buy LED bulbs cheap") | 66 | 68 | +2 |
| Specific ("corrugated box 12x12") | 83 | 81 | -2 (already high) |

Vague and typo queries — the most common pain points in B2B search — see the largest gains.

## Visualizations

### Search Method Comparison
![Method Comparison](visuals/method_comparison.png)

### Quality by Query Type
![Query Type Analysis](visuals/query_type_analysis.png)

### Category Performance Heatmap
![Category Heatmap](visuals/category_heatmap.png)

### Query Optimization Before/After
![Query Optimization Impact](visuals/query_optimization_impact.png)

### Incremental Improvement Breakdown
![Improvement Waterfall](visuals/improvement_waterfall.png)

## Query Optimization Module

The query optimizer classifies each query by intent and applies targeted rewrites:

- **Typo Correction** — Dictionary lookup for common misspellings + fuzzy matching (edit distance) for unknown typos. Only applied to queries classified as typo intent to avoid false corrections.
- **Query Expansion** — Vague queries like "something for food storage" are expanded with relevant category and product terms to improve recall.
- **Intent Classification** — Queries are classified as specific, broad, transactional, vague, or typo. Specific queries are left unmodified (already well-formed).

Stats: 21/114 typo corrections applied, 35/114 queries expanded.

## Tools & Technologies

- **Python**: sentence-transformers, PyTorch, scikit-learn, pandas, matplotlib
- **NLP**: Sentence-BERT (all-MiniLM-L6-v2), TF-IDF, cosine similarity
- **Query Optimization**: Intent classification, edit-distance typo correction, query expansion

## Project Structure

```
├── main.py                          # Pipeline orchestrator & visualization
├── data/
│   ├── generate_data.py             # Synthetic catalog & query generator
│   ├── product_catalog.json         # 446 products, 8 categories
│   └── search_queries.json          # 114 queries, 5 intent types
├── search/
│   ├── keyword_search.py            # TF-IDF baseline engine
│   └── semantic_search.py           # Sentence-BERT search engine
├── query_optimization/
│   └── query_optimizer.py           # Intent classifier & query rewriter
├── evaluation/
│   └── search_evaluator.py          # Accuracy, first match, quality scoring
└── visuals/                         # Generated charts
```

## How to Run

```bash
pip install sentence-transformers scikit-learn pandas matplotlib
python data/generate_data.py    # Generate product catalog & queries
python main.py                  # Run full pipeline & generate visuals
```
