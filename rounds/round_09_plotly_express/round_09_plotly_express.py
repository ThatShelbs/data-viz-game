"""Round 9 - Plotly Express - Treemap of capital deployed (genre > budget tier), coloured by pooled ROI."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import plotly.express as px
from viz_common import FONT, INK, MUTED, SOURCE_NOTE, load_movies, out_path

USD = "&#36;"   # Plotly treats paired "$" as LaTeX, so use the HTML entity in titles
df = load_movies()
cells = (df.groupby(["genre", "budget_tier"], observed=True)
           .agg(capital=("total_cost_adj", "sum"), profit=("profit_adj", "sum"),
                films=("title", "size")).reset_index())
cells["capital_bn"] = cells["capital"] / 1e9
cells["roi"] = cells["profit"] / cells["capital"]
cells["budget_tier"] = cells["budget_tier"].astype(str) + " films"
big3 = cells[cells["genre"].isin(["Action", "Comedy", "Drama"])]
share_cap = big3["capital"].sum() / cells["capital"].sum()
share_loss = big3["profit"].sum() / cells["profit"].sum()
g = cells.groupby("genre")[["capital", "profit"]].sum()
cells["genre_label"] = cells["genre"].map(
    lambda x: f"<b>{x}</b>  ${g.capital[x] / 1e9:.0f}B  ·  ROI {g.profit[x] / g.capital[x]:+.0%}")

fig = px.treemap(
    cells, path=[px.Constant("All capital, 1995-2009"), "genre_label", "budget_tier"],
    values="capital_bn", color="roi", color_continuous_scale="Viridis",
    range_color=[-0.5, 0.5], custom_data=["films", "roi"], width=1500, height=950)
fig.update_traces(
    texttemplate="<b>%{label}</b><br>$%{value:.1f}B<br>ROI %{customdata[1]:+.0%}",
    hovertemplate="<b>%{label}</b><br>Capital $%{value:.2f}B<br>Pooled ROI %{color:+.1%}"
                  "<extra>%{customdata[0]} films</extra>",
    textfont=dict(size=15), marker=dict(line=dict(color="white", width=2.5), pad=dict(t=26)),
    root_color="#f4f4f7", tiling=dict(pad=3), sort=True)
fig.update_layout(
    font=dict(family=FONT, color=INK), margin=dict(l=40, r=250, t=210, b=70),
    title=dict(
        x=0.027, y=0.94, yref="container", yanchor="top", font=dict(size=24),
        text=f"<b>{share_cap:.0%} of the money went to the three worst-returning genres</b>",
        subtitle=dict(font=dict(size=15, color=MUTED), text=(
            f"Box area = capital deployed (budget + marketing, 2009 {USD}; {USD}135B in total). "
            f"Colour = pooled theatrical ROI (brighter = better).<br>Action, Comedy and Drama "
            f"absorbed {share_cap:.0%} of capital and produced {share_loss:.0%} of the {USD}33B "
            f"loss. The highest returns sit in the smallest boxes:<br>sub-{USD}15M Horror (+77%) "
            f"and Romantic Comedy (+31%) - starved of capital relative to their returns."))),
    coloraxis_colorbar=dict(title=dict(text="Pooled ROI", side="top"), tickformat="+.0%",
                            orientation="h", x=1.12, y=1.03, len=0.25, thickness=12,
                            xanchor="right", yanchor="bottom"))
for x, y, txt in [(0.973, 0.06, f"Sub-{USD}15M Horror<br><b>+77% ROI</b> on just {USD}0.5B"),
                  (0.977, 0.276, f"Sub-{USD}15M Romantic<br>Comedy <b>+31%</b> on {USD}0.3B")]:
    fig.add_annotation(x=x, y=y, xref="paper", yref="paper", text=txt, showarrow=True,
                       ax=110, ay=-30, arrowcolor=INK, arrowwidth=1, align="left",
                       xanchor="left", font=dict(size=13, color=INK))
fig.add_annotation(text=SOURCE_NOTE, xref="paper", yref="paper", x=0, y=-0.055,
                   showarrow=False, xanchor="left", font=dict(size=11, color=MUTED))
fig.write_image(out_path(__file__), scale=2)
fig.write_html(out_path(__file__, "html"), include_plotlyjs="cdn")
