"""Box-and-whisker plot of peak valuations for the five Unitard groups.

    box     = 25th to 75th percentile, with the median line inside
    whisker = furthest company within 1.5 x IQR of the box (Tukey)
    dots    = outliers beyond the whiskers      diamond = mean
The y-axis is logarithmic because valuations run from about $1B to $47B.

Needs split_groups.py and peak_valuation_candles.py (for the group colors and labels) in the same folder.

Usage:
    python peak_valuation_boxplots.py "Unitard Club - Sheet1.csv"
    python peak_valuation_boxplots.py "Unitard Club - Sheet1.csv" --plot box.png --show --label-outliers 3
"""
import argparse
from pathlib import Path

import numpy as np

from peak_valuation_candles import COLORS, LABELS
from split_groups import load_unitard, split_groups


def plot(groups, path, label_outliers=2, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

    fig, ax = plt.subplots(figsize=(11, 7))
    xs = [0, 1, 2, 3, 4.4]  # extra gap before "All"
    keys = list(groups)
    data = [groups[k]["peak_b"].to_numpy() for k in keys]
    bp = ax.boxplot(data, positions=xs, widths=0.5, patch_artist=True, whis=1.5, showmeans=True,
                    meanprops=dict(marker="D", markerfacecolor="white", markeredgecolor="#111827", markersize=6),
                    medianprops=dict(color="#111827", linewidth=2.6),
                    whiskerprops=dict(color="#374151", linewidth=1.6),
                    capprops=dict(color="#374151", linewidth=1.6),
                    flierprops=dict(marker="o", markersize=4.5, markeredgecolor="#374151", markeredgewidth=0.6),
                    boxprops=dict(edgecolor="#1F2937", linewidth=1.2), zorder=3)
    for patch, fl, k in zip(bp["boxes"], bp["fliers"], keys):
        patch.set_facecolor(COLORS[k])
        fl.set_markerfacecolor(COLORS[k])

    stats = {}
    for x, k, v, whisk_hi in zip(xs, keys, data, [bp["whiskers"][2 * i + 1].get_ydata()[1] for i in range(len(keys))]):
        g = groups[k]
        out = g[g["peak_b"] > whisk_hi].nlargest(label_outliers, "peak_b")
        prev_v, prev_off = None, -3
        for _, r in out.iterrows():  # name the biggest outliers; step down if too close to the label above
            off = prev_off - 11 if prev_v is not None and prev_v / r["peak_b"] < 1.25 else -3
            ax.annotate(f"{r['name']}  ${r['peak_b']:.1f}B", (x, r["peak_b"]), xytext=(14, off),
                        textcoords="offset points", ha="left", va="center", fontsize=8.5, color="#374151",
                        arrowprops=dict(arrowstyle="-", color="#9CA3AF", linewidth=0.7, shrinkA=0, shrinkB=3))
            prev_v, prev_off = r["peak_b"], off
        stats[k] = {"n": len(v), "median": np.median(v), "mean": v.mean(), "q1": np.percentile(v, 25),
                    "q3": np.percentile(v, 75), "whisker_hi": whisk_hi, "outliers": int((v > whisk_hi).sum())}

    ax.set_yscale("log")
    ax.set_ylim(0.8, 90)
    ticks = [1, 2, 3, 5, 10, 20, 50]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:g}B"))
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{LABELS[k]}\nn = {stats[k]['n']}\nmedian ${stats[k]['median']:.2f}B\nmean ${stats[k]['mean']:.2f}B"
                        for k in keys], fontsize=10)
    ax.set_xlim(-0.6, 6.0)
    ax.set_ylabel("Peak valuation (log scale)")
    ax.set_title("Peak valuations of Unitards, by group", loc="left", fontweight="bold", fontsize=13)
    ax.grid(axis="y", color="#E5E7EB", zorder=0)
    ax.axvline(3.7, color="#D1D5DB", linestyle=":", zorder=1)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Box = 25th to 75th percentile  ·  line = median  ·  diamond = mean  ·  "
             "whiskers = furthest point within 1.5 × IQR  ·  dots = outliers",
             fontsize=8.5, color="#6B7280")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=160)
    print(f"Saved chart to {Path(path).resolve()}")
    if show:
        plt.show()
    plt.close(fig)
    return stats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", help="path to the Unitard Club CSV")
    ap.add_argument("--plot", default="peak_valuation_boxplots.png",
                    help="where to save the chart (default: peak_valuation_boxplots.png)")
    ap.add_argument("--label-outliers", type=int, default=2, help="name the N biggest outliers per group (default 2)")
    ap.add_argument("--show", action="store_true", help="also open the chart in a window")
    a = ap.parse_args()

    groups = split_groups(load_unitard(a.csv))
    stats = plot(groups, a.plot, a.label_outliers, a.show)
    print(f"\n{'group':<22}{'n':>5}{'Q1':>7}{'median':>8}{'Q3':>7}{'whisker':>9}{'mean':>7}{'outliers':>9}")
    for k, s in stats.items():
        print(f"{k:<22}{s['n']:>5}{s['q1']:>7.2f}{s['median']:>8.2f}{s['q3']:>7.2f}{s['whisker_hi']:>9.2f}"
              f"{s['mean']:>7.2f}{s['outliers']:>9}")


if __name__ == "__main__":
    main()
