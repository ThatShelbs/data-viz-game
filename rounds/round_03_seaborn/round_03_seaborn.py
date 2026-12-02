"""Round 3 - Seaborn - Ridgeline of film-level ROI distributions (log cost-recovery scale)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from viz_common import (FONT_LIST, GENRE_COLORS, GENRE_ORDER, INK, MUTED, SOURCE_NOTE,
                        load_movies, out_path)

df = load_movies()
# Cost recovery = rentals / total cost = 1 + ROI. Log scale makes 0.5x and 2x symmetric.
df["recovery"] = (df["rentals"] / df["total_cost"]).clip(0.03, 30)
CLIP = (np.log10(0.03), np.log10(30))  # kde clip is applied in log space

sns.set_theme(style="white", rc={"axes.facecolor": (0, 0, 0, 0), "font.family": FONT_LIST,
                                 "text.color": INK, "xtick.color": MUTED})
g = sns.FacetGrid(df, row="genre", hue="genre", row_order=GENRE_ORDER, hue_order=GENRE_ORDER,
                  palette=GENRE_COLORS, aspect=9, height=1.05)
g.map(sns.kdeplot, "recovery", log_scale=True, fill=True, alpha=0.9, lw=0, bw_adjust=0.8,
      clip=CLIP)
g.map(sns.kdeplot, "recovery", log_scale=True, color="white", lw=1.8, bw_adjust=0.8,
      clip=CLIP)


COLS = [(1.10, "Profitable"), (1.27, "Median ROI"), (1.44, "Top-decile ROI")]


def annotate(x, color, label):
    ax = plt.gca()
    q50, q90 = np.quantile(x, [0.5, 0.9])
    ax.axvline(1, color=INK, lw=1, ls=(0, (3, 3)), ymax=0.9)
    ax.plot(q50, 0, marker="^", ms=9, color=INK, mec="white", mew=1.2, clip_on=False, zorder=5)
    tr = ax.transAxes
    ax.text(-0.01, 0.12, label, fontweight="bold", fontsize=13, color=INK, ha="right",
            va="center", transform=tr)
    for (cx, _), val in zip(COLS, [f"{(x > 1).mean():.0%}", f"{q50 - 1:+.0%}", f"{q90 - 1:+.0%}"]):
        ax.text(cx, 0.12, val, fontsize=12, color=INK, ha="right", va="center", transform=tr)


g.map(annotate, "recovery")
g.figure.set_size_inches(14, 8.5)
g.figure.subplots_adjust(hspace=-0.3, top=0.80, bottom=0.12, left=0.15, right=0.70)
g.set_titles("")
g.set(yticks=[], ylabel="", xlim=(0.03, 31))
g.despine(left=True, bottom=True)
ticks = [0.05, 0.1, 0.25, 0.5, 1, 2, 4, 10, 25]
for i, ax in enumerate(g.axes.flat):
    ax.set_zorder(len(GENRE_ORDER) - i)      # upper ridge in front: its markers stay visible
    ax.set_xticks(ticks, [f"{t - 1:+.0%}" if t != 1 else "0%" for t in ticks], fontsize=10)
    ax.tick_params(axis="x", length=0)
top = g.axes.flat[0]
for cx, head in COLS:
    top.text(cx, 1.0, head, fontsize=10, color=MUTED, ha="right", transform=top.transAxes)
top.text(1.04, 1.0, "break-even", fontsize=9.5, color=INK, ha="left",
         transform=top.get_xaxis_transform())
g.axes.flat[-1].set_xlabel("Estimated theatrical ROI per film (log scale: rentals ÷ "
                           "budget-plus-marketing)", fontsize=11, color=MUTED, labelpad=10)

fig = g.figure
fig.text(0.025, 0.965, "Most films lose money; genre decides how fat the winning tail is",
         fontsize=19, fontweight="bold", color=INK)
fig.text(0.025, 0.925, "Distribution of film-level theatrical ROI, 1995-2009 (▲ = median film; "
         "ROI below -97% pooled at the left edge). Horror and Romantic Comedy carry the\nlongest "
         "right tails (cheap breakouts). Action's upside is capped: even its top-decile film "
         "returns only +32%.", fontsize=11.5, color=MUTED, va="top")
fig.text(0.025, 0.025, SOURCE_NOTE, fontsize=8.5, color=MUTED)
fig.savefig(out_path(__file__), dpi=200, facecolor="white")
