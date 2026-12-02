"""
Sensitivity check discovered mid-competition (during Round 7 exploration).

26% of films in the analytical population report worldwide gross == US gross, i.e.
no international box office. The share is ~45-55% for 1995-1999 releases and <10%
after 2004, so it is mostly a recording gap in the source data rather than genuinely
domestic-only releases (e.g. Scream 2, 1997, shows $0 international).

Because competition rules fix the prepared dataset and forbid editing completed rounds,
the shared dataset is NOT changed. Instead this script quantifies how much the gap
moves the genre conclusions under three scenarios:
  A. All films (the competition population)
  B. Only films with international gross reported (> 0)
  C. Only 2004-2009 releases (period with near-complete international data)

Output: results/sensitivity_intl_gross.csv
Run:    uv run python analysis/sensitivity_intl_gross.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "movies_clean.csv")
scenarios = {
    "A_all_films": df,
    "B_intl_reported": df[df["intl_gross"] > 0],
    "C_2004_2009": df[df["year"] >= 2004],
}
rows = []
for name, d in scenarios.items():
    g = d.groupby("genre")
    s = pd.DataFrame({
        "n_films": g.size(),
        "median_roi": g["roi"].median(),
        "portfolio_roi": g["profit_adj"].sum() / g["total_cost_adj"].sum(),
        "hit_rate": g["profitable"].mean(),
    })
    s["rank_median_roi"] = s["median_roi"].rank(ascending=False).astype(int)
    rows.append(s.assign(scenario=name).reset_index())
out = pd.concat(rows)[["scenario", "genre", "n_films", "median_roi", "portfolio_roi",
                       "hit_rate", "rank_median_roi"]]
missing = df.assign(m=df["intl_gross"] <= 0).groupby("genre")["m"].mean().rename("share_intl_missing")
out = out.merge(missing, on="genre")
out.round(4).to_csv(ROOT / "results" / "sensitivity_intl_gross.csv", index=False)
print(out.round(3).to_string(index=False))
