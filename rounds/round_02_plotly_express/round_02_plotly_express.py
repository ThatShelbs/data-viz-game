"""Round 2 - Plotly Express - Small-multiple log-log scatter: the 'gross-multiple illusion'."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import numpy as np
import plotly.express as px
from viz_common import FONT, GENRE_ORDER, GRID, INK, MUTED, SOURCE_NOTE, load_movies, out_path

df = load_movies()
outcomes = ["Profitable", "Out-grossed budget, still lost money", "Grossed less than budget"]
df["outcome"] = np.select([df["profitable"], df["gross_multiple"] >= 1], outcomes[:2], outcomes[2])
viridis3 = dict(zip(outcomes, ["#3b528b", "#21a585", "#c2df23"]))
share = (df.groupby("genre", observed=True)["outcome"]
           .apply(lambda s: (s == outcomes[1]).mean()))

fig = px.scatter(
    df, x="budget_adj", y="ww_gross_adj", color="outcome", facet_col="genre",
    facet_col_wrap=4, category_orders={"genre": GENRE_ORDER, "outcome": outcomes},
    color_discrete_map=viridis3, log_x=True, log_y=True, opacity=0.75,
    hover_name="title", hover_data={"year": True, "gross_multiple": ":.2f", "roi": ":.0%"},
    facet_row_spacing=0.12, facet_col_spacing=0.03, width=1500, height=900)
fig.update_traces(marker=dict(size=6, line=dict(width=0.6, color="white")))

# Reference lines in every panel: 1x (gross = budget) and median break-even (3.2x)
line = np.array([5e5, 1e9])
for mult, label, dash in [(1, "1x budget", "dot"), (3.2, "break-even ~3.2x", "dash")]:
    fig.add_scatter(x=line, y=line * mult, mode="lines", line=dict(color=INK, width=1, dash=dash),
                    hoverinfo="skip", showlegend=False, row="all", col="all")
used = {t.xaxis for t in fig.data if t.mode == "markers"}
fig.data = [t for t in fig.data if t.xaxis in used]          # keep the key panel empty
empty = ({k for k in fig.layout if k.startswith("xaxis")} - {f"xaxis{a[1:]}" for a in used}).pop()
fig.layout[empty].visible = fig.layout["yaxis" + fig.layout[empty].anchor[1:]].visible = False

# Facet titles: genre + share of films in the illusion zone
fig.for_each_annotation(lambda a: a.update(
    text=f"<b>{a.text.split('=')[1]}</b>  <span style='color:{MUTED}'>"
         f"{share[a.text.split('=')[1]]:.0%} in the illusion zone</span>",
    font=dict(size=14, color=INK), x=a.x - 0.11, xanchor="left"))

ticks = dict(tickvals=[1e6, 1e7, 1e8, 1e9], ticktext=["$1M", "$10M", "$100M", "$1B"])
fig.update_xaxes(range=[6, 8.75], gridcolor=GRID, title=None, showticklabels=True, **ticks)
fig.update_yaxes(range=[4.5, 9.6], gridcolor=GRID, title=None, zeroline=False,
                 tickvals=[1e5, 1e6, 1e7, 1e8, 1e9], ticktext=["$100K", "$1M", "$10M", "$100M", "$1B"])
fig.add_annotation(text="Production budget (2009 $, log scale) →", xref="paper", yref="paper",
                   x=0.0, y=-0.07, showarrow=False, xanchor="left", font=dict(color=MUTED, size=12))
fig.add_annotation(text="Worldwide gross (2009 $, log) →", xref="paper", yref="paper", x=-0.055,
                   y=0.0, textangle=-90, showarrow=False, yanchor="bottom", font=dict(color=MUTED, size=12))

# Empty 8th panel becomes the key
fig.add_annotation(
    xref="paper", yref="paper", x=0.765, y=0.40, xanchor="left", yanchor="top", align="left",
    showarrow=False, font=dict(size=12.5, color=INK),
    text=("<b>How to read</b><br>Each dot is one film.<br>"
          "Dotted line: gross = budget (1x).<br>Dashed line: gross needed to break even<br>"
          "after theatre splits and marketing (~3.2x).<br><br>"
          "Dots <i>between</i> the lines look like hits<br>on a gross/budget basis, yet lose money."))
fig.update_layout(
    template="plotly_white", font=dict(family=FONT, color=INK), plot_bgcolor="white",
    title=dict(x=0.035, y=0.975, font=dict(size=24),
               text=("<b>40% of films out-grossed their budget and still lost money</b><br>"
                     f"<span style='font-size:15px;color:{MUTED}'>A 2x gross/budget ratio is not "
                     "a profit: studios keep ~50% of US and ~40% of international box office, then pay "
                     "for marketing. Thriller and Action are most exposed.</span>")),
    legend=dict(title=None, x=0.765, y=0.08, xanchor="left", yanchor="bottom",
                font=dict(size=12.5), itemsizing="constant"),
    margin=dict(l=110, r=40, t=140, b=110))
fig.add_annotation(text=SOURCE_NOTE, xref="paper", yref="paper", x=0, y=-0.12, showarrow=False,
                   xanchor="left", font=dict(size=10.5, color=MUTED))

fig.write_image(out_path(__file__), scale=2)
fig.write_html(out_path(__file__, "html"), include_plotlyjs="cdn")
