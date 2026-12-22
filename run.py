"""One command for the whole project: python run.py

Downloads the series from IBGE, runs the analysis and writes the dashboard.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = [sys.executable, "-X", "utf8"]
STEPS = [
    ("download", [*PYTHON, "-m", "extract.sidra"], ROOT),
    ("analysis", [*PYTHON, "-m", "analysis.run"], ROOT),
    ("dashboard", [*PYTHON, "-m", "dashboard.build"], ROOT),
]

if __name__ == "__main__":
    for name, command, folder in STEPS:
        print(f"== {name}", flush=True)
        subprocess.run(command, cwd=folder, check=True)
