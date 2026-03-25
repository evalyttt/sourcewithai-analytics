"""
AI Search Optimization — Main Pipeline

Runs the full evaluation pipeline:
1. Baseline keyword search (TF-IDF)
2. Keyword search + Query Optimization (typo correction + intent expansion)
3. Semantic search (Sentence-BERT)
4. Semantic search + Query Optimization (full pipeline)

Generates comparison visualizations and detailed evaluation reports.
"""

import json
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

# ---------------------------------------------------------------------------
# Setup paths
# ---------------------------------------------------------------------------
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from search.keyword_search import KeywordSearch
from search.semantic_search import SemanticSearch
from query_optimization.query_optimizer import QueryOptimizer
from evaluation.search_evaluator import SearchEvaluator

VISUALS = os.path.join(ROOT, "visuals")
os.makedirs(VISUALS, exist_ok=True)

# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------
C_KEYWORD = "#B0BEC5"
C_KEYWORD_OPT = "#78909C"
C_SEMANTIC = "#64B5F6"
C_FULL = "#1565C0"
COLORS_4 = [C_KEYWORD, C_KEYWORD_OPT, C_SEMANTIC, C_FULL]

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
print("=" * 60)
print("AI SEARCH OPTIMIZATION PIPELINE")
print("=" * 60)

with open(os.path.join(ROOT, "data", "product_catalog.json")) as f:
    products = json.load(f)
with open(os.path.join(ROOT, "data", "search_queries.json")) as f:
    queries = json.load(f)

print(f"\nLoaded {len(products)} products, {len(queries)} queries")

# ---------------------------------------------------------------------------
# Initialize engines
# ---------------------------------------------------------------------------
print("\n--- Initializing search engines ---")
keyword_engine = KeywordSearch(products)
semantic_engine = SemanticSearch(products)
query_optimizer = QueryOptimizer(products)
evaluator = SearchEvaluator(queries)

# ---------------------------------------------------------------------------
# Pre-compute optimized queries
# ---------------------------------------------------------------------------
print("\n--- Optimizing queries ---")
optimized = {}
corrections_made = 0
expansions_made = 0
for q in queries:
    opt = query_optimizer.optimize(q["query"])
    optimized[q["id"]] = opt
    if opt["was_corrected"]:
        corrections_made += 1
    if opt["was_expanded"]:
        expansions_made += 1

print(f"Typo corrections: {corrections_made}/{len(queries)}")
print(f"Query expansions: {expansions_made}/{len(queries)}")

# Show examples
print("\nQuery Optimization Examples:")
print("-" * 50)
examples = [q for q in queries if optimized[q["id"]]["was_corrected"] or optimized[q["id"]]["was_expanded"]][:8]
for q in examples:
    opt = optimized[q["id"]]
    print(f"  [{opt['intent']:>13s}] \"{opt['original_query']}\"")
    if opt["was_corrected"] and opt["corrected_query"] != opt["original_query"]:
        print(f"  {'':>15s} -> corrected: \"{opt['corrected_query']}\"")
    if opt["was_expanded"]:
        print(f"  {'':>15s} -> expanded:  \"{opt['optimized_query']}\"")
    print()

# ---------------------------------------------------------------------------
# Evaluate 4 methods
# ---------------------------------------------------------------------------
K = 5
print("\n--- Evaluating 4 search methods ---")

# Method 1: Keyword baseline
print("\n[1/4] Keyword Search (TF-IDF baseline)...")
eval_keyword = evaluator.evaluate_all(queries, keyword_engine.search, k=K)

# Method 2: Keyword + Query Optimization
print("[2/4] Keyword + Query Optimization...")
def keyword_optimized_search(query_text, top_k=10):
    # Find corresponding optimized query
    for q in queries:
        if q["query"] == query_text:
            opt = optimized[q["id"]]
            return keyword_engine.search(opt["optimized_query"], top_k)
    return keyword_engine.search(query_text, top_k)

