"""How quickly did the startups in each group fall from their peak to Unitard status?

"Descent time" = the year a company became a Unitard minus the year of its peak valuation.
A short descent time means a fast fall (0 = peak and Unitard in the same year). Both years are
whole years in the data, so descent times are accurate to about a year.

Left panel:  cumulative share of each group that had become Unitards within N years of its peak.
             A curve that rises faster means a faster descent.
Right panel: spread of descent times per group (dot = median, thick bar = middle half,
             thin bar = 10th to 90th percentile, diamond = mean).

"All Unitards" is skipped because it would just be the four groups combined.

Needs split_groups.py in the same folder (it supplies the loader and the groups).

Usage:
    python descent_velocity.py "Unitard Club - Sheet1.csv"
    python descent_velocity.py "Unitard Club - Sheet1.csv" --plot descent.png --show
"""
import argparse
from pathlib import Path

import numpy as np

from split_groups import load_unitard, split_groups

TITLES = {
    "us_deep_tech": "US-affiliated deep tech",
    "us_non_deep_tech": "US-affiliated non-deep tech",
    "non_us_deep_tech": "Non-US deep tech",
    "non_us_non_deep_tech": "Non-US non-deep tech",
}
COLORS = {
    "us_deep_tech": "#1D4ED8",
    "us_non_deep_tech": "#60A5FA",
    "non_us_deep_tech": "#C2410C",
    "non_us_non_deep_tech": "#F59E5B",
}


def descent_years(df):
    """Years from peak valuation to becoming a Unitard, one value per company."""
    unitard_year = df["unitard_raw"].str.extract(r"(\d{4})")[0].astype(int)
    return unitard_year - df["peak_year"].astype(int)


def summarize(groups):
    rows = {}
    for key, g in groups.items():
        if key == "all":
            continue
        d = descent_years(g)
        slowest = g.loc[d.idxmax(), "name"]
        rows[key] = {
            "n": len(d), "median": d.median(), "mean": d.mean(),
            "q1": d.quantile(0.25), "q3": d.quantile(0.75),
            "p10": d.quantile(0.10), "p90": d.quantile(0.90),
            "within_1y": (d <= 1).mean(), "five_plus": (d >= 5).mean(),
            "slowest": f"{slowest} ({d.max()} yrs)", "d": d,
        }
    return rows


def plot(groups, path, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    stats = summarize(groups)
    xmax = int(max(s["d"].max() for s in stats.values()))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.5, 1]})

    # Left: cumulative share that had become Unitards within N years of peak
    xs = np.arange(0, xmax + 1)
    for key, s in stats.items():
        ys = np.array([(s["d"] <= x).mean() for x in xs])
        ax1.step(xs, ys, where="post", color=COLORS[key], linewidth=2.4,
                 label=f"{TITLES[key]} (n = {s['n']})")
        ax1.scatter([s["median"]], [0.5], color=COLORS[key], edgecolor="#111827", zorder=5, s=40)
    ax1.axhline(0.5, color="#9CA3AF", linestyle=":", linewidth=1)
    ax1.set_xlim(0, xmax)
    ax1.set_ylim(0, 1.02)
    ax1.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax1.set_xlabel("Years after peak valuation")
    ax1.set_ylabel("Share of group that had become Unitards")
    ax1.set_title("How fast each group fell", loc="left", fontweight="bold")
    ax1.legend(loc="lower right", frameon=False, fontsize=9)
    ax1.grid(color="#E5E7EB")
    ax1.text(xmax * 0.98, 0.52, "median (dots)", ha="right", fontsize=8.5, color="#6B7280")

    # Right: spread of descent times
    for i, (key, s) in enumerate(reversed(list(stats.items()))):
        ax2.hlines(i, s["p10"], s["p90"], color=COLORS[key], linewidth=2)
        ax2.hlines(i, s["q1"], s["q3"], color=COLORS[key], linewidth=11)
        ax2.scatter([s["median"]], [i], color="white", edgecolor="#111827", s=60, zorder=5)
        ax2.scatter([s["mean"]], [i], marker="D", color="#111827", s=34, zorder=6)
        unit = "yr" if s["median"] == 1 else "yrs"
        ax2.text(xmax * 1.0, i + 0.28, f"median {s['median']:g} {unit} · mean {s['mean']:.1f}",
                 ha="right", fontsize=8.5, color="#374151")
    ax2.set_yticks(range(len(stats)))
    ax2.set_yticklabels([TITLES[k] for k in reversed(list(stats))])
    ax2.set_xlim(0, xmax)
    ax2.set_ylim(-0.6, len(stats) - 0.35)
    ax2.set_xlabel("Years from peak to Unitard")
    ax2.set_title("Spread of descent times", loc="left", fontweight="bold")
    ax2.grid(axis="x", color="#E5E7EB")
    for ax in (ax1, ax2):
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)

    fig.suptitle("Descent velocity: how quickly Unitards fell from peak valuation", x=0.01, ha="left",
                 fontweight="bold", fontsize=14)
    fig.text(0.01, 0.01, "Years = year became a Unitard minus year of peak valuation (whole years, so 0 means the same year).  "
             "Left of a curve = faster.", fontsize=8.5, color="#6B7280")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(path, dpi=160)
    print(f"Saved chart to {Path(path).resolve()}")
    if show:
        plt.show()
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", help="path to the Unitard Club CSV")
    parser.add_argument("--plot", metavar="PNG", default="descent_velocity.png",
                        help="where to save the chart (default: descent_velocity.png)")
    parser.add_argument("--show", action="store_true", help="also open the chart in a window")
    args = parser.parse_args()

    groups = split_groups(load_unitard(args.csv))
    neg = (descent_years(groups["all"]) < 0).sum()
    if neg:
        print(f"Note: {neg} companies have a Unitard year earlier than their peak year; they are kept as-is.")
    stats = plot(groups, args.plot, show=args.show)

    print(f"\n{'group':<30}{'n':>5}{'median':>8}{'mean':>7}{'<=1 yr':>8}{'5+ yrs':>8}  slowest")
    for key, s in stats.items():
        print(f"{TITLES[key]:<30}{s['n']:>5}{s['median']:>8g}{s['mean']:>7.1f}"
              f"{s['within_1y']:>8.0%}{s['five_plus']:>8.0%}  {s['slowest']}")


if __name__ == "__main__":
    main()
