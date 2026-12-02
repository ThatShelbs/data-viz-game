# data-viz-game: Movie genre investment, 10-round visualization competition

This project answers one business question ten times, each time with a different chart and a different Python library:

> Which movie genres offer the most attractive balance of financial performance, audience reception and investment risk, and how does a gross revenue-to-budget ratio differ from actual profitability?

**Read the results:** [`results/RESULTS.md`](results/RESULTS.md). It contains the business answer, the data preparation, all 10 rounds with images, and the scored final evaluation.

## Quick start

```powershell
uv sync
```

```powershell
uv run python run_all.py
```

`run_all.py` rebuilds everything from the raw JSON, in about 1–2 minutes:
1. the prepared dataset;
2. the sensitivity analysis;
3. all 10 charts;
4. the code metrics and scores.

To run a single round:

```powershell
uv run python rounds/round_04_altair/round_04_altair.py
```

Without uv: `pip install -r requirements.txt` (Python 3.13), then run the same scripts with `python`.

## Layout

```
data/
  raw/movies.json              Vega Datasets source (unmodified)
  processed/movies_clean.csv   analytical population: 1,968 films, one row each
  processed/genre_summary.csv  per-genre metrics
  processed/data_prep_log.md   filtering funnel, fixes, metric definitions
src/
  prepare_data.py              shared data preparation (run once, used by every round)
  viz_common.py                shared genre order, Viridis colours, fonts, loaders
rounds/
  round_01_matplotlib/ ... round_10_matplotlib/
                               one folder per round: script (.py), image (.png), plus
                               interactive .html for the Plotly and Altair rounds
analysis/
  sensitivity_intl_gross.py    robustness check for missing international gross
  code_metrics.py              line and character counts per round script
  score_rounds.py              rubric weighting, ranking, package comparison
results/
  RESULTS.md                   full write-up and final evaluation
  chart_type_log.md            running record of chart types (no repeats)
  scores.csv, package_summary.csv, trend_by_half.csv, code_metrics.csv,
  sensitivity_intl_gross.csv
run_all.py                     end-to-end reproduction
pyproject.toml, uv.lock        uv environment (exact versions)
requirements.txt               pip-compatible export of uv.lock
```

## Rounds

| # | Package | Chart | Score |
|---|---|---|---|
| 1 | Matplotlib | Risk-return bubble map | 7.65 |
| 2 | Plotly Express | Small-multiple log-log scatter ("illusion zone") | 7.95 |
| 3 | Seaborn | Ridgeline density + stat table | 6.90 |
| 4 | Altair | Annotated heatmap (genre × IMDb band) | 8.30 |
| 5 | Plotnine | Highlighted small-multiple logistic curves | 7.45 |
| 6 | Plotnine | Cumulative profit "whale" curves | 7.80 |
| 7 | Altair | Robustness slopegraph | 7.65 |
| 8 | Seaborn | Parallel-coordinates genre profiles | 7.65 |
| 9 | Plotly Express | Capital treemap | 7.80 |
| 10 | Matplotlib | Small-multiple waterfalls (gross → profit) | **8.30 (winner)** |

Static PNGs are rendered at 2× scale. Plotly uses `kaleido`, which needs a local Chrome or Chromium install. Altair uses `vl-convert-python`, which needs no browser. Charts use Segoe UI and fall back to Arial, then DejaVu Sans, so rendered text may differ slightly on other operating systems.
