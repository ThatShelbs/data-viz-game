# Data preparation log

Source: `data\raw\movies.json` (https://raw.githubusercontent.com/vega/vega-datasets/main/data/movies.json)

## Filtering funnel

| Step | Rows remaining |
|---|---|
| Raw records | 3,201 |
| Drop exact title+year duplicates | 3,201 |
| Non-missing budget & gross, gross > 0 (zero = unreleased / not tracked) | 3,146 |
| Worldwide gross >= US gross (internal consistency) | 3,146 |
| Release year 1995-2009 | 2,388 |
| Production budget >= $1,000,000 | 2,254 |
| Has Major Genre and IMDB rating | 2,056 |
| Genres with >= 30 films | 1,968 |

## Validation notes

- 24 release dates had two-digit years parsed into the future (e.g. 2046); shifted back 100 years.
- Same-title records in different years are remakes (e.g. *Casino Royale* 1967 vs 2006) and are kept as separate films.
- Worldwide gross of 0 marks films never released / not tracked; dropped.
- Genres dropped for small sample: {'Black Comedy': np.int64(27), 'Musical': np.int64(25), 'Documentary': np.int64(16), 'Western': np.int64(16), 'Concert/Performance': np.int64(4)}.
- `US DVD Sales` (82% missing) and `Running Time` (62% missing) are not used.
- Rotten Tomatoes is 19% missing in the population, so IMDB rating is the primary reception metric; RT is secondary.

## Derived metrics

| Metric | Definition |
|---|---|
| `gross_multiple` | worldwide gross / production budget (the headline 'ratio') |
| `rentals` | 50% of US gross + 40% of international gross |
| `total_cost` | production budget x 1.5 (P&A marketing ~= 50% of budget) |
| `profit` | rentals - total_cost (theatrical-only estimated studio profit) |
| `roi` | profit / total_cost |
| `profitable` | profit > 0 |
| `breakeven_multiple` | gross multiple needed for profit = 0 given the film's US/intl mix |
| `*_adj` | constant 2009 US dollars via BLS CPI-U annual averages |
| `portfolio_roi` | sum(profit_adj) / sum(total_cost_adj) per genre: what a studio funding every film in the genre would have earned |
| `hit_rate` | share of films with profit > 0 |

Final analytical population: **1,968 films, 7 genres, 1995-2009**.
