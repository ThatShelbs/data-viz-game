"""
Shared data preparation for all 10 competition rounds.

Input : data/raw/movies.json  (Vega Datasets "movies", public domain-style sample data)
Output: data/processed/movies_clean.csv      one row per film in the analytical population
        data/processed/genre_summary.csv     one row per genre, all headline metrics
        data/processed/data_prep_log.md      validation + filtering audit trail

Run:  uv run python src/prepare_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "movies.json"
OUT = ROOT / "data" / "processed"

# ---------------------------------------------------------------------------
# Analytical-population rules (documented in data_prep_log.md)
# ---------------------------------------------------------------------------
YEAR_MIN, YEAR_MAX = 1995, 2009   # dense-coverage modern era; 2010 grosses still accruing
MIN_BUDGET = 1_000_000            # studio-scale productions only (excludes micro-budget outliers)
MIN_GENRE_N = 30                  # genres need >= 30 films for stable medians / risk estimates

# ---------------------------------------------------------------------------
# Profitability model (simple, transparent studio economics)
#   Gross / Budget ("gross multiple") ignores that theatres keep roughly half of
#   the box office and that marketing (P&A) costs are not in the production budget.
#   Estimated studio profit therefore uses:
#     studio rentals  = 50% of US gross + 40% of international gross
#     total cost      = production budget x 1.5   (P&A ~= 50% of budget)
#     profit          = rentals - total cost
#     ROI             = profit / total cost
#   Break-even therefore needs roughly 2.5x-3.3x gross/budget depending on the
#   domestic share. Home-video and TV revenue are excluded (US DVD Sales is 82% null).
# ---------------------------------------------------------------------------
US_RENTAL_SHARE = 0.50
INTL_RENTAL_SHARE = 0.40
PA_MULTIPLIER = 0.50

# BLS CPI-U, US city average, annual averages (1982-84 = 100). Used to express
# dollar amounts in constant 2009 dollars; ratios are unaffected.
CPI = {1995: 152.4, 1996: 156.9, 1997: 160.5, 1998: 163.0, 1999: 166.6,
       2000: 172.2, 2001: 177.1, 2002: 179.9, 2003: 184.0, 2004: 188.9,
       2005: 195.3, 2006: 201.6, 2007: 207.342, 2008: 215.303, 2009: 214.537}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    log = ["# Data preparation log", "", f"Source: `{RAW.relative_to(ROOT)}` "
           "(https://raw.githubusercontent.com/vega/vega-datasets/main/data/movies.json)", ""]
    step = lambda msg, d: log.append(f"| {msg} | {len(d):,} |")  # noqa: E731

    raw = pd.read_json(RAW)
    df = raw.rename(columns={
        "Title": "title", "US Gross": "us_gross", "Worldwide Gross": "ww_gross",
        "Production Budget": "budget", "Release Date": "release_date",
        "MPAA Rating": "mpaa", "Major Genre": "genre", "Creative Type": "creative_type",
        "Source": "source", "Distributor": "distributor", "Director": "director",
        "Rotten Tomatoes Rating": "rt_rating", "IMDB Rating": "imdb_rating",
        "IMDB Votes": "imdb_votes", "Running Time min": "runtime", "US DVD Sales": "dvd",
    })
    log += ["## Filtering funnel", "", "| Step | Rows remaining |", "|---|---|"]
    step("Raw records", df)

    # 1. Dates: two-digit years were parsed into the future (e.g. 'Dec 31 2046' = 1946).
    date = pd.to_datetime(df["release_date"], format="mixed", errors="coerce")
    n_future = int((date.dt.year > 2010).sum())
    date = date.where(date.dt.year <= 2010, date - pd.DateOffset(years=100))
    df["release_date"], df["year"] = date, date.dt.year

    # 2. Duplicates: same title + same year is a true duplicate; same title in
    #    different years is a remake and is kept.
    df = df.drop_duplicates(subset=["title", "year"])
    step("Drop exact title+year duplicates", df)

    # 3. Financial validity
    df = df.dropna(subset=["budget", "ww_gross", "us_gross"])
    df = df[(df["ww_gross"] > 0) & (df["budget"] > 0)]
    step("Non-missing budget & gross, gross > 0 (zero = unreleased / not tracked)", df)
    df = df[df["ww_gross"] >= df["us_gross"]]
    step("Worldwide gross >= US gross (internal consistency)", df)

    # 4. Analytical population
    df = df[df["year"].between(YEAR_MIN, YEAR_MAX)]
    step(f"Release year {YEAR_MIN}-{YEAR_MAX}", df)
    df = df[df["budget"] >= MIN_BUDGET]
    step(f"Production budget >= ${MIN_BUDGET:,}", df)
    df = df.dropna(subset=["genre", "imdb_rating"])
    step("Has Major Genre and IMDB rating", df)
    counts = df["genre"].value_counts()
    dropped_genres = counts[counts < MIN_GENRE_N]
    df = df[df["genre"].isin(counts[counts >= MIN_GENRE_N].index)].copy()
    step(f"Genres with >= {MIN_GENRE_N} films", df)

    # 5. Derived metrics
    df["intl_gross"] = df["ww_gross"] - df["us_gross"]
    df["gross_multiple"] = df["ww_gross"] / df["budget"]
    df["rentals"] = US_RENTAL_SHARE * df["us_gross"] + INTL_RENTAL_SHARE * df["intl_gross"]
    df["total_cost"] = df["budget"] * (1 + PA_MULTIPLIER)
    df["profit"] = df["rentals"] - df["total_cost"]
    df["roi"] = df["profit"] / df["total_cost"]
    df["profitable"] = df["profit"] > 0
    df["breakeven_multiple"] = df["total_cost"] * df["ww_gross"] / df["rentals"] / df["budget"]
    df["intl_share"] = df["intl_gross"] / df["ww_gross"]
    infl = df["year"].map(lambda y: CPI[YEAR_MAX] / CPI[y])
    for col in ["budget", "ww_gross", "us_gross", "profit", "total_cost", "rentals"]:
        df[f"{col}_adj"] = df[col] * infl
    df["budget_tier"] = pd.cut(df["budget_adj"], [0, 15e6, 40e6, 90e6, np.inf],
                               labels=["<$15M", "$15-40M", "$40-90M", "$90M+"])

    keep = ["title", "year", "release_date", "genre", "mpaa", "creative_type", "source",
            "distributor", "budget", "us_gross", "intl_gross", "ww_gross", "gross_multiple",
            "rentals", "total_cost", "profit", "roi", "profitable", "breakeven_multiple",
            "intl_share", "budget_adj", "ww_gross_adj", "us_gross_adj", "profit_adj",
            "total_cost_adj", "rentals_adj", "budget_tier", "imdb_rating", "imdb_votes",
            "rt_rating"]
    df = df[keep].sort_values(["genre", "year", "title"]).reset_index(drop=True)
    df.to_csv(OUT / "movies_clean.csv", index=False)

    # 6. Genre summary
    g = df.groupby("genre")
    summary = pd.DataFrame({
        "n_films": g.size(),
        "median_budget_adj": g["budget_adj"].median(),
        "median_gross_multiple": g["gross_multiple"].median(),
        "median_roi": g["roi"].median(),
        "portfolio_roi": g["profit_adj"].sum() / g["total_cost_adj"].sum(),
        "hit_rate": g["profitable"].mean(),
        "roi_p10": g["roi"].quantile(0.10),
        "roi_p90": g["roi"].quantile(0.90),
        "roi_iqr": g["roi"].quantile(0.75) - g["roi"].quantile(0.25),
        "total_profit_adj": g["profit_adj"].sum(),
        "total_cost_adj": g["total_cost_adj"].sum(),
        "median_imdb": g["imdb_rating"].median(),
        "median_rt": g["rt_rating"].median(),
        "rt_coverage": g["rt_rating"].apply(lambda s: s.notna().mean()),
        "median_intl_share": g["intl_share"].median(),
    }).sort_values("median_roi", ascending=False)
    summary.round(4).to_csv(OUT / "genre_summary.csv")

    # 7. Log
    log += ["", "## Validation notes", "",
            f"- {n_future} release dates had two-digit years parsed into the future "
            "(e.g. 2046); shifted back 100 years.",
            "- Same-title records in different years are remakes (e.g. *Casino Royale* 1967 vs 2006) "
            "and are kept as separate films.",
            "- Worldwide gross of 0 marks films never released / not tracked; dropped.",
            f"- Genres dropped for small sample: {dict(dropped_genres)}.",
            "- `US DVD Sales` (82% missing) and `Running Time` (62% missing) are not used.",
            f"- Rotten Tomatoes is {df['rt_rating'].isna().mean():.0%} missing in the population, "
            "so IMDB rating is the primary reception metric; RT is secondary.", "",
            "## Derived metrics", "",
            "| Metric | Definition |", "|---|---|",
            "| `gross_multiple` | worldwide gross / production budget (the headline 'ratio') |",
            f"| `rentals` | {US_RENTAL_SHARE:.0%} of US gross + {INTL_RENTAL_SHARE:.0%} of international gross |",
            f"| `total_cost` | production budget x {1 + PA_MULTIPLIER} (P&A marketing ~= {PA_MULTIPLIER:.0%} of budget) |",
            "| `profit` | rentals - total_cost (theatrical-only estimated studio profit) |",
            "| `roi` | profit / total_cost |",
            "| `profitable` | profit > 0 |",
            "| `breakeven_multiple` | gross multiple needed for profit = 0 given the film's US/intl mix |",
            "| `*_adj` | constant 2009 US dollars via BLS CPI-U annual averages |",
            "| `portfolio_roi` | sum(profit_adj) / sum(total_cost_adj) per genre: what a studio "
            "funding every film in the genre would have earned |",
            "| `hit_rate` | share of films with profit > 0 |", "",
            f"Final analytical population: **{len(df):,} films, {df['genre'].nunique()} genres, "
            f"{YEAR_MIN}-{YEAR_MAX}**.", ""]
    (OUT / "data_prep_log.md").write_text("\n".join(log), encoding="utf-8")
    print("\n".join(log))
    print(summary.round(3).to_string())


if __name__ == "__main__":
    main()
