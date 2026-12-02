# Which movie genres should a studio invest in? A 10-round data visualization competition

**Data:** Vega Datasets `movies.json` · **Population:** 1,968 films, 7 genres, released 1995–2009, budget ≥ $1M
**Rounds:** Matplotlib → Plotly Express → Seaborn → Altair → Plotnine → Plotnine → Altair → Seaborn → Plotly Express → Matplotlib

---

## 1. The business answer

| Role in the slate | Genre | Why (round that shows it) |
|---|---|---|
| **Core investment** | **Adventure** | Best pooled return (−5% theatrical ROI) on the most capital. #1 or #2 on all seven return, risk and reception measures (R8). One of only two genres, with Action, where bigger budgets raise the odds of profit (R5), and the one closest to break-even per budget dollar (R10). |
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

### Why the scoring was revised
The first evaluation (v1, kept in [`scoring_v1_holistic/`](scoring_v1_holistic/)) gave each round one holistic 1–10 score per criterion. It ended in a tie, R10 and R4 at 8.30, settled only by a tie-break rule. Holistic scores also had two weaknesses:
- they clustered between 7 and 9, so small judgement calls decided the ranking;
- they were assigned after all ten rounds were finished, so later, more familiar rounds could be favoured.

v2 replaces them with a checklist that can be audited item by item. Computation: [`analysis/score_rounds_v2.py`](../analysis/score_rounds_v2.py) → [`scoring_v2_checklist/`](scoring_v2_checklist/).

### Method
1. **17 checklist items** across business (5), clarity (5), craft (4) and creativity (3). Each is scored 0, 1 or 2 against written anchors, with a one-line evidence note per round ([`rubric.csv`](scoring_v2_checklist/rubric.csv), [`item_scores.csv`](scoring_v2_checklist/item_scores.csv)). Criterion score = share of available points × 10.
2. **Objective code score:** 10 − 5 × the mean of min-max-scaled code lines and characters. No judgement is involved.
3. **Competition weights** (business 30%, clarity 25%, craft 20%, creativity 15%, code 10%) give the weighted score.
4. **Robustness simulation:** 20,000 draws, each perturbing the weights (Dirichlet centred on the competition weights) and nudging every checklist item up or down one point with 10% probability. This gives each round a win probability (p_win) and a 90% rank range. Seed 42, so results reproduce exactly.
5. **Pre-declared winner rule:** highest weighted score wins. Only if the top two are within 0.01 points does the higher win probability decide. The rule was not needed.

### Scores
| Rank | Round | Package | Chart type | Biz | Clar | Craft | Creat | Code | **Weighted** | p_win | 90% rank range |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **1** | **4** | **Altair** | **Annotated heatmap** | 7.0 | 9.0 | 10.0 | 1.7 | 9.6 | **7.56** | **23%** | 1–7 |
| 2 | 5 | Plotnine | Logistic small multiples | 7.0 | 7.0 | 7.5 | 10.0 | 6.8 | **7.53** | 19% | 1–8 |
| 3 | 1 | Matplotlib | Risk-return bubble map | 5.0 | 10.0 | 10.0 | 3.3 | 10.0 | **7.50** | 20% | 1–8 |
| 4 | 2 | Plotly Express | Log-log scatter, illusion zone | 7.0 | 7.0 | 10.0 | 6.7 | 6.3 | **7.48** | 15% | 1–8 |
| 5 | 6 | Plotnine | Cumulative "whale" curves | 4.0 | 8.0 | 10.0 | 10.0 | 6.1 | **7.32** | 8% | 1–8 |
| 6 | 7 | Altair | Robustness slopegraph | 6.0 | 9.0 | 8.8 | 6.7 | 5.0 | **7.30** | 7% | 1–8 |
| 7 | 10 | Matplotlib | Small-multiple waterfalls | 6.0 | 9.0 | 8.8 | 5.0 | 7.4 | **7.29** | 7% | 1–8 |
| 8 | 9 | Plotly Express | Capital treemap | 5.0 | 8.0 | 8.8 | 5.0 | 8.9 | **6.89** | 1% | 3–9 |
| 9 | 3 | Seaborn | Ridgeline + stat table | 5.0 | 6.0 | 7.5 | 5.0 | 8.4 | **6.09** | 0% | 7–10 |
| 10 | 8 | Seaborn | Parallel coordinates | 5.0 | 5.0 | 7.5 | 6.7 | 6.0 | **5.85** | 0% | 8–10 |

