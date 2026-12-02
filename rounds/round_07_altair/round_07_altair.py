"""Round 7 - Altair (Vega-Lite) - Robustness slopegraph: does the genre ranking survive a data gap?"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import altair as alt
import pandas as pd
from viz_common import FONT, GENRE_COLORS, GENRE_ORDER, INK, MUTED, ROOT, SOURCE_NOTE, out_path

# Built by analysis/sensitivity_intl_gross.py from the shared prepared dataset
s = pd.read_csv(ROOT / "results" / "sensitivity_intl_gross.csv")
steps = {"A_all_films": "All 1,968 films\n(competition population)",
         "B_intl_reported": "Only films with\ninternational gross reported",
         "C_2004_2009": "Only 2004-2009 releases\n(near-complete data)"}
s["step"] = s["scenario"].map(steps)
order = list(steps.values())


def spread(y, gap=0.024):
    """Nudge label positions apart so endpoint labels never collide."""
    y = y.sort_values(ascending=False).copy()
    for i in range(1, len(y)):
        y.iloc[i] = min(y.iloc[i], y.iloc[i - 1] - gap)
    return y


ends = s[s["scenario"].isin(["A_all_films", "C_2004_2009"])].copy()
ends["label_y"] = ends.groupby("scenario")["median_roi"].transform(spread)
ends["text"] = ends.apply(lambda r: f"{r.genre}  {r.median_roi:+.0%}" if r.scenario[0] == "A"
                          else f"{r.median_roi:+.0%}  {r.genre}  #{r.rank_median_roi}", axis=1)

color = alt.Color("genre:N", scale=alt.Scale(domain=GENRE_ORDER, range=list(GENRE_COLORS.values())),
                  legend=None)
x = alt.X("step:N", sort=order, title=None,
          axis=alt.Axis(orient="top", labelAngle=0, labelFontSize=12.5, labelColor=INK,
                        labelExpr="split(datum.label, '\\n')", domain=False, ticks=False,
                        labelPadding=14, grid=True, gridColor="#d9d9e0"))
y = alt.Y("median_roi:Q", scale=alt.Scale(domain=[-0.66, 0.02], nice=False), axis=None)
base = alt.Chart(s).encode(x=x, y=y, color=color, detail="genre:N")
emphasis = alt.condition("indexof(['Horror','Adventure','Romantic Comedy'], datum.genre) >= 0",
                         alt.value(1), alt.value(0.35))
lines = base.mark_line(strokeWidth=3).encode(opacity=emphasis)
mid = base.transform_filter("datum.scenario == 'B_intl_reported'").mark_text(
    align="center", dy=-15, fontSize=11, color=MUTED).encode(
    text=alt.Text("median_roi:Q", format="+.0%"), color=alt.value(MUTED))
dots = base.mark_circle(size=140, stroke="white", strokeWidth=2, opacity=1).encode(
    tooltip=["genre", "step", alt.Tooltip("median_roi:Q", format="+.0%"),
             alt.Tooltip("hit_rate:Q", format=".0%"), "n_films", "rank_median_roi"])
label = lambda scen, align, dx: alt.Chart(ends[ends["scenario"] == scen]).mark_text(  # noqa: E731
    align=align, dx=dx, fontSize=12.5, fontWeight="bold", color=INK).encode(
    x=x, y=alt.Y("label_y:Q", scale=alt.Scale(domain=[-0.66, 0.02], nice=False)), text="text:N")
callout = alt.Chart(pd.DataFrame({"step": [order[0]], "y": [-0.06],
                                  "t": ["Horror is #1 in every scenario; the top-3 set never changes"]})
                    ).mark_text(fontSize=12.5, color=INK, fontStyle="italic", align="left", dx=-120).encode(
    x=alt.X("step:N", sort=order), y="y:Q", text="t:N")

chart = (lines + mid + dots + label("A_all_films", "right", -14) + label("C_2004_2009", "left", 14)
         + callout).properties(
    width=760, height=560,
    title=alt.TitleParams(
        "The genre ranking survives a stress test of the data",
        subtitle=["26% of films record no international gross (half of all 1995-99 releases) - a gap "
                  "in the source data that understates their profit.",
                  "Removing those films, or keeping only recent releases, lifts the levels but barely "
                  "reshuffles the order. Horror, Romantic Comedy and",
                  "Adventure stay on top; Drama and Thriller stay at the bottom. Values = median film's "
                  "theatrical ROI. The ranking is robust; absolute levels are conservative."],
        anchor="start", fontSize=22, subtitleFontSize=13, subtitleColor=MUTED, color=INK,
        offset=24, subtitlePadding=8))
note = alt.Chart(pd.DataFrame({"t": [SOURCE_NOTE + "  Sensitivity: analysis/sensitivity_intl_gross.py"]})
                 ).mark_text(align="left", fontSize=10, color=MUTED).encode(
    text="t:N", x=alt.value(-60)).properties(width=760, height=10)
final = alt.vconcat(chart, note, spacing=30).configure(
    font=FONT.split(",")[0], background="white", padding={"left": 80, "right": 200,
                                                          "top": 30, "bottom": 30}
).configure_view(strokeWidth=0)
final.save(str(out_path(__file__)), scale_factor=2)
final.save(str(out_path(__file__, "html")))
