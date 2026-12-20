"""When did the companies in each of the four groups become Unitards?

One panel per group (the "All" group is skipped, since it would just be the sum of the four),
showing how many companies became Unitards in each year. The dashed line marks the group's
median year. Panels have their own y-axes by default because the groups differ a lot in size
(for example 284 vs 25 companies); use --shared-y to put them on one scale.

"Became a unitard" is month-level for some companies ("Nov 2026") and year-only for the rest
("2024"), so everything is counted by year.

Needs split_groups.py in the same folder (it supplies the loader and the groups).

Usage:
    python unitard_timing.py "Unitard Club - Sheet1.csv"
    python unitard_timing.py "Unitard Club - Sheet1.csv" --shared-y --plot timing.png --show
"""
import argparse
from pathlib import Path

import pandas as pd

from split_groups import load_unitard, split_groups

TITLES = {
    "us_deep_tech": "US-affiliated deep tech",
    "us_non_deep_tech": "US-affiliated non-deep tech",
    "non_us_deep_tech": "Non-US deep tech",
    "non_us_non_deep_tech": "Non-US non-deep tech",
}
COLORS = {
    "us_deep_tech": "#1D4ED8",
    "us_non_deep_tech": "#93B4F5",
    "non_us_deep_tech": "#C2410C",
    "non_us_non_deep_tech": "#F4A77A",
}


def unitard_year(df):
    return df["unitard_raw"].str.extract(r"(\d{4})")[0].astype(int)


def yearly_counts(groups):
    """Companies per year for each of the four groups, with zeros filled in."""
    all_years = unitard_year(groups["all"])
    years = range(all_years.min(), all_years.max() + 1)
    counts = {}
    for key, g in groups.items():
        if key == "all":
            continue
        counts[key] = unitard_year(g).value_counts().reindex(years, fill_value=0).sort_index()
    return pd.DataFrame(counts), unitard_year


def plot(groups, path, shared_y=False, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    counts, _ = yearly_counts(groups)
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), sharex=True, sharey=shared_y)
    for ax, key in zip(axes.flat, counts.columns):
        c = counts[key]
        ax.bar(c.index, c.values, color=COLORS[key], edgecolor="#1F2937", linewidth=0.6, width=0.8, zorder=3)
        median_year = unitard_year(groups[key]).median()
        ax.axvline(median_year, color="#111827", linestyle="--", linewidth=1.2, zorder=4)
        peak_year, peak_n = c.idxmax(), c.max()
        ax.set_title(f"{TITLES[key]}  (n = {c.sum()})", loc="left", fontweight="bold", fontsize=11)
        ax.text(0.02, 0.9, f"busiest year: {peak_year} ({peak_n})\nmedian year: {median_year:g}",
                transform=ax.transAxes, va="top", fontsize=9, color="#374151")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.grid(axis="y", color="#E5E7EB", zorder=0)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    for ax in axes[1]:
        ax.set_xticks(range(int(counts.index.min()), int(counts.index.max()) + 1, 2))
        ax.tick_params(axis="x", labelrotation=45)
    for ax in axes[:, 0]:
        ax.set_ylabel("Companies becoming Unitards")
    fig.suptitle("When Unitards became Unitards, by group", x=0.01, ha="left", fontweight="bold", fontsize=14)
    note = ("Same y-axis in every panel. " if shared_y else "Each panel has its own y-axis. ") + \
           "Dashed line = median year. 2026 is a partial year."
    fig.text(0.01, 0.01, note, fontsize=8.5, color="#6B7280")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(path, dpi=160)
    print(f"Saved chart to {Path(path).resolve()}")
    if show:
        plt.show()
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", help="path to the Unitard Club CSV")
    parser.add_argument("--plot", metavar="PNG", default="unitard_timing.png",
                        help="where to save the chart (default: unitard_timing.png)")
    parser.add_argument("--shared-y", action="store_true", help="use one y-axis for all four panels")
    parser.add_argument("--show", action="store_true", help="also open the chart in a window")
    args = parser.parse_args()

    groups = split_groups(load_unitard(args.csv))
    counts = plot(groups, args.plot, shared_y=args.shared_y, show=args.show)

    print("\nCompanies becoming Unitards per year:")
    print(counts.rename(columns=TITLES).to_string())


if __name__ == "__main__":
    main()
