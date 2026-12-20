"""Split the Unitard Club data into five groups.

Usage:
    python split_groups.py "Unitard Club - Sheet1.csv"            # prints a summary
    python split_groups.py "Unitard Club - Sheet1.csv" --save out # also writes one CSV per group into ./out

In another script:
    from split_groups import load_unitard, split_groups
    groups = split_groups(load_unitard("Unitard Club - Sheet1.csv"))
    groups["us_deep_tech"]
"""
import argparse
from pathlib import Path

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


def split_groups(df):
    """Return the five groups as a dict of DataFrames.

    US-affiliated = the country field includes USA, so joint entries such as
    "USA/Israel" or "Bahamas/USA" count as US-affiliated.
    """
    us = df["country"].str.contains("USA", regex=False)
    deep = df["deep_tech"]
    return {
        "us_deep_tech":         df[us & deep],       # 1
        "us_non_deep_tech":     df[us & ~deep],      # 2
        "non_us_deep_tech":     df[~us & deep],      # 3
        "non_us_non_deep_tech": df[~us & ~deep],     # 4
        "all":                  df,                  # 5
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", help="path to the Unitard Club CSV")
    parser.add_argument("--save", metavar="DIR", help="write each group to DIR as a CSV")
    args = parser.parse_args()

    df = load_unitard(args.csv)
    groups = split_groups(df)

    # Sanity checks: the four specific groups partition the full set.
    four = [g for k, g in groups.items() if k != "all"]
    assert sum(len(g) for g in four) == len(df), "groups 1-4 should add up to the full set"
    assert pd.concat(four).index.is_unique, "a company landed in more than one group"

    print(f"{'group':<22}{'companies':>10}{'peak $B total':>15}")
    for key, g in groups.items():
        print(f"{key:<22}{len(g):>10}{g['peak_b'].sum():>15.1f}")

    if args.save:
        out = Path(args.save)
        out.mkdir(parents=True, exist_ok=True)
        for key, g in groups.items():
            g.to_csv(out / f"{key}.csv", index=False)
        print(f"\nWrote {len(groups)} CSVs to {out.resolve()}")


if __name__ == "__main__":
    main()
