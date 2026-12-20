"""Which sectors' Unitards were most likely to be deep tech?

For each sector: how many Unitards, how many are labeled deep tech, and the share.
Small sectors are noisy (2 of 2 is not the same evidence as 9 of 9), so the table
also shows a Wilson 95% interval and ranks by its lower bound as well as by raw share.

Usage:
    python deep_tech_by_sector.py "Unitard Club - Sheet1.csv"
    python deep_tech_by_sector.py "Unitard Club - Sheet1.csv" --plot deep_tech_by_sector.png
"""
import argparse
import math

import pandas as pd


def load_unitard(path):
    # Columns A-J are the dataset; columns L-O hold helper tables, so read only the first 10.
    df = pd.read_csv(path, usecols=range(10), encoding="utf-8")
    df.columns = ["name", "url", "country", "peak_b", "peak_year",
                  "unitard_raw", "category", "sector_verbose", "sector", "deep_tech"]
    df = df.dropna(subset=["name"]).copy()
    df["peak_b"] = df["peak_b"].str.replace(r"[$B]", "", regex=True).astype(float)
    df["deep_tech"] = df["deep_tech"].map({"Yes": True, "No": False})
    return df


def wilson(k, n, z=1.96):
    """Wilson score interval for a proportion k/n."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (centre - half, centre + half)


def deep_tech_by_sector(df):
    g = df.groupby("sector")["deep_tech"].agg(unitards="count", deep_tech="sum").reset_index()
    g["share"] = g["deep_tech"] / g["unitards"]
    bounds = [wilson(k, n) for k, n in zip(g["deep_tech"], g["unitards"])]
    g["ci_low"] = [b[0] for b in bounds]
    g["ci_high"] = [b[1] for b in bounds]
    g["share_of_all_deep_tech"] = g["deep_tech"] / g["deep_tech"].sum()
    return g.sort_values(["share", "unitards"], ascending=False).reset_index(drop=True)


def plot(table, path, base_rate):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = table[table["deep_tech"] > 0].sort_values("share")
    fig, ax = plt.subplots(figsize=(9, 0.38 * len(t) + 1.5))
    ax.barh(t["sector"], t["share"] * 100, color="#2563EB")
    for y, (s, k, n) in enumerate(zip(t["share"], t["deep_tech"], t["unitards"])):
        ax.text(s * 100 + 1, y, f"{k}/{n}", va="center", fontsize=9)
    ax.axvline(base_rate * 100, color="#9CA3AF", linestyle="--")
    ax.text(base_rate * 100 + 0.5, -0.9, f"all Unitards: {base_rate:.0%}", color="#6B7280", fontsize=9)
    ax.set_xlim(0, 115)
    ax.set_xlabel("% of the sector's Unitards labeled deep tech")
    ax.set_title("Share of each sector's Unitards that are deep tech")
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    print(f"Saved chart to {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", help="path to the Unitard Club CSV")
    parser.add_argument("--plot", metavar="PNG", help="also save a bar chart to this path")
    args = parser.parse_args()

    df = load_unitard(args.csv)
    table = deep_tech_by_sector(df)
    base_rate = df["deep_tech"].mean()

    pd.set_option("display.width", 140)
    show = table.copy()
    for c in ["share", "ci_low", "ci_high", "share_of_all_deep_tech"]:
        show[c] = (show[c] * 100).round(0).astype(int).astype(str) + "%"
    print(f"Base rate across all Unitards: {base_rate:.1%} ({int(df['deep_tech'].sum())} of {len(df)})\n")
    print(show.to_string(index=False))

    print("\nRanked by Wilson lower bound (penalizes small sectors):")
    for _, r in table.sort_values("ci_low", ascending=False).head(8).iterrows():
        print(f"  {r['sector']:<22} {int(r['deep_tech'])}/{int(r['unitards'])}  lower bound {r['ci_low']:.0%}")

    if args.plot:
        plot(table, args.plot, base_rate)


if __name__ == "__main__":
    main()
