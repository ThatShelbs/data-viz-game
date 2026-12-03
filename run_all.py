"""
Reproduce the whole project from the raw data:
  1. shared data preparation          (src/prepare_data.py)
  2. data-gap sensitivity analysis    (analysis/sensitivity_intl_gross.py, needed by Round 7)
  3. all 10 rounds, in order          (rounds/round_XX_*/round_XX_*.py)
  4. code metrics and final scoring   (analysis/code_metrics.py, score_rounds_v1.py [superseded],
                                       score_rounds_v2.py [official])
  5. the Round 11 summary charts       (rounds/round_11_summary/summary.py and package_scores.py,
                                       read the v2 scores)

Run:  uv run python run_all.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
steps = [ROOT / "src" / "prepare_data.py", ROOT / "analysis" / "sensitivity_intl_gross.py",
         *sorted((ROOT / "rounds").glob("round_*/round_*.py")),
         ROOT / "analysis" / "code_metrics.py", ROOT / "analysis" / "score_rounds_v1.py",
         ROOT / "analysis" / "score_rounds_v2.py",
         ROOT / "rounds" / "round_11_summary" / "summary.py",
         ROOT / "rounds" / "round_11_summary" / "package_scores.py"]
for step in steps:
    print(f"-> {step.relative_to(ROOT)}", flush=True)
    subprocess.run([sys.executable, str(step)], check=True, cwd=ROOT,
                   stdout=subprocess.DEVNULL)
print("Done. Images are in rounds/, tables and write-up in results/.")
