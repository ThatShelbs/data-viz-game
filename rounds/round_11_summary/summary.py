"""Round 11 - Competition summary: one line chart for the overall score and one per criterion,
with the winning round highlighted throughout.

Not a competing round: it reads the official v2 scores (results/scoring_v2_checklist/scores.csv),
so run_all.py runs it after scoring. The script is named summary.py, not round_11_*.py, so the
code-metrics and scoring globs (round_*/round_*.py) leave it out.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.gridspec import GridSpec
from viz_common import FONT_LIST, GRID, INK, MUTED, ROOT

plt.rcParams.update({"font.family": FONT_LIST, "text.color": INK, "text.parse_math": False})
s = (pd.read_csv(ROOT / "results" / "scoring_v2_checklist" / "scores.csv")
     .sort_values("round").set_index("round"))
WEIGHTS = {"business": 0.30, "clarity": 0.25, "craft": 0.20, "creativity": 0.15, "code": 0.10}
win = int(s["weighted"].idxmax())
second, third = s["weighted"].drop(win).nlargest(2).index
w = s.loc[win]
ACCENT = "#21918c"          # Viridis mid-teal: the winner, everywhere
LINE = "#b4b4c0"            # the field
PKG = {"plotly express": "Plotly Express"}
pkg = lambda r: PKG.get(s.loc[r, "package"], s.loc[r, "package"].title())
rounds = s.index.to_numpy()


def style(ax, ymin, ymax, yticks):
    ax.axvspan(win - 0.42, win + 0.42, color=ACCENT, alpha=0.08, lw=0, zorder=0)
    ax.set_xlim(0.4, 10.6)
    ax.set_ylim(ymin, ymax)
    ax.set_yticks(yticks)
    ax.grid(axis="y", color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=MUTED, labelsize=9.5)
    for sp in ax.spines.values():
        sp.set_visible(False)


def plot_series(ax, y, size):
    ax.plot(rounds, y, color=LINE, lw=2, zorder=2, solid_capstyle="round")
    others = rounds != win
    ax.scatter(rounds[others], y[others], s=size, color="white", edgecolor=LINE, lw=1.8, zorder=3)
    ax.scatter([win], [y[win == rounds][0]], s=size * 2.2, color=ACCENT, edgecolor="white",
               lw=2, zorder=4)


fig = plt.figure(figsize=(16, 10.2), dpi=200)
gs = GridSpec(2, 5, figure=fig, height_ratios=[1.55, 1], hspace=0.62, wspace=0.16,
              left=0.045, right=0.985, top=0.83, bottom=0.075)

# --- Hero: overall weighted score -------------------------------------------------------
ax = fig.add_subplot(gs[0, :])
y = s["weighted"].to_numpy()
style(ax, 5.5, 8.4, [5.5, 6.0, 6.5, 7.0, 7.5, 8.0])
plot_series(ax, y, 70)
ax.set_xticks(rounds, [f"R{r}\n{pkg(r)}" for r in rounds], fontsize=10, color=INK)
ax.tick_params(axis="x", pad=6)
for r in rounds:                                       # labels: winner bold, podium plain
    if r in (win, second, third):
        is_win = r == win
        ax.text(r, s.loc[r, "weighted"] + (0.12 if is_win else 0.11), f"{s.loc[r, 'weighted']:.2f}",
                ha="center", va="bottom", fontsize=15 if is_win else 10.5,
                fontweight="bold" if is_win else "normal", color=INK if is_win else MUTED)
# Winner callout stacked straight above its value: no leader line to cross other labels.
ax.text(win, w.weighted + 0.62, "WINNER", ha="center", va="bottom", fontsize=11,
        fontweight="bold", color=ACCENT)
ax.text(win, w.weighted + 0.34, f"{pkg(win)} annotated heatmap\nfirst in {w.p_win:.0%} of "
        "20,000 re-scorings", ha="center", va="bottom", fontsize=9.5, color=ACCENT,
        linespacing=1.35)
low = int(s["weighted"].idxmin())
ax.text(low, s.loc[low, "weighted"] - 0.12, f"{s.loc[low, 'weighted']:.2f}", ha="center",
        va="top", fontsize=10.5, color=MUTED)
ax.text(0, 1.04, "Overall weighted score (0-10)", transform=ax.transAxes, fontsize=12.5,
        fontweight="bold", color=INK)

# --- Small multiples: one line chart per criterion --------------------------------------
for i, (crit, wt) in enumerate(WEIGHTS.items()):
    ax = fig.add_subplot(gs[1, i], sharey=None)
    y = s[crit].to_numpy()
    style(ax, 0, 11.5, [0, 5, 10])
    plot_series(ax, y, 26)
    ax.set_xticks(rounds, [str(r) for r in rounds], fontsize=8.5)
    if i:
        ax.set_yticklabels([])
    rank = int((s[crit] > s.loc[win, crit]).sum()) + 1
    tied = int((s[crit] == s.loc[win, crit]).sum()) > 1
    place = {1: "1st", 2: "2nd", 3: "3rd"}.get(rank, f"{rank}th")
    if rank == len(s):
        place = "last"
    below = s.loc[win, crit] < 3                         # keep the label off the line
    ax.text(win, s.loc[win, crit] + (-0.9 if below else 0.75), f"{s.loc[win, crit]:.1f}",
            ha="center", va="top" if below else "bottom",
            fontsize=9.5, fontweight="bold", color=INK)
    ax.text(0, 1.20, crit.capitalize(), transform=ax.transAxes, fontsize=12, fontweight="bold",
            color=INK)
    ax.text(0, 1.07, f"{wt:.0%} weight  ·  R{win} {'tied ' if tied else ''}{place}",
            transform=ax.transAxes, fontsize=9.5, color=MUTED)

margin = w.weighted - s.loc[second, "weighted"]
fig.text(0.045, 0.955, f"Round {win}'s {pkg(win)} heatmap wins the competition - by just "
         f"{margin:.2f} points", fontsize=21, fontweight="bold", color=INK)
fig.text(0.045, 0.912,
         f"Weighted v2 checklist score for each of the 10 rounds; Round {win} is highlighted in "
         f"every panel. Flawless craft ({w.craft:.0f}/10), strong clarity ({w.clarity:.0f}) and the "
         f"second-shortest code carry it past\nRound {second} ({s.loc[second, 'weighted']:.2f}) "
         f"and Round {third} ({s.loc[third, 'weighted']:.2f}) despite the lowest creativity score "
         f"of the field ({w.creativity:.1f}). It is the most likely winner, not a runaway one.",
         fontsize=11.5, color=MUTED, va="top")
fig.text(0.045, 0.018, "Source: results/scoring_v2_checklist/scores.csv - 17-item checklist "
         "(business, clarity, craft, creativity) plus an objective code-length score. "
         "Win probability from 20,000 re-scorings with perturbed weights and item scores.",
         fontsize=8.5, color=MUTED)
fig.savefig(Path(__file__).with_suffix(".png"), facecolor="white")
