"""Round 1 - Matplotlib - Risk-return bubble map of genre portfolios."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib.pyplot as plt
from viz_common import (GENRE_COLORS, GENRE_ORDER, GRID, INK, MUTED, FONT_LIST,
                        SOURCE_NOTE, load_summary, out_path)

s = load_summary()
s["loss_rate"] = (1 - s["hit_rate"]) * 100
s["port_roi"] = s["portfolio_roi"] * 100
s["capital_bn"] = s["total_cost_adj"] / 1e9

plt.rcParams.update({"font.family": FONT_LIST, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
fig, ax = plt.subplots(figsize=(12, 7.5), dpi=200)

# Bubbles: area proportional to capital deployed (budget + marketing, 2009 $)
ax.scatter(s["loss_rate"], s["port_roi"], s=s["capital_bn"] * 75,
           c=[GENRE_COLORS[g] for g in s.index], alpha=0.85,
           edgecolor="white", linewidth=2, zorder=3)

# Direct labels (data-coordinate anchors chosen to clear each bubble)
anchors = {"Horror": (61.9, -18.6, "center"), "Adventure": (66.6, -5.0, "left"),
           "Romantic Comedy": (71.7, -10.6, "left"), "Action": (78.9, -21.0, "center"),
           "Comedy": (74.8, -22.4, "center"), "Thriller/Suspense": (82.1, -36.0, "center"),
           "Drama": (77.6, -40.0, "right")}
for g, (x, y, ha) in anchors.items():
    r = s.loc[g]
    ax.text(x, y + 0.9, g, ha=ha, va="center", fontsize=11.5, fontweight="bold", color=INK)
    ax.text(x, y - 0.9, f"IMDb {r.median_imdb:.1f} · {int(r.n_films)} films · ${r.capital_bn:.0f}B",
            ha=ha, va="center", fontsize=9, color=MUTED)

# Break-even reference + "better" cue
ax.axhline(0, color=INK, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(85.8, 0.8, "Break-even (theatrical)", ha="right", va="bottom", fontsize=9, color=INK)
ax.text(59.2, 3.6, "↖ Better: fewer flops, higher pooled return", ha="left", va="center",
        fontsize=9.5, color=MUTED, style="italic")

ax.set(xlim=(59, 86), ylim=(-46, 6))
ax.set_xlabel("Probability a film loses money (share of films with negative theatrical profit)",
              fontsize=10.5, labelpad=10)
ax.set_ylabel("Pooled portfolio ROI (total profit ÷ total cost)", fontsize=10.5, labelpad=10)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%")
ax.grid(color=GRID, lw=0.8, zorder=0)
for side in ["top", "right", "left", "bottom"]:
    ax.spines[side].set_visible(False)
ax.tick_params(length=0, labelsize=10)

fig.text(0.06, 0.965, "Adventure, Romantic Comedy and Horror are the only genres within "
         "striking distance of break-even", fontsize=17, fontweight="bold", ha="left")
fig.text(0.06, 0.925, "Genre portfolios 1995-2009: odds of a loss vs. pooled return. Bubble area = "
         "capital deployed (budget + marketing, 2009 $).\nEvery genre loses money on theatrical "
         "release alone - the real question is how much, and how often.", fontsize=11, color=MUTED,
         ha="left", va="top")
fig.text(0.06, 0.02, SOURCE_NOTE, fontsize=8, color=MUTED, ha="left")
fig.subplots_adjust(left=0.08, right=0.97, top=0.84, bottom=0.12)
fig.savefig(out_path(__file__), facecolor="white")
