"""Checks fresh IBGE data against the committed results. IBGE revises retail sales, so small changes are expected."""

import json
import subprocess
from pathlib import Path

old = json.loads(subprocess.run(["git", "show", "HEAD:results/numbers.json"], capture_output=True, text=True, check=True).stdout)
new = json.loads(Path("results/numbers.json").read_text(encoding="utf-8"))
problems = [k for k in ("ipca_36_months", "food_at_home_36_months") if abs(old[k] - new[k]) > 0.01]  # the IPCA is never revised
for segment, e in old["elasticity"].items():
    drift = new["elasticity"][segment]["panel"]["elasticity"] - e["panel"]["elasticity"]
    print(f"{segment}: elasticity {e['panel']['elasticity']} -> {new['elasticity'][segment]['panel']['elasticity']}")
    if abs(drift) > 0.1:
        problems.append(segment)
if problems:
    raise SystemExit("moved more than a revision explains: " + ", ".join(problems))