eval_keyword_opt = evaluator.evaluate_all(queries, keyword_optimized_search, k=K)

# Method 3: Semantic search
print("[3/4] Semantic Search (Sentence-BERT)...")
eval_semantic = evaluator.evaluate_all(queries, semantic_engine.search, k=K)

# Method 4: Semantic + Query Optimization (full pipeline)
print("[4/4] Semantic + Query Optimization (Full Pipeline)...")
def semantic_optimized_search(query_text, top_k=10):
    for q in queries:
        if q["query"] == query_text:
            opt = optimized[q["id"]]
            return semantic_engine.search(opt["optimized_query"], top_k)
    return semantic_engine.search(query_text, top_k)

eval_full = evaluator.evaluate_all(queries, semantic_optimized_search, k=K)

# ---------------------------------------------------------------------------
# Print results summary
# ---------------------------------------------------------------------------
methods = ["Keyword (TF-IDF)", "Keyword + Query Opt", "Semantic (SBERT)", "Semantic + Query Opt"]
evals = [eval_keyword, eval_keyword_opt, eval_semantic, eval_full]

print("\n" + "=" * 70)
print("RESULTS SUMMARY")
print("=" * 70)
print(f"\n{'Method':<25s} {'Search Accuracy':>16s} {'First Match Pos':>16s} {'Quality Score':>14s}")
print("-" * 70)
for name, ev in zip(methods, evals):
    o = ev["overall"]
    print(f"  {name:<23s} {o['avg_search_accuracy']:>14.1f}% "
          f"  #{o['avg_first_match_position']:>12.1f} "
          f"  {o['avg_quality_score']:>12.1f}")

baseline = eval_keyword["overall"]
full = eval_full["overall"]
print(f"\n  Improvement: "
      f"Accuracy +{full['avg_search_accuracy']-baseline['avg_search_accuracy']:.1f}pp | "
      f"First Match {baseline['avg_first_match_position']:.1f} -> {full['avg_first_match_position']:.1f} | "
      f"Quality +{full['avg_quality_score']-baseline['avg_quality_score']:.1f}")

# ---------------------------------------------------------------------------
# VISUALIZATION 1: Overall method comparison (horizontal bar)
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

metric_labels = ["Search Accuracy (%)", "First Match Position", "Quality Score (0-100)"]
metric_keys = ["avg_search_accuracy", "avg_first_match_position", "avg_quality_score"]
method_short = ["Keyword\n(TF-IDF)", "Keyword +\nQuery Opt", "Semantic\n(SBERT)", "Semantic +\nQuery Opt"]

for ax_i, (ax, label, key) in enumerate(zip(axes, metric_labels, metric_keys)):
    vals = [ev["overall"][key] for ev in evals]
    bars = ax.barh(range(4), vals, color=COLORS_4, edgecolor="white", height=0.6)
    ax.set_yticks(range(4))
    ax.set_yticklabels(method_short, fontsize=9)
    ax.set_xlabel(label, fontsize=10)
    ax.invert_yaxis()
    for bar, val in zip(bars, vals):
        if key == "avg_first_match_position":
            ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                    f"#{val:.1f}", va="center", fontsize=9, fontweight="bold")
        elif key == "avg_search_accuracy":
            ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                    f"{val:.1f}%", va="center", fontsize=9, fontweight="bold")
        else:
            ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                    f"{val:.1f}", va="center", fontsize=9, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.suptitle("Search Performance Comparison: 4 Methods", fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(VISUALS, "method_comparison.png"), dpi=150, bbox_inches="tight")
plt.close()
print("\nSaved: visuals/method_comparison.png")

# ---------------------------------------------------------------------------
# VISUALIZATION 2: Query type performance (grouped bar)
# ---------------------------------------------------------------------------
query_types = ["specific", "broad", "transactional", "vague", "typo"]
type_labels = ["Specific", "Broad", "Transactional", "Vague", "Typo"]

fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(len(query_types))
width = 0.2

