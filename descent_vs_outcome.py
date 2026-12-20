"""Is time-to-Unitard (years from peak valuation to becoming a Unitard) related to the outcome?

Tests (outcome is categorical, so no Pearson/Spearman on the category itself):
  * Kruskal-Wallis: do the four outcomes have different descent-time distributions?
  * Eta-squared (H-based) as the effect size.
  * Pairwise Mann-Whitney U with Holm correction, to see which outcomes differ.
  * Spearman rho for each outcome vs. "the rest" (does a longer descent make that outcome more likely?).
Plot: strip + box per outcome, and the share of each outcome by descent time bucket.

Needs split_groups.py, descent_velocity.py and outcome_likelihood.py in the same folder; scipy installed.

Usage:
    python descent_vs_outcome.py "Unitard Club - Sheet1.csv"
    python descent_vs_outcome.py "Unitard Club - Sheet1.csv" --plot out.png --show
"""
import argparse
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats

from descent_velocity import descent_years
from outcome_likelihood import OUTCOMES, OUTCOME_COLORS
from split_groups import load_unitard


def holm(pvals):
    order = np.argsort(pvals)
    adj, running = np.empty(len(pvals)), 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(pvals) - rank) * pvals[i])
        adj[i] = min(1.0, running)
    return adj


def analyze(df):
    d = df.assign(descent=descent_years(df))
    d = d[d["category"].isin(OUTCOMES)]
    samples = {o: d.loc[d["category"] == o, "descent"].to_numpy() for o in OUTCOMES}

    h, p = stats.kruskal(*samples.values())
    n, k = len(d), len(OUTCOMES)
    eta2 = max(0.0, (h - k + 1) / (n - k))

    pairs = list(combinations(OUTCOMES, 2))
    raw = [stats.mannwhitneyu(samples[a], samples[b], alternative="two-sided").pvalue for a, b in pairs]
    pair_df = pd.DataFrame({"a": [a for a, _ in pairs], "b": [b for _, b in pairs],
                            "median_a": [np.median(samples[a]) for a, _ in pairs],
                            "median_b": [np.median(samples[b]) for _, b in pairs],
                            "p": raw, "p_holm": holm(np.array(raw))})

    rows = []
    for o in OUTCOMES:
        rho, rp = stats.spearmanr(d["descent"], (d["category"] == o).astype(int))
        s = samples[o]
        rows.append({"outcome": o, "n": len(s), "mean": s.mean(), "median": np.median(s),
                     "q1": np.percentile(s, 25), "q3": np.percentile(s, 75), "rho_vs_rest": rho, "p": rp})
    return d, pd.DataFrame(rows), pair_df, (h, p, eta2)


def plot(d, path, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(0)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.1, 1]})

    for i, o in enumerate(OUTCOMES):
        v = d.loc[d["category"] == o, "descent"].to_numpy()
        a1.scatter(i + rng.uniform(-0.22, 0.22, len(v)), v + rng.uniform(-0.12, 0.12, len(v)), s=14,
                   color=OUTCOME_COLORS[o], alpha=0.55, edgecolor="none", zorder=2)
        a1.boxplot(v, positions=[i], widths=0.5, showfliers=False, zorder=3,
                   boxprops=dict(color="#111827"), medianprops=dict(color="#111827", linewidth=2.4),
                   whiskerprops=dict(color="#374151"), capprops=dict(color="#374151"))
        a1.annotate(f"median {np.median(v):.0f}", (i, v.max() + 0.4), ha="center", fontsize=9, color="#374151")
    a1.set_xticks(range(len(OUTCOMES)))
    a1.set_xticklabels([f"{o}\n(n={(d['category'] == o).sum()})" for o in OUTCOMES])
    a1.set_ylabel("Years from peak to becoming a Unitard")
    a1.set_title("Descent time by outcome", loc="left", fontweight="bold")

    buckets = pd.cut(d["descent"], [-1, 0, 1, 2, 100], labels=["0 yrs", "1 yr", "2 yrs", "3+ yrs"])
    share = pd.crosstab(buckets, d["category"], normalize="index")[OUTCOMES] * 100
    counts = buckets.value_counts().reindex(share.index)
    bottom = np.zeros(len(share))
    for o in OUTCOMES:
        a2.bar(range(len(share)), share[o], bottom=bottom, color=OUTCOME_COLORS[o], label=o,
               edgecolor="white")
        bottom += share[o].to_numpy()
    a2.set_xticks(range(len(share)))
    a2.set_xticklabels([f"{b}\n(n={c})" for b, c in zip(share.index, counts)])
    a2.set_ylabel("Share of companies in bucket (%)")
    a2.set_xlabel("Descent time")
    a2.set_title("Outcome mix by descent time", loc="left", fontweight="bold")
    a2.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2)

    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)
        a.grid(axis="y", color="#E5E7EB", zorder=0)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    if show:
        plt.show()
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--plot", default="descent_vs_outcome.png")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()

    d, summ, pairs, (h, p, eta2) = analyze(load_unitard(a.csv))
    plot(d, a.plot, a.show)

    pd.set_option("display.width", 140)
    print(summ.round(3).to_string(index=False))
    print(f"\nKruskal-Wallis H={h:.2f}, p={p:.4f}, eta^2={eta2:.3f} (n={len(d)})")
    print("\nPairwise Mann-Whitney (Holm-adjusted):")
    print(pairs.round(4).to_string(index=False))
    print("\nrho_vs_rest > 0: longer descents make that outcome more likely.")


if __name__ == "__main__":
    main()
