"""How likely was each outcome (the "Category" column) for each group of Unitards?

The four outcomes are Acquired, Public < $1B, Markdown and Dead / Bankrupt. Likelihood here means the
share of a group's companies that ended up in each outcome.

Left panel:  100% stacked bars, one per group (plus all Unitards), labeled with % and count.
Right panel: the same shares as dots with 95% confidence intervals (Wilson), one row per outcome, so you
             can see which differences between groups are bigger than the noise. Small groups
             (the 25 non-US deep-tech companies) have wide intervals.

Needs split_groups.py in the same folder (it supplies the loader and the groups).

Usage:
    python outcome_likelihood.py "Unitard Club - Sheet1.csv"
    python outcome_likelihood.py "Unitard Club - Sheet1.csv" --plot outcomes.png --show
"""
import argparse
import math
from pathlib import Path

import pandas as pd

from split_groups import load_unitard, split_groups

OUTCOMES = ["Acquired", "Public < $1B", "Markdown", "Dead / Bankrupt"]  # roughly best to worst
OUTCOME_COLORS = {
    "Acquired": "#16A34A",
    "Public < $1B": "#64748B",
    "Markdown": "#F59E0B",
    "Dead / Bankrupt": "#DC2626",
}
GROUP_LABELS = {
    "us_deep_tech": "US-affiliated deep tech",
    "us_non_deep_tech": "US-affiliated non-deep tech",
    "non_us_deep_tech": "Non-US deep tech",
    "non_us_non_deep_tech": "Non-US non-deep tech",
    "all": "All Unitards",
}
GROUP_COLORS = {
    "us_deep_tech": "#1D4ED8",
    "us_non_deep_tech": "#60A5FA",
    "non_us_deep_tech": "#C2410C",
    "non_us_non_deep_tech": "#F59E5B",
    "all": "#374151",
}


def wilson(k, n, z=1.96):
    """Wilson score interval for a proportion k/n."""
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def outcome_table(groups):
    """One row per (group, outcome) with count, share and 95% interval."""
    rows = []
    for key, g in groups.items():
        counts = g["category"].value_counts()
        unexpected = set(counts.index) - set(OUTCOMES)
        if unexpected:
            raise ValueError(f"Unexpected Category values: {unexpected}")
        n = len(g)
        for o in OUTCOMES:
            k = int(counts.get(o, 0))
            lo, hi = wilson(k, n)
            rows.append({"group": key, "outcome": o, "n_group": n, "count": k,
                         "share": k / n, "ci_low": lo, "ci_high": hi})
    return pd.DataFrame(rows)


def plot(table, path, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    order = list(GROUP_LABELS)  # four groups, then All
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.6), gridspec_kw={"width_ratios": [1.25, 1]})

    # Left: 100% stacked bars (All at the bottom, set apart by a gap)
    ypos = {k: y for k, y in zip(order, [4, 3, 2, 1, -0.2])}
    for key in order:
        t = table[table["group"] == key].set_index("outcome")
        left = 0.0
        for o in OUTCOMES:
            share, k = t.loc[o, "share"], t.loc[o, "count"]
            ax1.barh(ypos[key], share, left=left, color=OUTCOME_COLORS[o], edgecolor="white", height=0.66,
                     label=o if key == order[0] else None)
            if share >= 0.045:
                ax1.text(left + share / 2, ypos[key], f"{share:.0%}\n({k})", ha="center", va="center",
                         fontsize=8.5, color="white", fontweight="bold")
            left += share
    ax1.set_yticks(list(ypos.values()))
    ax1.set_yticklabels([f"{GROUP_LABELS[k]}\nn = {int(table[table['group'] == k]['n_group'].iloc[0])}" for k in order])
    ax1.set_xlim(0, 1)
    ax1.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax1.set_title("Outcome mix", loc="left", fontweight="bold")
    ax1.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.07), frameon=False, fontsize=9)
    ax1.axhline(0.6, color="#D1D5DB", linestyle=":")

    # Right: share per outcome with 95% intervals; one row per outcome, one dot per group
    offsets = {k: o for k, o in zip(order, [0.28, 0.14, 0.0, -0.14, -0.30])}
    for yi, outcome in enumerate(reversed(OUTCOMES)):
        for key in order:
            r = table[(table["group"] == key) & (table["outcome"] == outcome)].iloc[0]
            y = yi + offsets[key]
            ax2.hlines(y, r["ci_low"], r["ci_high"], color=GROUP_COLORS[key], linewidth=2)
            ax2.scatter([r["share"]], [y], color=GROUP_COLORS[key], edgecolor="#111827", s=34, zorder=5,
                        marker="D" if key == "all" else "o",
                        label=GROUP_LABELS[key] if yi == 0 else None)
    ax2.set_yticks(range(len(OUTCOMES)))
    ax2.set_yticklabels(list(reversed(OUTCOMES)))
    ax2.set_ylim(-0.55, len(OUTCOMES) - 0.4)
    ax2.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax2.set_xlim(0, None)
    ax2.set_title("Likelihood, with 95% intervals", loc="left", fontweight="bold")
    ax2.grid(axis="x", color="#E5E7EB", zorder=0)
    ax2.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.07), frameon=False, fontsize=8.5)
    for ax in (ax1, ax2):
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)

    fig.suptitle("What happened to Unitards after they fell? Outcome likelihood by group", x=0.01, ha="left",
                 fontweight="bold", fontsize=14)
    fig.text(0.01, 0.01, "Likelihood = share of the group's companies in each Category. Whiskers show the 95% Wilson interval, "
             "which is wide for small groups.", fontsize=8.5, color="#6B7280")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(path, dpi=160)
    print(f"Saved chart to {Path(path).resolve()}")
    if show:
        plt.show()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", help="path to the Unitard Club CSV")
    parser.add_argument("--plot", metavar="PNG", default="outcome_likelihood.png",
                        help="where to save the chart (default: outcome_likelihood.png)")
    parser.add_argument("--show", action="store_true", help="also open the chart in a window")
    args = parser.parse_args()

    groups = split_groups(load_unitard(args.csv))
    table = outcome_table(groups)
    plot(table, args.plot, show=args.show)

    wide = table.pivot(index="group", columns="outcome", values="share")[OUTCOMES].loc[list(GROUP_LABELS)]
    wide.index = [GROUP_LABELS[k] for k in wide.index]
    print("\nShare of each group by outcome:")
    print((wide * 100).round(1).astype(str).add("%").to_string())


if __name__ == "__main__":
    main()
