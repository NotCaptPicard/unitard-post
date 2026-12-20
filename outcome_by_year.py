"""Outcome mix by year, for each of the four groups (2x2 small multiples).

Each bar is one year's Unitards in that group, split into the four outcomes (Category) as
100% stacked shares; the n above the bar is how many companies it rests on. Bars with
fewer than --min-n companies are drawn faded: treat their percentages as anecdotes.

"Year" is the year the company became a Unitard by default (when the outcome happened);
use --by peak to group by peak-valuation year instead. Years up to --pool-before are
pooled into one "<=YYYY" bar because few companies became Unitards early on.

Needs split_groups.py and outcome_likelihood.py (for OUTCOMES / OUTCOME_COLORS) in the same folder.

Usage:
    python outcome_by_year.py "Unitard Club - Sheet1.csv"
    python outcome_by_year.py "Unitard Club - Sheet1.csv" --by peak --pool-before 2019 --show
"""
import argparse

import pandas as pd

from outcome_likelihood import OUTCOMES, OUTCOME_COLORS
from split_groups import load_unitard, split_groups

KEYS = ["us_deep_tech", "us_non_deep_tech", "non_us_deep_tech", "non_us_non_deep_tech"]
TITLES = {"us_deep_tech": "US-affiliated deep tech", "us_non_deep_tech": "US-affiliated non-deep tech",
          "non_us_deep_tech": "Non-US deep tech", "non_us_non_deep_tech": "Non-US non-deep tech"}


def year_series(df, by):
    if by == "peak":
        return df["peak_year"].astype(int)
    return df["unitard_raw"].str.extract(r"(\d{4})")[0].astype(int)


def table(g, by, pool_before):
    y = year_series(g, by).clip(lower=pool_before)  # pooled bucket is labeled pool_before
    ct = pd.crosstab(y, g["category"]).reindex(columns=OUTCOMES, fill_value=0)
    return ct


def plot(groups, by, pool_before, min_n, path, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    tabs = {k: table(groups[k], by, pool_before) for k in KEYS}
    years = sorted(set().union(*[t.index for t in tabs.values()]))
    pos = {yr: i for i, yr in enumerate(years)}
    labels = [f"≤{yr}" if yr == pool_before else str(yr) for yr in years]

    fig, axes = plt.subplots(2, 2, figsize=(14, 8.5), sharex=True, sharey=True)
    for ax, k in zip(axes.flat, KEYS):
        ct = tabs[k]
        n = ct.sum(axis=1)
        share = ct.div(n, axis=0) * 100
        bottom = pd.Series(0.0, index=ct.index)
        for o in OUTCOMES:
            for yr in ct.index:
                faded = n[yr] < min_n
                ax.bar(pos[yr], share.loc[yr, o], bottom=bottom[yr], width=0.78,
                       color=OUTCOME_COLORS[o], alpha=0.3 if faded else 1.0,
                       edgecolor="white", linewidth=0.8)
            bottom += share[o]
        for yr in ct.index:
            ax.text(pos[yr], 102, f"n={n[yr]}", ha="center", va="bottom", fontsize=8.5,
                    color="#9CA3AF" if n[yr] < min_n else "#374151")
        ax.set_title(f"{TITLES[k]} (n={int(n.sum())})", loc="left", fontweight="bold", pad=18)
        ax.set_ylim(0, 100)
        ax.set_xticks(range(len(years)))
        ax.set_xticklabels(labels)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#E5E7EB", zorder=0)
        ax.set_axisbelow(True)
    for ax in axes[:, 0]:
        ax.set_ylabel("Share of year's companies (%)")
    for ax in axes[1]:
        ax.set_xlabel("Year became a Unitard" if by == "unitard" else "Year valuation peaked")

    handles = [Patch(color=OUTCOME_COLORS[o], label=o) for o in OUTCOMES]
    handles.append(Patch(facecolor="#9CA3AF", alpha=0.3, label=f"faded: fewer than {min_n} companies"))
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, fontsize=10)
    fig.suptitle("Outcome mix by year, for each group", x=0.01, ha="left", fontsize=15, fontweight="bold")
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    fig.savefig(path, dpi=200)
    if show:
        plt.show()
    plt.close(fig)
    return tabs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--by", choices=["unitard", "peak"], default="unitard",
                    help="year to group by: became a Unitard (default) or peak valuation")
    ap.add_argument("--pool-before", type=int, default=2021,
                    help="pool this year and earlier into one bar (default 2021)")
    ap.add_argument("--min-n", type=int, default=5, help="fade bars with fewer companies (default 5)")
    ap.add_argument("--plot", default="outcome_by_year.png")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()

    groups = split_groups(load_unitard(a.csv))
    tabs = plot(groups, a.by, a.pool_before, a.min_n, a.plot, a.show)
    for k, t in tabs.items():
        t = t.assign(n=t.sum(axis=1))
        print(f"\n{TITLES[k]} (counts)\n{t.to_string()}")


if __name__ == "__main__":
    main()
