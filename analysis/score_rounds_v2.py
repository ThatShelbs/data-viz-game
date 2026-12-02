"""
Final evaluation v2: evidence-based checklist scoring with robustness and bias checks.

Why v2: the v1 holistic 1-10 scores (analysis/score_rounds_v1.py) produced a tie at the top
(8.30 vs 8.30) that was settled only by a tie-break, every round got the same craft score
of 8, and the code score was a judgement call. v2 replaces the judgement where it can and
makes the remaining judgement granular, explicit and stress-tested.

Method (declared before scoring):
  1. Business, clarity, craft and creativity are each split into 3-5 checklist items with
     written 0/1/2 anchors (ITEMS). Every deduction carries an evidence note (EVIDENCE).
     Criterion score = points earned / points possible x 10.
  2. Code simplicity is computed, not judged: 10 - 5 x mean(min-max(code_lines),
     min-max(characters)) over the 10 round scripts. Shortest = 10, longest = 5.
  3. Weighted total uses the competition weights (30/25/20/15/10).
  4. Winner = highest weighted total. If the top two are within 0.01, the round with the
     higher Monte Carlo win probability (step 5) wins. No other tie-break is used.
  5. Robustness: 20,000 draws that jitter the weights (Dirichlet, concentration 100) and
     simulate a second judge disagreeing with each checklist item (+/-1 with 10% chance
     each, clipped to 0-2). Reports win probability, mean rank and 90% rank interval.
  6. Bias audit: Spearman correlation of score with round order (recency bias), leave-one-
     criterion-out winners, an equal-weights winner, and v1 -> v2 rank changes.

Output: results/scoring_v2_checklist/*.csv
Run:    uv run python analysis/score_rounds_v2.py   (after analysis/code_metrics.py)
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "scoring_v2_checklist"
WEIGHTS = {"business": 0.30, "clarity": 0.25, "craft": 0.20, "creativity": 0.15, "code": 0.10}

# Checklist: id -> (criterion, question, anchors for 2 / 1 / 0)
ITEMS = {
    "B1": ("business", "Covers the brief's three dimensions (return, risk, reception)",
           "all three", "one or two", "tangential"),
    "B2": ("business", "Separates gross revenue-to-budget ratio from actual profit",
           "central and explicit", "mentioned", "absent"),
    "B3": ("business", "Points to a concrete production or capital decision",
           "a specific decision (what / how much to fund)", "general direction", "none"),
    "B4": ("business", "Headline finding is quantified in title or subtitle",
           "specific number", "qualitative", "none"),
    "B5": ("business", "Shows analytical rigor (sample size, uncertainty, robustness)",
           "explicit on the chart", "partial", "none"),
    "C1": ("clarity", "Readable by an executive without statistical training",
           "yes", "needs some explanation", "needs statistical literacy"),
    "C2": ("clarity", "Direct labelling; no legend lookup needed",
           "fully direct", "partly", "legend-dependent"),
    "C3": ("clarity", "Key comparison uses an accurate encoding (Cleveland-McGill)",
           "position / length", "colour or area with printed values", "area / density only"),
    "C4": ("clarity", "Free of overlap, occlusion and clutter",
           "clean", "minor issues", "major issues"),
    "C5": ("clarity", "Title states the takeaway", "assertive headline", "descriptive", "none"),
    "K1": ("craft", "Consistent house style (Viridis, typography, genre colours)",
           "consistent", "partly", "inconsistent"),
    "K2": ("craft", "No rendering defects (clipping, artefacts, unreadable text)",
           "none", "minor", "visible defects"),
    "K3": ("craft", "Minimal non-data ink (grid, axes, borders)", "minimal", "some excess", "heavy"),
    "K4": ("craft", "Annotations placed precisely and add meaning",
           "precise and useful", "adequate", "missing or misplaced"),
    "R1": ("creativity", "Rarity of chart form for a business audience",
           "bespoke construction", "editorial / analyst form", "standard business chart"),
    "R2": ("creativity", "Novel analytical framing (new metric or lens)",
           "new lens", "some novelty", "conventional"),
    "R3": ("creativity", "Reveals a non-obvious pattern", "surprising", "somewhat", "expected"),
}
ORDER = list(ITEMS)

#        B1 B2 B3 B4 B5  C1 C2 C3 C4 C5  K1 K2 K3 K4  R1 R2 R3
SCORES = {
    1:  [2, 0, 1, 1, 1,  2, 2, 2, 2, 2,  2, 2, 2, 2,  0, 1, 1],
    2:  [1, 2, 1, 2, 1,  1, 1, 2, 1, 2,  2, 2, 2, 2,  0, 2, 2],
    3:  [1, 0, 1, 2, 1,  0, 2, 1, 1, 2,  2, 1, 2, 1,  1, 1, 1],
    4:  [2, 0, 1, 2, 2,  2, 2, 1, 2, 2,  2, 2, 2, 2,  0, 0, 1],
    5:  [1, 0, 2, 2, 2,  0, 2, 2, 1, 2,  2, 1, 2, 1,  2, 2, 2],
    6:  [1, 0, 1, 2, 0,  1, 2, 2, 1, 2,  2, 2, 2, 2,  2, 2, 2],
    7:  [1, 0, 1, 2, 2,  2, 2, 2, 1, 2,  2, 1, 2, 2,  1, 2, 1],
    8:  [2, 0, 2, 1, 0,  0, 1, 1, 1, 2,  2, 1, 2, 1,  1, 1, 2],
    9:  [1, 0, 2, 2, 0,  2, 2, 1, 1, 2,  2, 1, 2, 2,  0, 1, 2],
    10: [1, 2, 1, 2, 0,  2, 2, 2, 1, 2,  2, 2, 2, 1,  0, 2, 1],
}

# Evidence for every item scored below 2 (what was seen in the rendered chart)
EVIDENCE = {
    1: {"B2": "profit-based ROI only; never contrasts it with the gross ratio",
        "B3": "shows which genres are near break-even, not what to fund",
        "B4": "title is qualitative; numbers only in labels", "B5": "n shown, no uncertainty",
        "R1": "bubble scatter", "R2": "pooled ROI vs loss probability, modest twist",
        "R3": "'all genres lose theatrically' is expected industry economics"},
    2: {"B1": "return outcome only; no reception", "B3": "warns against the ratio, no decision",
        "B5": "every film shown, but no n or uncertainty per panel",
        "C1": "log-log axes", "C2": "outcome colours need the key panel",
        "C4": "1,968 overplotted dots", "R1": "faceted scatter"},
    3: {"B1": "return and risk, no reception", "B2": "absent", "B3": "general ('cheap breakouts')",
        "B5": "distribution shown, no n", "C1": "log cost-recovery density",
        "C3": "densities compared by shape; values only in side table",
        "C4": "ridges overlap by design", "K2": "artificial bump from clipping at -97%",
        "K4": "median markers sit on the baseline, off the curves",
        "R1": "ridgeline", "R2": "log cost-recovery scale", "R3": "capped Action upside"},
    4: {"B2": "absent", "B3": "ratings are an outcome, not a controllable input",
        "C3": "colour, with printed values", "R1": "heatmap", "R2": "standard banding",
        "R3": "quality helps profit is expected; Horror floor is the surprise"},
    5: {"B1": "return and risk vs budget, no reception", "B2": "absent",
        "C1": "logistic fits, log x-axis, confidence bands", "C4": "grey ghost lines clutter panels",
        "K2": "seven narrow panels; label collides with ghost lines",
        "K4": "'all-film average' label crosses lines"},
    6: {"B1": "return and concentration, no reception", "B2": "absent",
        "B3": "'control flops' is strategic, not a funding decision", "B5": "no n or uncertainty",
        "C1": "unfamiliar construction needs reading", "C4": "Action/Comedy/Thriller labels crowd"},
    7: {"B1": "median ROI only", "B2": "absent", "B3": "raises confidence, no new decision",
        "C4": "right-hand labels tight", "K2": "callout text crosses a gridline",
        "R1": "slopegraph", "R3": "a stable ranking is reassuring, not surprising"},
    8: {"B2": "absent", "B4": "title is qualitative", "B5": "min-max scaling hides magnitudes",
        "C1": "parallel coordinates", "C2": "right-edge labels drift from their points",
        "C3": "min-max scaling exaggerates tiny gaps", "C4": "faded lines hard to trace",
        "K2": "labels detached from line ends", "K4": "annotation overlaps lines",
        "R1": "parallel coordinates", "R2": "grouped return/risk/reception axes"},
    9: {"B1": "capital and return, no reception or risk", "B2": "absent",
        "B5": "n only on hover", "C3": "area and colour, with printed values",
        "C4": "small cells unreadable", "K2": "tiny cell text; whitespace above plot",
        "R1": "treemap", "R2": "capital-weighted view is standard"},
    10: {"B1": "return only", "B3": "explains the break-even hurdle, not what to fund",
         "B5": "pooled per-dollar figures, no n or spread", "C4": "about 40 small numbers",
         "K4": "all four deductions share one grey", "R1": "waterfall",
         "R3": "exhibitor and marketing cuts are well known in the industry"},
}


def criterion_scores(points: pd.DataFrame) -> pd.DataFrame:
    out = {}
    for crit in ["business", "clarity", "craft", "creativity"]:
        cols = [k for k in ORDER if ITEMS[k][0] == crit]
        out[crit] = points[cols].sum(axis=1) / (2 * len(cols)) * 10
    return pd.DataFrame(out)


def weighted(crit: pd.DataFrame, w: dict) -> pd.Series:
    return sum(crit[k] * v for k, v in w.items())


OUT.mkdir(parents=True, exist_ok=True)
pts = pd.DataFrame.from_dict(SCORES, orient="index", columns=ORDER).rename_axis("round")
metrics = pd.read_csv(ROOT / "results" / "code_metrics.csv").set_index("round")
mm = lambda s: (s - s.min()) / (s.max() - s.min())  # noqa: E731
code = 10 - 5 * (mm(metrics["code_lines"]) + mm(metrics["characters"])) / 2

crit = criterion_scores(pts)
crit["code"] = code
crit["weighted"] = weighted(crit, WEIGHTS)

# --- Monte Carlo robustness -------------------------------------------------------------
rng = np.random.default_rng(42)
N = 20_000
w_draws = rng.dirichlet(np.array(list(WEIGHTS.values())) * 100, size=N)
ranks = np.zeros((N, len(pts)), dtype=int)
base = pts.to_numpy()
for i in range(N):
    noise = rng.choice([-1, 0, 1], size=base.shape, p=[0.1, 0.8, 0.1])
    c = criterion_scores(pd.DataFrame(np.clip(base + noise, 0, 2), index=pts.index, columns=ORDER))
    c["code"] = code
    total = weighted(c, dict(zip(WEIGHTS, w_draws[i])))
    ranks[i] = total.rank(ascending=False, method="first").to_numpy()
crit["p_win"] = (ranks == 1).mean(axis=0)
crit["mean_rank"] = ranks.mean(axis=0)
crit["rank_p05"] = np.percentile(ranks, 5, axis=0)
crit["rank_p95"] = np.percentile(ranks, 95, axis=0)

# --- Winner rule (declared in the docstring) --------------------------------------------
crit = crit.sort_values(["weighted", "p_win"], ascending=False)
top2 = crit.head(2)
decided_by = ("weighted score" if top2["weighted"].iloc[0] - top2["weighted"].iloc[1] > 0.01
              else "Monte Carlo win probability (top two within 0.01)")
if decided_by != "weighted score":
    crit = crit.sort_values(["p_win", "weighted"], ascending=False)
crit.insert(0, "rank", range(1, len(crit) + 1))
crit = crit.join(metrics[["package", "code_lines", "characters"]])
crit["score_per_10_lines"] = crit["weighted"] / crit["code_lines"] * 10
crit = crit.round(3)
crit.reset_index().to_csv(OUT / "scores.csv", index=False)

# --- Item-level evidence table ----------------------------------------------------------
rows = [{"round": r, "item": k, "criterion": ITEMS[k][0], "question": ITEMS[k][1],
         "score": SCORES[r][j], "evidence": EVIDENCE[r].get(k, "meets the 2-point anchor")}
        for r in SCORES for j, k in enumerate(ORDER)]
pd.DataFrame(rows).to_csv(OUT / "item_scores.csv", index=False)
pd.DataFrame([{"item": k, "criterion": v[0], "question": v[1], "2": v[2], "1": v[3], "0": v[4]}
              for k, v in ITEMS.items()]).to_csv(OUT / "rubric.csv", index=False)

# --- Bias audit and sensitivity ---------------------------------------------------------
c0 = criterion_scores(pts).assign(code=code)
scen = {"Competition weights": WEIGHTS,
        "Equal weights": {k: 0.2 for k in WEIGHTS}}
for drop in WEIGHTS:
    rest = {k: v for k, v in WEIGHTS.items() if k != drop}
    scen[f"Without {drop}"] = {k: v / sum(rest.values()) for k, v in rest.items()}
sens = pd.DataFrame([{"scenario": n, "winner_round": weighted(c0, w).idxmax(),
                      "winner_score": round(weighted(c0, w).max(), 3),
                      "runner_up_round": weighted(c0, w).nlargest(2).index[1]}
                     for n, w in scen.items()])
sens.to_csv(OUT / "sensitivity.csv", index=False)

v1 = pd.read_csv(ROOT / "results" / "scoring_v1_holistic" / "scores.csv").set_index("round")
order = crit.sort_index()
audit = pd.DataFrame({
    "check": ["Spearman(round number, v1 score)", "Spearman(round number, v2 score)",
              "Mean v2 score, rounds 1-5", "Mean v2 score, rounds 6-10",
              "Spearman(v1 rank, v2 rank)"],
    "value": [spearmanr(v1.sort_index().index, v1.sort_index()["weighted"])[0],
              spearmanr(order.index, order["weighted"])[0],
              order.loc[1:5, "weighted"].mean(), order.loc[6:10, "weighted"].mean(),
              spearmanr(v1.sort_index()["rank"], order["rank"])[0]],
}).round(3)
audit.to_csv(OUT / "bias_audit.csv", index=False)

pkg = (crit.groupby("package").agg(rounds=("rank", "size"), avg_weighted=("weighted", "mean"),
                                   best_rank=("rank", "min"), avg_code_lines=("code_lines", "mean"))
       .sort_values("avg_weighted", ascending=False).round(3))
pkg.to_csv(OUT / "package_summary.csv")
creative = crit.sort_values(["creativity", "weighted"], ascending=False).index[0]
efficient = crit["score_per_10_lines"].idxmax()

pd.set_option("display.width", 200)
print(crit.to_string(), "\n\nDecided by:", decided_by)
print(f"Most creative: round {creative}; most efficient: round {efficient}\n")
print(sens.to_string(index=False), "\n")
print(audit.to_string(index=False), "\n")
print(pkg.to_string())