for i, (name, ev, color) in enumerate(zip(methods, evals, COLORS_4)):
    vals = []
    for qt in query_types:
        if qt in ev["by_query_type"]:
            vals.append(ev["by_query_type"][qt]["avg_quality_score"])
        else:
            vals.append(0)
    bars = ax.bar(x + i * width, vals, width, label=name, color=color, edgecolor="white")
    for bar, val in zip(bars, vals):
        if val > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                    f"{val:.0f}", ha="center", va="bottom", fontsize=7, fontweight="bold")

ax.set_xlabel("Query Type", fontsize=11)
ax.set_ylabel("Quality Score (0-100)", fontsize=11)
ax.set_title("Search Quality by Query Type", fontsize=13, fontweight="bold")
ax.set_xticks(x + 1.5 * width)
ax.set_xticklabels(type_labels, fontsize=10)
ax.legend(fontsize=8, loc="upper right")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_ylim(0, 105)
plt.tight_layout()
plt.savefig(os.path.join(VISUALS, "query_type_analysis.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: visuals/query_type_analysis.png")

# ---------------------------------------------------------------------------
# VISUALIZATION 3: Category heatmap
# ---------------------------------------------------------------------------
categories = sorted(eval_keyword["by_category"].keys())
cat_short = [c.split(" ")[0] if len(c) > 15 else c for c in categories]

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

for ax_i, (name, ev, cmap_name) in enumerate([
    ("Keyword (Baseline)", eval_keyword, "Greys"),
    ("Semantic + Query Opt (Full)", eval_full, "Blues")
]):
    data = []
    for cat in categories:
        if cat in ev["by_category"]:
            s = ev["by_category"][cat]
            data.append([s["avg_search_accuracy"], s["avg_quality_score"]])
        else:
            data.append([0, 0])
    data = np.array(data)

    ax = axes[ax_i]
    im = ax.imshow(data, cmap=cmap_name, aspect="auto", vmin=0, vmax=100)
    ax.set_yticks(range(len(categories)))
    ax.set_yticklabels(cat_short, fontsize=9)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Search\nAccuracy", "Quality\nScore"], fontsize=9)
    ax.set_title(name, fontsize=11, fontweight="bold")

    for i in range(len(categories)):
        for j in range(2):
            val = data[i, j]
            text_color = "white" if val > 60 else "black"
            ax.text(j, i, f"{val:.0f}", ha="center", va="center",
                    fontsize=10, fontweight="bold", color=text_color)

fig.suptitle("Performance by Product Category", fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(VISUALS, "category_heatmap.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: visuals/category_heatmap.png")

# ---------------------------------------------------------------------------
# VISUALIZATION 4: Query optimization impact (before/after)
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# 4a: Typo queries — accuracy before/after correction
typo_queries = [q for q in queries if q["type"] == "typo"]
if typo_queries:
    before_acc = []
    after_acc = []
    labels = []
    for q in typo_queries[:10]:
        # Before: keyword with original
        r_before = evaluator.evaluate_single(
            q, keyword_engine.search(q["query"], top_k=K), K)
        # After: keyword with corrected
        opt = optimized[q["id"]]
        r_after = evaluator.evaluate_single(
            q, keyword_engine.search(opt["optimized_query"], top_k=K), K)
        before_acc.append(r_before["quality_score"])
        after_acc.append(r_after["quality_score"])
        short_q = q["query"][:20] + ("..." if len(q["query"]) > 20 else "")
        labels.append(short_q)

    y = np.arange(len(labels))
    axes[0].barh(y - 0.15, before_acc, 0.3, label="Before Correction", color=C_KEYWORD)
    axes[0].barh(y + 0.15, after_acc, 0.3, label="After Correction", color=C_FULL)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(labels, fontsize=8)
    axes[0].set_xlabel("Quality Score", fontsize=10)
    axes[0].set_title("Typo Correction Impact", fontsize=11, fontweight="bold")
    axes[0].legend(fontsize=8)
    axes[0].invert_yaxis()
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)

# 4b: Vague queries — accuracy before/after expansion
vague_queries = [q for q in queries if q["type"] == "vague"]
if vague_queries:
    before_acc = []
    after_acc = []
    labels = []
    for q in vague_queries[:10]:
        r_before = evaluator.evaluate_single(
            q, semantic_engine.search(q["query"], top_k=K), K)
        opt = optimized[q["id"]]
        r_after = evaluator.evaluate_single(
            q, semantic_engine.search(opt["optimized_query"], top_k=K), K)
        before_acc.append(r_before["quality_score"])
        after_acc.append(r_after["quality_score"])
        short_q = q["query"][:20] + ("..." if len(q["query"]) > 20 else "")
        labels.append(short_q)

    y = np.arange(len(labels))
    axes[1].barh(y - 0.15, before_acc, 0.3, label="Before Expansion", color=C_SEMANTIC)
    axes[1].barh(y + 0.15, after_acc, 0.3, label="After Expansion", color=C_FULL)
    axes[1].set_yticks(y)
    axes[1].set_yticklabels(labels, fontsize=8)
    axes[1].set_xlabel("Quality Score", fontsize=10)
    axes[1].set_title("Query Expansion Impact (Vague Queries)", fontsize=11, fontweight="bold")
    axes[1].legend(fontsize=8)
    axes[1].invert_yaxis()
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)

