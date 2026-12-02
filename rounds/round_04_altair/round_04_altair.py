"""Round 4 - Altair (Vega-Lite) - Annotated heatmap: hit rate by genre x audience-rating band."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import altair as alt
import pandas as pd
from viz_common import FONT, GENRE_ORDER, INK, MUTED, SOURCE_NOTE, load_movies, out_path

df = load_movies()
bands = ["Below 5.0", "5.0-5.9", "6.0-6.9", "7.0+"]
df["band"] = pd.cut(df["imdb_rating"], [0, 5, 6, 7, 10], labels=bands, right=False)
cells = pd.concat([df, df.assign(genre="All genres")])     # add a total row
grid = (cells.groupby(["genre", "band"], observed=True)
             .agg(hit=("profitable", "mean"), n=("profitable", "size")).reset_index())
grid["genre"] = grid["genre"].astype(str)
grid["n_label"] = grid["n"].map(lambda n: f"n={n}" + (" (thin)" if n < 20 else ""))
rows = GENRE_ORDER + ["All genres"]

base = alt.Chart(grid).encode(
    x=alt.X("band:O", sort=bands, title="Film's IMDb audience rating",
            axis=alt.Axis(orient="top", labelAngle=0, labelFontSize=13, titleFontSize=12, titleColor=MUTED,
                          labelColor=INK, domain=False, ticks=False, titlePadding=12)),
    y=alt.Y("genre:N", sort=rows, title=None,
            axis=alt.Axis(labelFontSize=14, labelFontWeight="bold", labelColor=INK,
                          domain=False, ticks=False, labelPadding=10)))

heat = base.mark_rect(stroke="white", strokeWidth=3, cornerRadius=4).encode(
    color=alt.Color("hit:Q", scale=alt.Scale(scheme="viridis", domain=[0, 0.75]),
                    legend=alt.Legend(title="Share of films profitable", format=".0%",
                                      orient="right", direction="vertical", gradientLength=300,
                                      titleFontSize=12, labelFontSize=11, titleColor=MUTED)),
    tooltip=["genre", "band", alt.Tooltip("hit:Q", format=".0%"), "n"])
text_color = alt.condition("datum.hit > 0.42", alt.value(INK), alt.value("white"))
pct = base.mark_text(fontSize=19, fontWeight="bold", dy=-8).encode(
    text=alt.Text("hit:Q", format=".0%"), color=text_color)
n = base.mark_text(fontSize=11, dy=14).encode(text="n_label:N", color=text_color)

chart = (heat + pct + n).properties(
    width=620, height=560,
    title=alt.TitleParams(
        "Audience approval is the strongest profit lever - in every genre",
        subtitle=["Share of films with positive theatrical profit, by genre and IMDb rating. A 7+ "
                  "rated film is 3x as likely to profit as a sub-5 one (39% vs 13%).",
                  "Horror is the exception that proves the rule: even its poorly rated films "
                  "profit 22% of the time, so cheap scares remain a defensible floor.",
                  "Action and Thriller never reach coin-flip odds, even when audiences love them."],
        anchor="start", fontSize=22, subtitleFontSize=13, subtitleColor=MUTED, color=INK,
        offset=18, subtitlePadding=8))
note = alt.Chart(pd.DataFrame({"t": [SOURCE_NOTE]})).mark_text(
    align="left", fontSize=10, color=MUTED).encode(text="t:N", x=alt.value(-200)).properties(width=620, height=10)
final = alt.vconcat(chart, note, spacing=40).configure(
    font=FONT.split(",")[0], background="white", padding=30).configure_view(strokeWidth=0)
final.save(str(out_path(__file__)), scale_factor=2)
final.save(str(out_path(__file__, "html")))
