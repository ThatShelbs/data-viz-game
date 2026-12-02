# Which movie genres should a studio invest in? A 10-round data visualization competition

**Data:** Vega Datasets `movies.json` · **Population:** 1,968 films, 7 genres, released 1995–2009, budget ≥ $1M
**Rounds:** Matplotlib → Plotly Express → Seaborn → Altair → Plotnine → Plotnine → Altair → Seaborn → Plotly Express → Matplotlib

---

## 1. The business answer

| Role in the slate | Genre | Why (round that shows it) |
|---|---|---|
| **Core investment** | **Adventure** | Best pooled return (−5% theatrical ROI) on the most capital. #1 or #2 on all seven return, risk and reception measures (R8). The only genre where bigger budgets raise the odds of profit (R5), and the one closest to break-even per budget dollar (R10). |
| **High-yield satellites, kept cheap** | **Horror, Romantic Comedy** | Best odds of profit (38% and 29%, R1) and the fattest right tails (R3). Sub-$15M Horror returned +77% and sub-$15M Romantic Comedy +31% (R9), but Horror's odds halve from $10M to $100M budgets (R5). Fund them, but keep them small. |
| **Selective only** | **Action** | 23% of all capital, −27% pooled ROI. Upside is capped: even its top-decile film returns only +32% (R3). It works only with strong reception (41% hit rate at IMDb 7+, R4). |
| **Reduce** | **Comedy, Thriller/Suspense, Drama** | Drama has the best reviews but the worst economics (−40% pooled, R8). Together with Action and Comedy, these genres absorbed 63% of capital and produced 81% of the $33B theatrical loss (R9). |

**Gross ratio vs. real profit.** Studios keep roughly 50% of the US box office and 40% of international box office, and they pay for marketing on top of the production budget. That means a film needs about **3.0–3.75× its budget in worldwide gross** just to break even on theatrical release. **40% of films out-grossed their budget and still lost money** (R2). Every genre grossed 2.0–3.2× its budget, and every genre lost money theatrically (R10). A high gross multiple is not evidence of profit.

**Two operating rules followed from the analysis:**
1. **Controlling flops matters more than chasing hits.** In every genre the winners earned back 11–26% of the capital, and then the losers wiped that out (R6). Drama's misses cost 53 points of return after its hits earned only 13.
2. **Audience approval was the strongest correlate of profit.** Films rated 7+ on IMDb were 3× as likely to be profitable as sub-5 films (39% vs 13%, R4). Ratings are measured after release, so this is association, not a lever that can be pulled directly. Still, it argues for investing in development quality over spectacle outside Adventure.

**Robustness.** Mid-competition I found that 26% of films (about half of the 1995–99 releases) record no international gross. That gap understates their profit. Re-running the genre ranking without those films, and separately on 2004–09 releases only, leaves Horror at #1 every time and keeps the same top three (R7, `analysis/sensitivity_intl_gross.py`). **The ranking can be trusted; the absolute loss levels are conservative.**

---

## 2. Data preparation (shared by all rounds)

Full audit trail: [`data/processed/data_prep_log.md`](../data/processed/data_prep_log.md). Code: [`src/prepare_data.py`](../src/prepare_data.py).

| Step | Rows |
|---|---|
| Raw records | 3,201 |
| Non-missing budget & gross, gross > 0 | 3,146 |
| Worldwide ≥ US gross (consistency check) | 3,146 |
| Released 1995–2009 (dense coverage; 2010 grosses were still accruing) | 2,388 |
| Production budget ≥ $1M (studio-scale films) | 2,254 |
| Has Major Genre and IMDb rating | 2,056 |
| Genres with ≥ 30 films (drops Black Comedy, Musical, Documentary, Western, Concert) | **1,968** |

**Fixes:** 24 release dates had two-digit years parsed into the future (e.g. 2046), so they were shifted back 100 years. Same-title films from different years are remakes and are kept as separate films.