### Winner: Round 4, Altair annotated heatmap (7.56)
R4 is first on all three measures: weighted score, win probability and mean simulated rank (3.4). No tie-break was used. It wins on execution rather than ambition:
- a perfect craft score;
- near-perfect clarity, with sample sizes printed in every cell and thin cells flagged;
- the second-leanest code (49 lines);
- a direct, quantified answer: hit rate rises from 13% to 39% across IMDb bands.

Its weakness is creativity (1.7/10): it is a textbook heatmap, and it invites a causal reading ("make better films") that the data cannot support.

**Be clear about the confidence.** R4, R5, R1 and R2 sit within 0.08 points of each other, and R4 wins only 23% of simulated scorings. It is the single best-supported winner, not a dominant one. The bottom of the table is far more certain: the two Seaborn rounds never win, and R3 and R8 are reliably last.

### Sensitivity: does the winner depend on the weights?
| Scenario | Winner | Runner-up |
|---|---|---|
| Competition weights | **R4** (7.56) | R5 |
| Equal weights (20% each) | R5 (7.67) | R1 |
| Without business | R6 (8.74) | R1 |
| Without clarity | R5 (7.71) | R2 |
| Without craft | R5 (7.54) | R4 |
| Without creativity | **R4** (8.61) | R1 |
| Without code | R2 (7.61) | R5 |

R4 wins under the brief's own weights and when creativity is removed. Its closest challenger, R5 (Plotnine logistic curves), wins more alternative scenarios because it pairs top creativity with solid business value. A reader who values novelty more than the brief does should read R5 as a co-favourite.

### Bias audit
| Check | Value |
|---|---|
| Spearman correlation, round number vs v1 score | +0.26 |
| Spearman correlation, round number vs v2 score | −0.53 |
| Mean v2 score, rounds 1–5 | 7.24 |
| Mean v2 score, rounds 6–10 | 6.93 |
| Spearman correlation, v1 rank vs v2 rank | +0.12 |

- **v1 showed a mild recency bias.** Later rounds scored higher, and the v1 winner was the final round.
- **v2 removes it, and the sign flips.** Under v2, earlier rounds score higher. That is not a reverse bias built into the checklist. Later rounds attempted harder forms (parallel coordinates, treemap) and longer code, which the objective items penalise.
- **The two methods barely agree** (rank correlation 0.12). Holistic scoring was largely a judgement of ambition; the checklist rewards what each chart demonstrably does.
- **Residual bias remains.** One author built and scored every round, so every item score is still a judgement. The anchors, evidence notes and robustness simulation make that judgement visible and testable, but they do not remove it. A blind second reviewer scoring [`item_scores.csv`](scoring_v2_checklist/item_scores.csv) independently is the recommended next check.

### Package comparison
| Package | Rounds | Avg weighted | Best rank | Avg code lines | Strength | Weakness |
|---|---|---|---|---|---|---|
| **Altair** | 4, 7 | **7.43** | 1 | 58.5 | Declarative layering; cleanest typography | Labels need manual spreading; titles and footers are awkward |
| Plotnine | 5, 6 | 7.42 | 2 | 63.5 | Grammar of graphics makes the creative forms easy | Verbose themes; mathtext `$` issue |
| Matplotlib | 1, 10 | 7.40 | 3 | 54.5 | Total control at the lowest line count | Every label placement is manual |
| Plotly Express | 2, 9 | 7.19 | 4 | 56.0 | Interactive HTML for free; fast facets and treemaps | `$` triggers LaTeX; empty facets and title layout needed workarounds |
| Seaborn | 3, 8 | 5.97 | 9 | 61.0 | Fast statistical layers (KDE) | Both rounds fell back on Matplotlib internals |

The top four packages are within 0.25 points of each other; Seaborn is the only clear outlier. **The chart chosen mattered more than the library.**

### Awards
- **Overall winner:** Round 4, Altair annotated heatmap (7.56, 23% win probability, first on every ranking measure).
- **Most creative:** Round 5, Plotnine logistic small multiples (creativity 10). It ties R6 on creativity and wins on weighted score (7.53 vs 7.32).
- **Most efficient implementation:** Round 1, Matplotlib bubble map: 1.56 weighted points per 10 code lines (48 lines, 3,221 characters). R4 is a close second at 1.54.

### Did successive rounds improve?
**No, not by the v2 measure.** Rounds 1–5 average 7.24 and rounds 6–10 average 6.93. The charts showed diminishing returns: later rounds chose more ambitious forms that were harder to read and needed more code.

The analysis showed rising returns. The most valuable late contributions were decisions rather than visuals:
- catching the 26% international-gross data gap in R7 and proving the ranking survives it;
- rejecting an unrealistic capital-reallocation scenario before R10.

v1 scored that analytical progress as chart quality, which is the main reason it favoured late rounds.
