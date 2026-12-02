"""
Final evaluation: applies the competition rubric to all 10 rounds.

The 1-10 criterion scores are reviewer judgements (rationale in results/RESULTS.md);
this script only makes the weighting, ranking and package comparison reproducible.

Output: results/scoring_v1_holistic/*.csv  (SUPERSEDED by score_rounds_v2.py)
Run:    uv run python analysis/score_rounds_v1.py   (after analysis/code_metrics.py)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = {"business": 0.30, "clarity": 0.25, "craft": 0.20, "creativity": 0.15, "code": 0.10}

# round: (chart type, business, clarity, craft, creativity, code)
SCORES = {
    1: ("Risk-return bubble map", 8, 8, 8, 5, 9),
    2: ("Small-multiple log-log scatter (illusion zone)", 9, 8, 8, 7, 6),
    3: ("Ridgeline density + stat table", 7, 7, 7, 7, 6),
    4: ("Annotated heatmap", 9, 9, 9, 5, 8),
    5: ("Highlighted small-multiple logistic curves", 8, 7, 7, 8, 7),
    6: ("Cumulative profit 'whale' curves", 8, 7, 8, 9, 7),
    7: ("Robustness slopegraph", 8, 8, 8, 7, 6),
    8: ("Parallel-coordinates profiles", 9, 7, 7, 8, 6),
    9: ("Capital treemap", 9, 8, 7, 6, 8),
    10: ("Small-multiple horizontal waterfalls", 9, 9, 8, 7, 7),
}

s = pd.DataFrame.from_dict(SCORES, orient="index",
                           columns=["chart_type", *WEIGHTS]).rename_axis("round").reset_index()
s["weighted"] = sum(s[k] * w for k, w in WEIGHTS.items()).round(2)
m = pd.read_csv(ROOT / "results" / "code_metrics.csv")[["round", "package", "code_lines", "characters"]]
s = s.merge(m, on="round")
s["score_per_10_lines"] = (s["weighted"] / s["code_lines"] * 10).round(3)
# Rank: weighted score, ties broken by business relevance, then clarity, then creativity
s = s.sort_values(["weighted", "business", "clarity", "creativity"], ascending=False)
s["rank"] = range(1, len(s) + 1)
s = s[["rank", "round", "package", "chart_type", *WEIGHTS, "weighted", "code_lines",
       "characters", "score_per_10_lines"]]
s.to_csv(ROOT / "results" / "scoring_v1_holistic" / "scores.csv", index=False)

pkg = (s.groupby("package").agg(rounds=("round", lambda r: ", ".join(map(str, sorted(r)))),
                                avg_weighted=("weighted", "mean"),
                                avg_code_lines=("code_lines", "mean"),
                                **{f"avg_{k}": (k, "mean") for k in WEIGHTS})
         .sort_values("avg_weighted", ascending=False).round(2))
pkg.to_csv(ROOT / "results" / "scoring_v1_holistic" / "package_summary.csv")

halves = s.assign(half=lambda d: d["round"].map(lambda r: "Rounds 1-5" if r <= 5 else "Rounds 6-10"))
trend = halves.groupby("half")[[*WEIGHTS, "weighted", "code_lines"]].mean().round(2)
trend.to_csv(ROOT / "results" / "scoring_v1_holistic" / "trend_by_half.csv")

print(s.to_string(index=False), "\n")
print(pkg.to_string(), "\n")
print(trend.to_string())
