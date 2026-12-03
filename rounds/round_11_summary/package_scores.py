"""Round 11 - Competition summary: overall score per package (mean of its two rounds), as a
horizontal bar chart with the winning package highlighted.

Not a competing round: it reads results/scoring_v2_checklist/, so run_all.py runs it after
scoring. Named package_scores.py so the round_*/round_*.py globs leave it out.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib.pyplot as plt
import pandas as pd
from viz_common import FONT_LIST, INK, MUTED, ROOT

plt.rcParams.update({"font.family": FONT_LIST, "text.color": INK, "text.parse_math": False})
res = ROOT / "results" / "scoring_v2_checklist"
pk = pd.read_csv(res / "package_summary.csv").sort_values("avg_weighted", ascending=False)
sc = pd.read_csv(res / "scores.csv")
NAME = {"plotly express": "Plotly Express"}
name = lambda p: NAME.get(p, p.title())
ACCENT = "#21918c"          # Viridis mid-teal: the winner, matching summary.png
BAR = "#c9c9d3"             # the field

top, runner, last = pk.iloc[0], pk.iloc[1], pk.iloc[-1]
fig, ax = plt.subplots(figsize=(12, 6.2), dpi=200)
ypos = range(len(pk))
for y, (_, p) in zip(ypos, pk.iterrows()):
    is_top = p.package == top.package
    ax.barh(y, p.avg_weighted, height=0.62, color=ACCENT if is_top else BAR, zorder=2)
    ax.text(p.avg_weighted + 0.08, y, f"{p.avg_weighted:.2f}", va="center", ha="left",
            fontsize=14 if is_top else 12, fontweight="bold" if is_top else "normal",
            color=INK)
    rounds = sc[sc.package == p.package].sort_values("round")
    detail = "   ".join(f"R{int(r['round'])} {r.weighted:.2f}" for _, r in rounds.iterrows())
    ax.text(p.avg_weighted + 0.62, y, detail, va="center", ha="left", fontsize=10,
            color=MUTED)
    if is_top:
        ax.text(p.avg_weighted - 0.15, y, "WINNER", va="center", ha="right", fontsize=11,
                fontweight="bold", color="white")
ax.set_yticks(list(ypos), [name(p) for p in pk.package], fontsize=12.5, color=INK)
ax.invert_yaxis()
ax.set_xlim(0, 9.6)
ax.set_xticks([])                                        # every bar is labelled: no grid needed
ax.tick_params(length=0, colors=MUTED, labelsize=10)
ax.tick_params(axis="y", colors=INK, pad=8)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.axvline(0, color=INK, lw=1, zorder=3)
ax.text(0, -0.03, "Average weighted v2 score of the package's two rounds (0-10)",
        transform=ax.transAxes, fontsize=10, color=MUTED, va="top")

gap = top.avg_weighted - runner.avg_weighted
spread = pk.iloc[0].avg_weighted - pk.iloc[3].avg_weighted
fig.text(0.02, 0.95, f"{name(top.package)} edges {name(runner.package)} by {gap:.3f} - "
         f"the top four packages sit within {spread:.2f} points", fontsize=19,
         fontweight="bold", color=INK)
fig.text(0.02, 0.895, f"Each package was used in two rounds. {name(last.package)} trails the "
         f"field by {pk.iloc[-2].avg_weighted - last.avg_weighted:.1f} points: neither of its "
         "rounds finished above 9th.\nThe winning package also produced the winning chart "
         f"(Round {int(sc.loc[sc['rank'] == 1, 'round'].iloc[0])}).", fontsize=11.5,
         color=MUTED, va="top")
fig.text(0.02, 0.02, "Source: results/scoring_v2_checklist/package_summary.csv and scores.csv "
         "- 17-item checklist plus an objective code-length score.", fontsize=8.5, color=MUTED)
fig.subplots_adjust(left=0.15, right=0.98, top=0.78, bottom=0.14)
fig.savefig(Path(__file__).with_suffix(".png"), facecolor="white")
