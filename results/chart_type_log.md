# Running chart-type log

Updated after each round was completed. Used as the no-repeat checklist for the next round.

| Round | Package | Chart type | Unit of analysis | Question it answered | What it left open (seed for next round) |
|---|---|---|---|---|---|
| 1 | Matplotlib | Risk-return bubble map (labelled quadrant scatter) | Genre portfolio | Which genres come closest to break-even, and how often do they lose? | Aggregates hide the film-level gap between "gross ratio" and real profit |
| 2 | Plotly Express | Small-multiple log-log scatter with 1x and break-even reference lines | Film | How many "hits" by gross/budget actually lose money? (40%) | Shows outcomes, not the *shape* of the risk per genre |
| 3 | Seaborn | Ridgeline density plot + margin stat table | Film ROI distribution | How fat is each genre's winning tail vs. its loss mass? | Says nothing about *why* some films win: reception? |
| 4 | Altair | Annotated heatmap (genre x rating band) | Genre x IMDb band | Does audience approval drive profit? (Yes: 13% -> 39% hit rate) | The other controllable lever, budget size, is untested |
| 5 | Plotnine | Highlighted small multiples of logistic-regression curves with rugs | Film, modelled | Does spending more raise the odds? (Only for Adventure/Action) | Odds of a hit ignore *magnitude*: how much do winners vs. losers move the total? |
| 6 | Plotnine | Cumulative profit ("whale") curves, ranked best -> worst film | Genre portfolio built film by film | Are portfolios won by hits or lost by flops? (Flops decide) | Time dimension untouched: are these genre economics stable or shifting? |
| 7 | Altair | Robustness slopegraph across three data scenarios | Genre x data scenario | While probing time trends, found 26% of films lack international gross. Does the ranking survive? (Yes) | With the ranking trusted, how should all three dimensions be weighed together? |
| 8 | Seaborn | Parallel-coordinates profiles (7 min-max scaled axes) | Genre profile | Which genre balances return, risk and reception? (Adventure: #1-2 on all seven) | Profiles ignore *where the money actually went* |
| 9 | Plotly Express | Treemap (genre > budget tier), area = capital, colour = ROI | Capital allocation | Where was capital deployed vs. where it earned? (63% to the worst three genres) | Still needs the brief's core distinction made explicit: gross ratio vs. profit, step by step |
| 10 | Matplotlib | Small-multiple horizontal waterfalls (box office -> studio profit per $1 budget) | Genre economics per budget dollar | Why does a 2-3x gross multiple still lose money? | - (final round) |

Chart types used: bubble scatter, faceted log-log scatter, ridgeline, heatmap, logistic small multiples,
cumulative curve, slopegraph, parallel coordinates, treemap, waterfall. No type was repeated.

Note on Round 10: a capital-reallocation "bridge" was prototyped first and rejected before
rendering, because the counterfactual required Adventure to absorb 41% of all capital at its
historical ROI, an assumption too unrealistic to present to a studio.