plt.suptitle("Query Optimization: Before vs After", fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(VISUALS, "query_optimization_impact.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: visuals/query_optimization_impact.png")

# ---------------------------------------------------------------------------
# VISUALIZATION 5: Improvement waterfall
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5))

base_val = eval_keyword["overall"]["avg_quality_score"]
opt_val = eval_keyword_opt["overall"]["avg_quality_score"]
sem_val = eval_semantic["overall"]["avg_quality_score"]
full_val = eval_full["overall"]["avg_quality_score"]

steps = ["Keyword\nBaseline", "+ Query\nOptimization", "+ Semantic\nSearch", "Full\nPipeline"]
values = [base_val, opt_val, sem_val, full_val]
increments = [base_val, opt_val - base_val, sem_val - base_val, full_val - base_val]

bar_bottoms = [0, base_val, base_val, base_val]
bar_heights = [base_val, opt_val - base_val, sem_val - base_val, full_val - base_val]
bar_colors = [C_KEYWORD, C_KEYWORD_OPT, C_SEMANTIC, C_FULL]

# Draw as waterfall
positions = [0, 1.5, 3, 4.5]
bars = ax.bar(positions, bar_heights, bottom=bar_bottoms, color=bar_colors,
              width=0.8, edgecolor="white", linewidth=1.5)

# Add value labels
for pos, bottom, height, val in zip(positions, bar_bottoms, bar_heights, values):
    if pos == 0:
        ax.text(pos, val + 1, f"{val:.1f}", ha="center", fontsize=11, fontweight="bold")
    else:
        ax.text(pos, bottom + height + 1, f"{val:.1f}\n(+{height:.1f})",
                ha="center", fontsize=10, fontweight="bold")

# Connector lines
for i in range(1, len(positions)):
    ax.plot([positions[0] + 0.4, positions[i] - 0.4],
            [base_val, base_val], color="grey", linewidth=0.8, linestyle="--")

ax.set_xticks(positions)
ax.set_xticklabels(steps, fontsize=10)
ax.set_ylabel("Quality Score (0-100)", fontsize=11)
ax.set_title("Incremental Improvement: From Keyword to Full AI Pipeline",
             fontsize=13, fontweight="bold")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_ylim(0, max(values) + 15)
plt.tight_layout()
plt.savefig(os.path.join(VISUALS, "improvement_waterfall.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: visuals/improvement_waterfall.png")

print("\n" + "=" * 60)
print("PIPELINE COMPLETE — 5 visualizations saved to visuals/")
print("=" * 60)
