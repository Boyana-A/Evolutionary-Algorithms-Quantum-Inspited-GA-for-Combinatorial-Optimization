"""Build slide-sized figures from results/comparison (run from the repo root)."""
import glob
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

folder = sorted(glob.glob("results/comparison/*"))[-1]
conv = pd.read_parquet(f"{folder}/convergence.parquet")
runs = pd.read_parquet(f"{folder}/runs.parquet")
COL = {"qiga": "#2a76d2", "classical_ga": "#e8663a", "random_search": "#1fa87a"}
NAME = {"qiga": "QIGA", "classical_ga": "Classical GA", "random_search": "Random search"}
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
grid = np.arange(0, 30001, 100)
ref = runs.groupby("problem")["reference"].first()
# TSP has no stored optimum: the reference is the best tour found by any run
ref = ref.fillna(conv.groupby("problem").fitness.min())
runs["reference"] = runs.problem.map(ref)


def gap_curve(problem, algo):
    d = conv[(conv.problem == problem) & (conv.algorithm == algo)]
    curves = []
    for _, g in d.groupby("seed"):
        g = g.sort_values("evaluations")
        idx = np.searchsorted(g.evaluations.values, grid, side="right") - 1
        f = np.where(idx >= 0, g.fitness.values[np.clip(idx, 0, None)], np.nan)
        r = ref[problem]
        curves.append(np.abs(f - r) / abs(r) * 100)
    return np.nanpercentile(np.array(curves), [25, 50, 75], axis=0)


def panel(ax, problem, title):
    for a in COL:
        lo, md, hi = gap_curve(problem, a)
        ax.plot(grid, md, color=COL[a], lw=2.5, label=NAME[a])
        ax.fill_between(grid, lo, hi, color=COL[a], alpha=0.18, lw=0)
    ax.set_title(title)
    ax.set_xlabel("fitness evaluations")
    ax.set_ylabel("gap to reference (%)")
    ax.grid(alpha=0.3)


for tag, problems in {
    "conv_knapsack": [("knapsack-strongly_correlated-n250-s0", "Knapsack (strongly corr., n=250)"), ("knapsack-uncorrelated-n250-s0", "Knapsack (uncorrelated, n=250)")],
    "conv_tsp": [("tsp-euclid-n30-s0", "TSP, n=30"), ("tsp-euclid-n100-s0", "TSP, n=100")],
}.items():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, (p, t) in zip(axes, problems):
        panel(ax, p, t)
    axes[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(f"presentation/figures/{tag}.pdf")
    plt.close(fig)

# final-gap bar chart over all instances
g = runs.assign(gap=lambda d: np.abs(d.best_fitness - d.reference) / d.reference.abs() * 100)
m = g.groupby(["problem", "algorithm"]).gap.mean().unstack()[["qiga", "classical_ga"]]
labels = ["K-sc 100", "K-sc 250", "K-sc 500", "K-unc 250", "K-wc 250", "TSP 30", "TSP 50", "TSP 100"]
order = ["knapsack-strongly_correlated-n100-s0", "knapsack-strongly_correlated-n250-s0", "knapsack-strongly_correlated-n500-s0",
         "knapsack-uncorrelated-n250-s0", "knapsack-weakly_correlated-n250-s0", "tsp-euclid-n30-s0", "tsp-euclid-n50-s0", "tsp-euclid-n100-s0"]
m = m.loc[order]
fig, ax = plt.subplots(figsize=(11, 4.2))
x = np.arange(len(m))
ax.bar(x - 0.2, m.qiga, 0.4, color=COL["qiga"], label="QIGA")
ax.bar(x + 0.2, m.classical_ga, 0.4, color=COL["classical_ga"], label="Classical GA")
ax.set_xticks(x, labels)
ax.set_ylabel("mean final gap (%)")
ax.legend(frameon=False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig("presentation/figures/final_gap.pdf")
