"""Scatter of every Unitard: year its valuation peaked (x) vs. its peak valuation (y, log scale).

Dot colors come from peak_valuation_candles.COLORS, one per group
(US/non-US x deep tech/non-deep tech). Needs split_groups.py and
peak_valuation_candles.py in the same folder.

Usage:
    python peak_year_scatter.py "Unitard Club - Sheet1.csv"
    python peak_year_scatter.py "Unitard Club - Sheet1.csv" --plot out.png --show --label-top 12
"""
import argparse

import numpy as np

from peak_valuation_candles import COLORS, LABELS
from split_groups import load_unitard, split_groups

GROUPS = ["us_non_deep_tech", "non_us_non_deep_tech", "us_deep_tech", "non_us_deep_tech"]  # deep tech drawn on top


def plot(groups, path, label_top=10, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(0)
    fig, ax = plt.subplots(figsize=(11, 6.5))
    for key in GROUPS:
        g = groups[key].dropna(subset=["peak_year"])
        jitter = rng.uniform(-0.28, 0.28, len(g))  # spread dots within each year column
        ax.scatter(g["peak_year"] + jitter, g["peak_b"], s=34, color=COLORS[key],
                   edgecolor="#1F2937", linewidth=0.5, alpha=0.9, zorder=3,
                   label=f"{LABELS[key].replace(chr(10), ' ')} (n={len(g)})")

    all_df = groups["all"].dropna(subset=["peak_year"])
    for _, r in all_df.nlargest(label_top, "peak_b").iterrows():
        ax.annotate(r["name"], (r["peak_year"], r["peak_b"]), xytext=(6, 3),
                    textcoords="offset points", fontsize=8, color="#374151")

    # median peak valuation per year
    med = all_df.groupby("peak_year")["peak_b"].median()
    ax.plot(med.index, med.values, color="#111827", linewidth=1.2, linestyle="--", zorder=2,
            label="Median, all Unitards")

    ax.set_yscale("log")
    ticks = [1, 2, 5, 10, 20, 50]
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"${t}B" for t in ticks])
    years = sorted(all_df["peak_year"].astype(int).unique())
    ax.set_xticks(range(years[0], years[-1] + 1))
    ax.set_xlim(years[0] - 0.6, years[-1] + 0.6)
    ax.set_xlabel("Year valuation peaked")
    ax.set_ylabel("Peak valuation (log scale)")
    ax.set_title("When each Unitard peaked, and how high", fontsize=14, fontweight="bold", loc="left")
    ax.grid(color="#E5E7EB", zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    if show:
        plt.show()
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--plot", default="peak_year_scatter.png", help="output image (default: peak_year_scatter.png)")
    p.add_argument("--label-top", type=int, default=10, help="label the N highest peaks (default 10)")
    p.add_argument("--show", action="store_true")
    a = p.parse_args()

    groups = split_groups(load_unitard(a.csv))
    plot(groups, a.plot, a.label_top, a.show)

    df = groups["all"]
    t = df.groupby("peak_year")["peak_b"].agg(["count", "median", "max"])
    print(t.round(2).to_string())


if __name__ == "__main__":
    main()
