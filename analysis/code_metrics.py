"""
Line and character counts for each round's visualization script.

Shared code (src/prepare_data.py, src/viz_common.py) is excluded by construction:
only the per-round script is measured. Two line counts are reported:
  total_lines - every physical line in the file
  code_lines  - excluding blank lines, comment-only lines and the module docstring
characters counts every character of the file (UTF-8 text, newlines included).

Output: results/code_metrics.csv
Run:    uv run python analysis/code_metrics.py
"""
import ast
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rows = []
for script in sorted((ROOT / "rounds").glob("round_*/round_*.py")):
    text = script.read_text(encoding="utf-8")
    lines = text.splitlines()
    doc = ast.parse(text).body[0]
    doc_lines = set(range(doc.lineno, doc.end_lineno + 1)) if isinstance(doc, ast.Expr) else set()
    code = [l for i, l in enumerate(lines, 1)
            if l.strip() and not l.strip().startswith("#") and i not in doc_lines]
    rnd, pkg = script.parent.name.split("_", 2)[1:]
    rows.append({"round": int(rnd), "package": pkg.replace("_", " "),
                 "script": script.relative_to(ROOT).as_posix(), "total_lines": len(lines),
                 "code_lines": len(code), "characters": len(text)})
out = pd.DataFrame(rows)
out.to_csv(ROOT / "results" / "code_metrics.csv", index=False)
print(out.to_string(index=False))
