"""Round 6 - Plotnine - Cumulative profit 'whale' curves: winners build it up, flops tear it down."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib as mpl
import pandas as pd
from plotnine import (aes, annotate, element_blank, element_line, element_text, geom_hline,
                      geom_line, geom_point, geom_text, ggplot, labs, scale_color_manual,
                      scale_x_continuous, scale_y_continuous, theme, theme_minimal)
from viz_common import (FONT_LIST, GENRE_COLORS, GENRE_ORDER, GRID, INK, MUTED, SOURCE_NOTE,
                        load_movies, out_path)

mpl.rcParams["text.parse_math"] = False
df = load_movies().sort_values("profit_adj", ascending=False)
g = df.groupby("genre", observed=True)
df["x"] = g.cumcount().add(1) / g["title"].transform("size")              # film rank percentile
df["y"] = g["profit_adj"].cumsum() / g["total_cost_adj"].transform("sum")  # cumulative ROI
start = pd.DataFrame({"genre": GENRE_ORDER, "x": 0.0, "y": 0.0})
curves = pd.concat([start, df[["genre", "x", "y"]]])
curves["genre"] = pd.Categorical(curves["genre"], GENRE_ORDER)
peaks = curves.loc[curves.groupby("genre", observed=True)["y"].idxmax().values].drop_duplicates("genre")
ends = curves.groupby("genre", observed=True).tail(1).copy()
ends["label"] = ends.apply(lambda r: f"{r.genre}  {r.y:+.0%}", axis=1)
nudge = {"Adventure": 0.012, "Romantic Comedy": 0.0, "Horror": -0.012, "Action": 0.03,
         "Comedy": -0.002, "Thriller/Suspense": -0.018, "Drama": 0.0}
ends["ly"] = ends["y"] + ends["genre"].map(nudge).astype(float)

plot = (
    ggplot(curves, aes("x", "y", color="genre"))
    + geom_hline(yintercept=0, color=INK, size=0.5)
    + geom_line(size=1.3)
    + geom_point(data=peaks, size=3.2, fill="white", stroke=1.3, shape="o")
    + geom_point(data=ends, size=2.6)
    + geom_text(aes(y="ly", label="label"), data=ends, x=1.015, ha="left", size=10,
                color=INK, fontweight="bold")
    + annotate("text", x=0.37, y=0.272, label="Peak: every winner banked\n(Adventure +26% of capital)",
               size=9, color=MUTED, ha="left", va="bottom")
    + annotate("text", x=0.06, y=-0.17, ha="left", size=9.5, color=MUTED,
               label="Downhill = flops eating the winnings.\nIn Drama, losers destroy 53 points "
                     "of return\nafter hits earned only 13.")
    + annotate("text", x=0.06, y=-0.30, ha="left", size=9, color=MUTED,
               label="Endpoint = pooled portfolio ROI (as in Round 1)")
    + scale_x_continuous(limits=(0, 1.22), breaks=[0, 0.25, 0.5, 0.75, 1],
                         labels=["Best film", "25%", "50%", "75%", "Worst film"],
                         expand=(0, 0.01))
    + scale_y_continuous(limits=(-0.45, 0.32), breaks=[-0.4, -0.2, 0, 0.2],
                         labels=lambda v: [f"{x:+.0%}" for x in v])
    + scale_color_manual(values=GENRE_COLORS, guide=None)
    + labs(
        title="Hits cannot outrun flops: every genre's winners are wiped out by its losers",
        subtitle=("Cumulative theatrical profit as a share of the genre's total capital (budget + "
                  "marketing), adding films from most to least profitable.\nThe rise shows how much "
                  "the winners earn; the fall shows what the long tail of misses costs. Fewer, "
                  "cheaper misses - not bigger hits - separate the leaders."),
        x="Films ranked by theatrical profit (share of genre's films)",
        y="Cumulative profit ÷ genre capital", caption=SOURCE_NOTE)
    + theme_minimal(base_size=11, base_family=FONT_LIST[0])
    + theme(
        figure_size=(13, 7.5), dpi=200,
        plot_title=element_text(size=17, weight="bold", color=INK, ha="left"),
        plot_subtitle=element_text(size=11, color=MUTED, ha="left", margin={"b": 12}),
        plot_caption=element_text(size=8.5, color=MUTED, ha="left"),
        plot_title_position="plot", plot_caption_position="plot",
        axis_title=element_text(size=10.5, color=MUTED), axis_text=element_text(color=MUTED, size=10),
        panel_grid_minor=element_blank(), panel_grid_major_x=element_blank(),
        panel_grid_major_y=element_line(color=GRID, size=0.5))
)
plot.save(out_path(__file__), verbose=False)
