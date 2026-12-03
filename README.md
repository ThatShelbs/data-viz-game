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
  score_rounds_v2.py           official scoring: 17-item checklist, objective code score,
                               robustness simulation, sensitivity and bias audit
  score_rounds_v1.py           superseded holistic scoring (kept for comparison)
results/
  RESULTS.md                   full write-up and final evaluation
  chart_type_log.md            running record of chart types (no repeats)
  scoring_v2_checklist/        scores, item scores, rubric, sensitivity, bias audit, packages
  scoring_v1_holistic/         superseded v1 scores (ended in a tie)
  code_metrics.csv, sensitivity_intl_gross.csv
run_all.py                     end-to-end reproduction
pyproject.toml, uv.lock        uv environment (exact versions)
requirements.txt               pip-compatible export of uv.lock
```

## Rounds

| # | Package | Chart | Score (v2) | Rank | Win probability |
|---|---|---|---|---|---|
| 1 | Matplotlib | Risk-return bubble map | 7.50 | 3 | 20% |
| 2 | Plotly Express | Small-multiple log-log scatter ("illusion zone") | 7.48 | 4 | 15% |
| 3 | Seaborn | Ridgeline density + stat table | 6.09 | 9 | 0% |
| 4 | Altair | Annotated heatmap (genre × IMDb band) | **7.56** | **1 (winner)** | **23%** |
| 5 | Plotnine | Highlighted small-multiple logistic curves | 7.53 | 2 | 19% |
| 6 | Plotnine | Cumulative profit "whale" curves | 7.32 | 5 | 8% |
| 7 | Altair | Robustness slopegraph | 7.30 | 6 | 7% |
| 8 | Seaborn | Parallel-coordinates genre profiles | 5.85 | 10 | 0% |
| 9 | Plotly Express | Capital treemap | 6.89 | 8 | 1% |
| 10 | Matplotlib | Small-multiple waterfalls (gross → profit) | 7.29 | 7 | 7% |

Round 11 is not a competing round: it summarises the result in two charts, with the winner highlighted in each. [`summary.png`](rounds/round_11_summary/summary.png) is a line chart of the overall score and one per criterion; [`package_scores.png`](rounds/round_11_summary/package_scores.png) is a bar chart of each package's overall score.

Scores come from a 17-item checklist with written anchors and an objective code-length score. Win probability is the share of 20,000 simulated scorings, with weights and item scores perturbed, in which the round finishes first. The first, holistic scoring ended in an R4/R10 tie and showed a mild recency bias. Section 4 of [`results/RESULTS.md`](results/RESULTS.md) explains the revision and its limits.

Static PNGs are rendered at 2× scale. Plotly uses `kaleido`, which needs a local Chrome or Chromium install. Altair uses `vl-convert-python`, which needs no browser. Charts use Segoe UI and fall back to Arial, then DejaVu Sans, so rendered text may differ slightly on other operating systems.
