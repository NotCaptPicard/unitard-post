# Unitard Scripts

## Data source

The dataset (`Unitard Club - Sheet1.csv`) is pulled from [unitard.io](https://www.unitard.io/), which tracks startups that lost "unicorn" ($1B+) status — a "Unitard."

## Scripts

All scripts read `Unitard Club - Sheet1.csv` (columns A-J) and take the CSV path as their first argument. Most accept `--plot PATH` to choose the output image and `--show` to also open it in a window.

## split_groups.py
Core loader, imported by every other script. `load_unitard()` reads the CSV and cleans it (strips `$`/`B` from valuations, maps deep-tech Yes/No to bool). `split_groups()` splits companies into five groups: `us_deep_tech`, `us_non_deep_tech`, `non_us_deep_tech`, `non_us_non_deep_tech`, and `all`. US-affiliated means the country field contains "USA" (so joint entries like "USA/Israel" count). Run standalone to print group sizes and total peak valuation, or `--save out` to write each group to its own CSV.

## outcome_likelihood.py
How likely was each outcome (Acquired, Public < $1B, Markdown, Dead/Bankrupt) for each group? Left panel: 100% stacked bars per group. Right panel: same shares as dots with 95% Wilson confidence intervals, so you can see which group differences are bigger than noise. Defines `OUTCOMES` and `OUTCOME_COLORS`, reused by other scripts.

## outcome_by_year.py
Outcome mix by year, as a 2x2 grid (one panel per group). Each bar is one year's Unitards split into the four outcomes as 100% stacked shares. Bars with too few companies (`--min-n`, default 5) are faded. `--by peak` groups by peak-valuation year instead of the year the company became a Unitard; `--pool-before YEAR` pools early years into one bucket.

## descent_velocity.py
How fast did companies fall from peak valuation to becoming a Unitard? Left panel: cumulative share of each group that had become a Unitard within N years of peak (steeper = faster fall). Right panel: spread of descent times per group (median, middle 50%, 10th-90th percentile, mean).

## descent_vs_outcome.py
Statistical test of whether descent time (years from peak to Unitard) relates to outcome: Kruskal-Wallis test across the four outcomes, eta-squared effect size, pairwise Mann-Whitney U with Holm correction, and Spearman correlation of each outcome vs. the rest. Plots descent time by outcome (strip+box) and outcome mix by descent-time bucket.

## peak_valuation_candles.py
Candlestick-style chart of peak valuations per group: wick = low-to-high, body = 25th-75th percentile, line = median, diamond = mean. Log y-axis. Defines `COLORS` and `LABELS`, reused by other scripts.

## peak_valuation_boxplots.py
Same data as the candlestick chart but as standard box-and-whisker plots (Tukey whiskers, outliers shown as dots, biggest outliers per group annotated by name).

## peak_year_scatter.py
Scatter plot of every company: year valuation peaked (x) vs. peak valuation (y, log scale), colored by group. Dashed line shows the median peak valuation per year; top peak valuations are labeled by name (`--label-top`).

## unitard_timing.py
When did companies become Unitards? 2x2 grid (one panel per group) of counts per year, with a dashed line at each group's median year. `--shared-y` puts all four panels on the same y-axis scale.

## deep_tech_by_sector.py
For each sector, what share of its Unitards are labeled deep tech? Includes a Wilson 95% interval per sector (since small sectors are noisy) and ranks by both raw share and the interval's lower bound. `--plot` produces a horizontal bar chart with a dashed line for the overall base rate.
