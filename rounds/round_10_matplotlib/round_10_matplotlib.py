"""Round 10 - Matplotlib - Small-multiple horizontal waterfalls: from gross multiple to studio profit."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib.pyplot as plt
from viz_common import (FONT_LIST, GENRE_COLORS, GENRE_ORDER, GRID, INK, MUTED, SOURCE_NOTE,
                        load_movies, out_path)

plt.rcParams.update({"font.family": FONT_LIST, "text.color": INK, "text.parse_math": False})
df = load_movies()
df["intl_adj"] = df["ww_gross_adj"] - df["us_gross_adj"]
sums = df.groupby("genre", observed=True)[["ww_gross_adj", "us_gross_adj", "intl_adj",
                                           "budget_adj"]].sum()
per_dollar = sums.div(sums["budget_adj"], axis=0)        # everything per $1 of production budget
steps = ["Worldwide box office", "US cinemas keep 50%", "Intl. cinemas keep 60%",
         "Production budget", "Marketing (P&A)", "Studio profit"]
DEDUCT = "#c9c9d3"

fig, axes = plt.subplots(1, 7, figsize=(19, 7.4), dpi=200, sharey=True)
for ax, g in zip(axes, GENRE_ORDER):
    p = per_dollar.loc[g]
    deltas = [p.ww_gross_adj, -0.5 * p.us_gross_adj, -0.6 * p.intl_adj, -1.0, -0.5]
    level, rows = 0.0, []
    for d in deltas:                                     # running total -> floating bars
        rows.append((min(level, level + d), abs(d)))
        level += d
    rows.append((min(0, level), abs(level)))
    colors = [GENRE_COLORS[g]] + [DEDUCT] * 4 + [GENRE_COLORS[g]]
    for i, ((left, width), c) in enumerate(zip(rows, colors)):
        ax.barh(i, width, left=left, color=c, height=0.62, edgecolor="white", lw=1.5)
        val = deltas[i] if i < 5 else level
        txt = f"{val:+.2f}x" if i else f"{val:.2f}x"
        ax.text(left + width + 0.06 if i == 0 else left - 0.06, i, txt, va="center",
                ha="left" if i == 0 else "right", fontsize=9.5,
                color=INK, fontweight="bold" if i in (0, 5) else "normal")
    for i in range(5):                                   # connector lines between steps
        x = sum(deltas[: i + 1])
        ax.plot([x, x], [i + 0.31, i + 0.69], color=MUTED, lw=0.8)
    ax.axvline(0, color=INK, lw=1)
    ax.axvline(1, color=MUTED, lw=0.8, ls=(0, (2, 2)))
    ax.set_title(g, fontsize=12.5, fontweight="bold", loc="left", color=INK, pad=24)
    ax.text(0, 1.035, f"grosses {p.ww_gross_adj:.1f}x, nets {level:+.2f}x",
            transform=ax.transAxes, fontsize=10, color=MUTED)
    ax.set_xlim(-1.2, 3.6)
    ax.set_xticks([0, 1, 2, 3], ["0", "1x", "2x", "3x"])
    ax.tick_params(length=0, labelsize=9.5, colors=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_yticks(range(6), steps, fontsize=11, color=INK)
axes[0].invert_yaxis()

fig.text(0.015, 0.955, "Even a 3x box-office multiple loses money: cinemas and marketing "
         "consume the rest", fontsize=20, fontweight="bold", color=INK)
fig.text(0.015, 0.905, "Where each $1 of production budget goes, pooled across every film in the "
         "genre (2009 $; dotted line = 1x budget). Every genre's box office is 2-3x its budget - the 'ratio' that looks "
         "like\nsuccess - yet after cinemas keep their share and marketing is paid, all seven "
         "lose money theatrically. Adventure comes closest (-0.07x) despite international "
         "cinemas taking a larger cut of its 58% overseas gross.",
         fontsize=11.5, color=MUTED, va="top")
fig.text(0.015, 0.02, SOURCE_NOTE + " Exhibitor shares are industry rules of thumb; home "
         "video and TV revenue are excluded.", fontsize=8.5, color=MUTED)
fig.subplots_adjust(left=0.105, right=0.99, top=0.76, bottom=0.10, wspace=0.08)
fig.savefig(out_path(__file__), facecolor="white")