**Derived metrics**
- `gross_multiple` = worldwide gross ÷ budget (the headline "ratio")
- `rentals` = 50% × US gross + 40% × international gross (the studio's share)
- `total_cost` = 1.5 × budget (P&A marketing ≈ 50% of budget)
- `profit` = rentals − total_cost; `roi` = profit ÷ total_cost; `profitable` = profit > 0
- `*_adj` = constant 2009 dollars (BLS CPI-U)
- `portfolio_roi` = Σprofit ÷ Σcost per genre

**Known limitations**
- Theatrical only: home video and TV revenue are excluded because `US DVD Sales` is 82% missing. Absolute losses are therefore overstated, but genres are compared on equal terms.
- The 50% P&A share and the exhibitor splits are industry rules of thumb, not film-level data.
- The Vega sample is not a census of releases.
- The international-gross gap described in §1.
- All findings are correlational.

---

## 3. Round-by-round deliverables

Code counts cover only the round script. Shared preparation (`src/`) is excluded. *Code lines* exclude blank lines, comments and the docstring; *characters* counts the whole file.

### Round 1 · Matplotlib · Risk-return bubble map
**"Adventure, Romantic Comedy and Horror are the only genres within striking distance of break-even"**
![R1](../rounds/round_01_matplotlib/round_01_matplotlib.png)
**Insight:** Probability of a loss (x) against pooled ROI (y), with bubble area showing capital deployed. Every genre loses money theatrically. Adventure, Romantic Comedy and Horror lose the least and least often. Action and Drama tie up the most capital at the worst returns.
**Code:** 48 code lines (60 total) · 3,221 characters · [`round_01_matplotlib.py`](../rounds/round_01_matplotlib/round_01_matplotlib.py)

### Round 2 · Plotly Express · Small-multiple log-log scatter
**"40% of films out-grossed their budget and still lost money"**
![R2](../rounds/round_02_plotly_express/round_02_plotly_express.png)
**Insight:** Each film is plotted as budget vs. worldwide gross, with 1× and ~3.2× break-even lines in every panel. The band between the lines is the "illusion zone": films that look like hits by gross/budget but lose money. It holds 34–49% of each genre's films, with Thriller and Action most exposed. Interactive HTML is saved alongside the PNG.
**Code:** 60 code lines (72 total) · 4,556 characters · [`round_02_plotly_express.py`](../rounds/round_02_plotly_express/round_02_plotly_express.py)

### Round 3 · Seaborn · Ridgeline density + margin stat table
**"Most films lose money; genre decides how fat the winning tail is"**
![R3](../rounds/round_03_seaborn/round_03_seaborn.png)
**Insight:** Film-level ROI distributions on a log cost-recovery scale. Horror (top decile +113%) and Romantic Comedy have long right tails driven by cheap breakouts. Action's upside is capped: its top decile reaches only +32%.
**Code:** 57 code lines (69 total) · 3,488 characters · [`round_03_seaborn.py`](../rounds/round_03_seaborn/round_03_seaborn.py)

### Round 4 · Altair · Annotated heatmap
**"Audience approval is the strongest profit lever – in every genre"**
![R4](../rounds/round_04_altair/round_04_altair.png)
**Insight:** Hit rate by genre × IMDb band, with n shown and thin cells flagged. Films rated 7+ profit 39% of the time vs 13% below 5. Horror keeps a 22% floor even when panned. Action and Thriller never reach coin-flip odds.
**Code:** 49 code lines (55 total) · 3,365 characters · [`round_04_altair.py`](../rounds/round_04_altair/round_04_altair.py)

### Round 5 · Plotnine · Highlighted small multiples of logistic curves
**"Scale pays only for spectacle: bigger budgets lift the odds in Adventure and Action, and erode them everywhere else"**
![R5](../rounds/round_05_plotnine/round_05_plotnine.png)
**Insight:** Logistic fits of P(profit) vs. log budget with 95% bands; the other genres appear as grey ghosts and rugs show individual outcomes. Adventure's odds rise from 25% to 37% between $10M and $100M budgets. Horror's fall from 46% to 21%, and Drama and Thriller also decline (all three declines are statistically significant).
**Code:** 62 code lines (69 total) · 4,086 characters · [`round_05_plotnine.py`](../rounds/round_05_plotnine/round_05_plotnine.py)

### Round 6 · Plotnine · Cumulative profit "whale" curves
**"Hits cannot outrun flops: every genre's winners are wiped out by its losers"**
![R6](../rounds/round_06_plotnine/round_06_plotnine.png)
**Insight:** Cumulative profit as a share of genre capital, adding films from best to worst. The peak is what the hits earn (11–26% of capital) and the endpoint is the R1 portfolio ROI. The size of the decline from peak to endpoint, not the height of the peak, separates the leaders from the laggards.
**Code:** 65 code lines (69 total) · 4,282 characters · [`round_06_plotnine.py`](../rounds/round_06_plotnine/round_06_plotnine.py)

### Round 7 · Altair · Robustness slopegraph
**"The genre ranking survives a stress test of the data"**
![R7](../rounds/round_07_altair/round_07_altair.png)
**Insight:** I set out to look at time trends and instead found the international-gross recording gap. Under three data scenarios, median ROI levels shift by as much as ~20 points, but Horror stays #1 and the top-3 set never changes. This round turns a data-quality problem into evidence that the recommendation is sound.
**Code:** 68 code lines (78 total) · 4,756 characters · [`round_07_altair.py`](../rounds/round_07_altair/round_07_altair.py)

### Round 8 · Seaborn · Parallel-coordinates profiles
**"Adventure is the only genre that balances return, risk and reception"**
![R8](../rounds/round_08_seaborn/round_08_seaborn.png)
**Insight:** Seven min-max scaled axes, grouped into return, risk and reception. Adventure is #1 or #2 on every axis. Horror (best money, worst reviews) and Drama (the reverse) mirror each other, and every other genre is a compromise.
**Code:** 65 code lines (75 total) · 4,372 characters · [`round_08_seaborn.py`](../rounds/round_08_seaborn/round_08_seaborn.py)

### Round 9 · Plotly Express · Capital treemap
**"63% of the money went to the three worst-returning genres"**
![R9](../rounds/round_09_plotly_express/round_09_plotly_express.png)
**Insight:** Area shows capital and colour shows pooled ROI, split by genre and budget tier. Action, Comedy and Drama absorbed 63% of the $135B and produced 81% of the $33B loss. The highest-yielding boxes (sub-$15M Horror +77%, Romantic Comedy +31%) are the smallest.
**Code:** 52 code lines (56 total) · 3,605 characters · [`round_09_plotly_express.py`](../rounds/round_09_plotly_express/round_09_plotly_express.py)

### Round 10 · Matplotlib · Small-multiple horizontal waterfalls
**"Even a 3x box-office multiple loses money: cinemas and marketing consume the rest"**
![R10](../rounds/round_10_matplotlib/round_10_matplotlib.png)
**Insight:** Follows each $1 of budget from worldwide box office through the exhibitor cuts, the budget itself and marketing, down to studio profit. Adventure grosses 3.2× its budget yet nets −0.07×, and Drama grosses 2.0× and nets −0.60×. This is the brief's distinction between gross ratio and profitability, made explicit for every genre.
**Code:** 61 code lines (66 total) · 3,800 characters · [`round_10_matplotlib.py`](../rounds/round_10_matplotlib/round_10_matplotlib.py)

Chart-type record (no repeats): [`chart_type_log.md`](chart_type_log.md)

---

## 4. Final evaluation

Each criterion is scored 1–10 and weighted: business relevance and insight 30%, clarity 25%, craft 20%, creativity 15%, code simplicity and reproducibility 10%. Computation: [`analysis/score_rounds.py`](../analysis/score_rounds.py) → [`scores.csv`](scores.csv).

| Rank | Round | Package | Chart type | Biz | Clar | Craft | Creat | Code | **Weighted** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 10 | Matplotlib | Small-multiple waterfalls | 9 | 9 | 8 | 7 | 7 | **8.30** |
| 2 | 4 | Altair | Annotated heatmap | 9 | 9 | 9 | 5 | 8 | **8.30** |
| 3 | 2 | Plotly Express | Log-log scatter, illusion zone | 9 | 8 | 8 | 7 | 6 | **7.95** |
| 4 | 9 | Plotly Express | Capital treemap | 9 | 8 | 7 | 6 | 8 | **7.80** |
| 5 | 6 | Plotnine | Cumulative "whale" curves | 8 | 7 | 8 | 9 | 7 | **7.80** |
| 6 | 8 | Seaborn | Parallel coordinates | 9 | 7 | 7 | 8 | 6 | **7.65** |
| 7 | 7 | Altair | Robustness slopegraph | 8 | 8 | 8 | 7 | 6 | **7.65** |
| 8 | 1 | Matplotlib | Risk-return bubble map | 8 | 8 | 8 | 5 | 9 | **7.65** |
| 9 | 5 | Plotnine | Logistic small multiples | 8 | 7 | 7 | 8 | 7 | **7.45** |
| 10 | 3 | Seaborn | Ridgeline + stat table | 7 | 7 | 7 | 7 | 6 | **6.90** |

Ties are broken by business relevance, then clarity, then creativity.

### Critique of each round
- **R10 (1st):** The most direct answer to the brief's hardest requirement. Every step is labelled and readers need no statistical training. The weaknesses are repetition: seven panels carry about 40 small numbers, and the deduction bars all share one grey, so US and international cuts are told apart by position alone.
- **R4 (2nd, tied on score):** The cleanest and most actionable chart. Sample sizes are shown and thin cells flagged. It loses on creativity because it is a textbook heatmap. It also invites a causal reading ("make better films") that the data cannot support, since ratings are an outcome.
- **R2:** A strong single number (40%) and a memorable "illusion zone". But 1,968 dots across seven panels is dense, and the code needed workarounds to empty the eighth panel.
- **R9:** The right question for a capital allocator, with dollar-denominated framing. Treemap areas are hard to compare precisely, and the two most important boxes are so small they needed external callouts. Small-cell text is unreadable.
- **R6:** The most original idea in the competition, and it reconciles R1's endpoints with R3's tails. It requires careful reading, and the labels for Action, Comedy and Thriller crowd together.
- **R8:** The best synthesis of all three dimensions of the brief. However, min-max scaling exaggerates small gaps (Romantic Comedy's and Adventure's 90th-percentile ROI differ by 0.1 points), the faded lines are hard to trace, and the right-edge labels drift from their points. Seaborn adds little over raw Matplotlib here.
- **R7:** Valuable analytical rigor that few studios would ask for but should. As a visual it is a standard slopegraph, and it depends on an extra analysis file.
- **R1:** A clear, efficient opening chart with the leanest code (48 lines). Its form is a conventional bubble chart, and bubble-area comparisons are imprecise.
- **R5:** Statistically the most rigorous chart (CIs, significance), but the seven narrow panels and grey ghost lines demand statistical literacy, and the wide confidence bands for small genres dilute the message.
- **R3 (last):** Ridgelines look attractive but answer the question less directly. The log cost-recovery scale is unintuitive for executives, values clipped at −97% create an artificial bump at the left edge, and the median markers sit at the baseline instead of on the curve.

### Package comparison
| Package | Rounds | Avg weighted | Avg code lines | Strength | Weakness |
|---|---|---|---|---|---|
| **Altair** | 4, 7 | **7.98** | 58.5 | Declarative layering; cleanest typography | Labels need manual spreading; titles and footers are awkward |
| **Matplotlib** | 1, 10 | **7.98** | 54.5 | Total control at the lowest line count | Every label placement is manual |
| Plotly Express | 2, 9 | 7.88 | 56.0 | Interactive HTML for free; fast facets and treemaps | `$` triggers LaTeX; empty facets and title layout needed workarounds |
| Plotnine | 5, 6 | 7.62 | 63.5 | Grammar of graphics makes the creative forms easy | Lower clarity scores; mathtext `$` issue; verbose themes |
| Seaborn | 3, 8 | 7.28 | 61.0 | Fast statistical layers (KDE) | Both rounds fell back on Matplotlib internals; lowest code score |

Altair and Matplotlib tie (7.975 each before rounding). The spread between packages (0.7 points) is smaller than the spread within packages (Seaborn alone ranges 6.90–7.65). **The chart chosen mattered more than the library.**

### Awards
- **Overall winner:** Round 10, Matplotlib small-multiple waterfalls (8.30). It wins the tie with R4 on creativity.
- **Most creative:** Round 6, Plotnine cumulative-profit "whale" curves (creativity 9).
- **Most efficient implementation:** Round 4, Altair heatmap: 1.69 weighted points per 10 code lines (49 lines, 3,365 characters). Round 1 has the fewest lines (48) but scores lower.

### Did successive rounds improve?
| | Biz | Clarity | Craft | Creativity | Code | **Weighted** | Code lines |
|---|---|---|---|---|---|---|---|
| Rounds 1–5 | 8.2 | 7.8 | 7.8 | 6.4 | 7.2 | **7.65** | 55.2 |
| Rounds 6–10 | 8.6 | 7.8 | 7.6 | 7.4 | 6.8 | **7.84** | 62.2 |

**Modest improvement, with diminishing returns.** The later half gained on business relevance (+0.4) and creativity (+1.0), because each round built on what the earlier ones had established and moved toward synthesis (R8) and decisions (R9, R10). Clarity was flat, and craft and code simplicity slipped: later scripts are 13% longer, and the more ambitious forms (parallel coordinates, treemap) carried more readability problems. The progression was not monotonic. The second-best chart came in Round 4, and Rounds 7–8 scored below Round 2.

The biggest late gains came from **analytical decisions rather than visual polish**:
- catching the data gap in R7;
- rejecting an unrealistic reallocation scenario before R10.
