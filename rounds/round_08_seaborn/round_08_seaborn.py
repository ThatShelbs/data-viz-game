"""Round 8 - Seaborn - Parallel-coordinates genre profiles across return, risk and reception."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from viz_common import (FONT_LIST, GENRE_COLORS, GENRE_ORDER, GRID, INK, MUTED, SOURCE_NOTE,
                        load_summary, out_path)

s = load_summary()
axes_spec = [  # (column, axis label, group, formatter)
    ("median_roi", "Median film\nROI", "RETURN", "{:+.0%}"),
    ("portfolio_roi", "Pooled\nportfolio ROI", "RETURN", "{:+.0%}"),
    ("hit_rate", "Hit rate\n(% profitable)", "RISK", "{:.0%}"),
    ("roi_p10", "Downside\n(10th pct ROI)", "RISK", "{:+.0%}"),
    ("roi_p90", "Upside\n(90th pct ROI)", "RISK", "{:+.0%}"),
    ("median_imdb", "Audience\n(IMDb median)", "RECEPTION", "{:.1f}"),
    ("median_rt", "Critics\n(Rotten Tomatoes)", "RECEPTION", "{:.0f}%"),
]
cols = [a[0] for a in axes_spec]
scaled = (s[cols] - s[cols].min()) / (s[cols].max() - s[cols].min())   # 0 = worst, 1 = best
long = scaled.reset_index().melt(id_vars="genre", var_name="metric", value_name="score")
long["x"] = long["metric"].map({c: i for i, c in enumerate(cols)})
width = {"Adventure": 4.5, "Horror": 2.6, "Drama": 2.6}

sns.set_theme(style="white", rc={"font.family": FONT_LIST, "text.color": INK})
fig, ax = plt.subplots(figsize=(15, 8.4), dpi=200)
for i in range(len(cols)):                                   # the parallel axes
    ax.plot([i, i], [0, 1], color=GRID, lw=1.2, zorder=0)
sns.lineplot(data=long, x="x", y="score", hue="genre", hue_order=GENRE_ORDER, palette=GENRE_COLORS,
             size="genre", sizes={g: width.get(g, 1.4) for g in GENRE_ORDER}, legend=False,
             sort=False, ax=ax, alpha=0.95)
sns.scatterplot(data=long, x="x", y="score", hue="genre", palette=GENRE_COLORS, s=55,
                edgecolor="white", linewidth=1.2, legend=False, ax=ax, zorder=4)
for line, g in zip(ax.lines[len(cols):], GENRE_ORDER):      # fade the four supporting genres
    line.set_alpha(1 if g in width else 0.4)

# Best / worst raw values at each axis end, group headers on top
for i, (c, label, grp, fmt) in enumerate(axes_spec):
    ax.text(i, 1.045, f"best {fmt.format(s[c].max())}", ha="center", fontsize=9.5, color=MUTED)
    ax.text(i, -0.06, f"worst {fmt.format(s[c].min())}", ha="center", fontsize=9.5, color=MUTED)
    ax.text(i, -0.15, label, ha="center", va="top", fontsize=11, color=INK, fontweight="bold")
for grp, (x0, x1) in {"RETURN": (0, 1), "RISK": (2, 4), "RECEPTION": (5, 6)}.items():
    ax.plot([x0 - 0.3, x1 + 0.3], [1.12, 1.12], color=INK, lw=1)
    ax.text((x0 + x1) / 2, 1.14, grp, ha="center", fontsize=11, fontweight="bold",
            color=INK, va="bottom")

# Direct labels at the right edge, spread to avoid collisions
ends = scaled["median_rt"].sort_values(ascending=False)
y_lab, prev = {}, 9
for g, v in ends.items():
    y_lab[g] = prev = min(v, prev - 0.065)
for g in GENRE_ORDER:
    ax.text(6.18, y_lab[g], g, va="center", fontsize=11.5, color=INK,
            fontweight="bold" if g in width else "normal", alpha=1 if g in width else 0.75)

ax.annotate("Adventure: #1 or #2 on all seven\nmeasures - the only all-rounder",
            xy=(3, scaled.loc["Adventure", "roi_p10"]), xytext=(2.55, 0.55), fontsize=11,
            color=INK, ha="left", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
ax.text(5.08, 0.10, "Horror and Drama mirror each other:\nbest money vs. best reviews",
        fontsize=11, color=INK, ha="left", va="center")

ax.set(xlim=(-0.35, 7.2), ylim=(-0.32, 1.2), xticks=[], yticks=[], xlabel="", ylabel="")
sns.despine(left=True, bottom=True)
fig.text(0.04, 0.955, "Adventure is the only genre that balances return, risk and reception",
         fontsize=20, fontweight="bold", color=INK)
fig.text(0.04, 0.915, "Each line is a genre's profile across seven measures, every axis rescaled "
         "so the top is the best genre and the bottom the worst.\nHorror wins on money but sits last "
         "with audiences and critics; Drama is the reverse. Everyone else is a compromise.",
         fontsize=12, color=MUTED, va="top")
fig.text(0.04, 0.025, SOURCE_NOTE, fontsize=8.5, color=MUTED)
fig.subplots_adjust(left=0.04, right=0.97, top=0.80, bottom=0.07)
fig.savefig(out_path(__file__), facecolor="white")
