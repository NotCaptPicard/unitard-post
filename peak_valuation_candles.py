"""Candlestick chart of peak valuations for the five Unitard groups.

Each candle summarizes one group's distribution of peak valuations ($B):
    wick  = lowest to highest peak valuation in the group
    body  = 25th to 75th percentile (the middle half of companies)
    line  = median          diamond = mean
The y-axis is logarithmic because valuations run from about $1B to $47B.

Needs split_groups.py in the same folder (it supplies the loader and the five groups).

Usage:
    python peak_valuation_candles.py "Unitard Club - Sheet1.csv"
    python peak_valuation_candles.py "Unitard Club - Sheet1.csv" --plot candles.png --show
"""
import argparse
from pathlib import Path

from split_groups import load_unitard, split_groups

LABELS = {
    "us_deep_tech": "US-affiliated\ndeep tech",
    "us_non_deep_tech": "US-affiliated\nnon-deep tech",
    "non_us_deep_tech": "Non-US\ndeep tech",
    "non_us_non_deep_tech": "Non-US\nnon-deep tech",
    "all": "All\nUnitards",
}
COLORS = {  # region sets the hue, deep tech gets the darker shade
    "us_deep_tech": "#1D4ED8",
    "us_non_deep_tech": "#93B4F5",
    "non_us_deep_tech": "#C2410C",
    "non_us_non_deep_tech": "#F4A77A",
    "all": "#6B7280",
}


def candle_stats(g):
    s = g["peak_b"]
    top = g.loc[s.idxmax()]
    return {
        "n": len(s), "low": s.min(), "q1": s.quantile(0.25), "median": s.median(),
        "q3": s.quantile(0.75), "high": s.max(), "mean": s.mean(),
        "top_name": top["name"], "total": s.sum(),
    }


def plot(groups, path, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

    fig, ax = plt.subplots(figsize=(11, 7))
    xs = [0, 1, 2, 3, 4.4]  # extra gap before "All"
    stats = {}
    for x, (key, g) in zip(xs, groups.items()):
        st = stats[key] = candle_stats(g)
        c = COLORS[key]
        ax.vlines(x, st["low"], st["high"], color="#374151", linewidth=1.6, zorder=2)          # wick
        ax.bar(x, st["q3"] - st["q1"], bottom=st["q1"], width=0.5, color=c,
               edgecolor="#1F2937", linewidth=1.2, zorder=3)                                   # body
        ax.hlines(st["median"], x - 0.25, x + 0.25, color="#111827", linewidth=2.6, zorder=4)  # median
        ax.scatter([x], [st["mean"]], marker="D", s=46, color="white", edgecolor="#111827",
                   linewidth=1.2, zorder=5)                                                    # mean
        ax.annotate(f"{st['top_name']}  ${st['high']:.1f}B", (x, st["high"]), xytext=(0, 7),
                    textcoords="offset points", ha="center", fontsize=9, color="#374151")

    ax.set_yscale("log")
    ax.set_ylim(0.8, 90)
    ticks = [1, 2, 3, 5, 10, 20, 50]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:g}B"))
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{LABELS[k]}\nn = {stats[k]['n']}\nmedian ${stats[k]['median']:.2f}B\nmean ${stats[k]['mean']:.2f}B"
                        for k in groups], fontsize=10)
    ax.set_xlim(-0.6, 5.5)
    ax.set_ylabel("Peak valuation (log scale)")
    ax.set_title("Peak valuations of Unitards, by group", loc="left", fontweight="bold", fontsize=13)
    ax.grid(axis="y", color="#E5E7EB", zorder=0)
    ax.axvline(3.7, color="#D1D5DB", linestyle=":", zorder=1)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.text(0.01, 0.01, "Wick = lowest to highest peak  ·  body = 25th to 75th percentile  ·  line = median  ·  diamond = mean",
             fontsize=8.5, color="#6B7280")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=160)
    print(f"Saved chart to {Path(path).resolve()}")
    if show:
        plt.show()
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", help="path to the Unitard Club CSV")
    parser.add_argument("--plot", metavar="PNG", default="peak_valuation_candles.png",
                        help="where to save the chart (default: peak_valuation_candles.png)")
    parser.add_argument("--show", action="store_true", help="also open the chart in a window")
    args = parser.parse_args()

    groups = split_groups(load_unitard(args.csv))
    stats = plot(groups, args.plot, show=args.show)

    print(f"\n{'group':<22}{'n':>5}{'low':>7}{'Q1':>7}{'median':>8}{'Q3':>7}{'high':>7}{'mean':>7}  highest")
    for key, st in stats.items():
        print(f"{key:<22}{st['n']:>5}{st['low']:>7.2f}{st['q1']:>7.2f}{st['median']:>8.2f}"
              f"{st['q3']:>7.2f}{st['high']:>7.2f}{st['mean']:>7.2f}  {st['top_name']}")


if __name__ == "__main__":
    main()
