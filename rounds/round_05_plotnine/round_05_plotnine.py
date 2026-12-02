"""Round 5 - Plotnine - Highlighted small multiples of logistic profit-probability curves vs budget."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib as mpl
import numpy as np
import pandas as pd
import statsmodels.api as sm
from plotnine import (aes, element_blank, element_line, element_text, facet_wrap, geom_hline,
                      geom_rug, geom_smooth, geom_text, ggplot, labs, scale_color_manual,
                      scale_fill_manual, scale_x_log10, scale_y_continuous, theme, theme_minimal)
from viz_common import (FONT_LIST, GENRE_COLORS, GENRE_ORDER, GRID, INK, MUTED, SOURCE_NOTE,
                        load_movies, out_path)

mpl.rcParams["text.parse_math"] = False   # literal "$" in labels
df = load_movies()
df["won"] = df["profitable"].astype(int)
df["budget_m"] = df["budget_adj"] / 1e6

# Facet strip text: fitted odds at $10M vs $100M (same logistic model the curves draw)
def odds(d):
    m = sm.Logit(d["won"], sm.add_constant(np.log10(d["budget_m"]))).fit(disp=0)
    p10, p100 = m.predict(sm.add_constant(np.log10([10, 100]), has_constant="add"))
    return f"{d.name}\n$10M → $100M: {p10:.0%} → {p100:.0%}"

strip = df.groupby("genre", observed=True).apply(odds, include_groups=False)
df["panel"] = pd.Categorical(df["genre"].map(strip), [strip[g] for g in GENRE_ORDER])
context = df.drop(columns=["panel"]).rename(columns={"genre": "other"})  # grey ghosts in every panel
glm = {"family": sm.families.Binomial()}

plot = (
    ggplot(df, aes("budget_m", "won"))
    + geom_hline(yintercept=df["won"].mean(), color=MUTED, linetype="dashed", size=0.4)
    + geom_smooth(aes(group="other"), data=context, method="glm", method_args=glm, se=False,
                  color="#c9c9d3", size=0.6)
    + geom_rug(aes(color="genre"), data=df[df["won"] == 1], sides="t", alpha=0.35, length=0.05)
    + geom_rug(data=df[df["won"] == 0], sides="b", color=MUTED, alpha=0.15, length=0.05)
    + geom_smooth(aes(color="genre", fill="genre"), method="glm", method_args=glm, se=True,
                  size=1.6, alpha=0.18)
    + geom_text(aes(x=1.2, y=df["won"].mean() + 0.035), data=df.drop_duplicates("panel"),
                label="all-film average", ha="left", size=7.5, color=MUTED)
    + facet_wrap("panel", ncol=7)
    + scale_x_log10(breaks=[1, 10, 100], labels=["$1M", "$10M", "$100M"])
    + scale_y_continuous(limits=(0, 1), breaks=[0, 0.25, 0.5, 0.75, 1],
                         labels=lambda v: [f"{x:.0%}" for x in v])
    + scale_color_manual(values=GENRE_COLORS, guide=None)
    + scale_fill_manual(values=GENRE_COLORS, guide=None)
    + labs(
        title="Scale pays only for spectacle: bigger budgets lift the odds in Adventure and "
              "Action, and erode them everywhere else",
        subtitle=("Probability a film turns a theatrical profit vs. production budget (2009 $, log "
                  "scale). Coloured line = logistic fit with 95% band; grey lines = the other six "
                  "genres.\nTicks on top = profitable films, bottom = money-losers. Horror's odds "
                  "halve from $10M to $100M (statistically significant, as are Drama and Thriller)."),
        x="Production budget", y="P(profitable)", caption=SOURCE_NOTE)
    + theme_minimal(base_size=11, base_family=FONT_LIST[0])
    + theme(
        figure_size=(17, 6.2), dpi=200,
        plot_title=element_text(size=17, weight="bold", color=INK, ha="left"),
        plot_subtitle=element_text(size=11, color=MUTED, ha="left", margin={"b": 14}),
        plot_caption=element_text(size=8.5, color=MUTED, ha="left"),
        plot_title_position="plot", plot_caption_position="plot",
        strip_text=element_text(size=10.5, color=INK, ha="left", weight="bold"),
        axis_title=element_text(size=10, color=MUTED), axis_text=element_text(color=MUTED),
        panel_grid_minor=element_blank(), panel_grid_major=element_line(color=GRID, size=0.4),
        panel_spacing=0.025, plot_background=element_line(color="white"))
)
plot.save(out_path(__file__), verbose=False)
