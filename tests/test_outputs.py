"""What is published must be what was calculated."""

import json
from pathlib import Path

import pandas as pd
import pytest

from dashboard.build import build

ROOT = Path(__file__).resolve().parents[1]
N = json.loads((ROOT / "results/numbers.json").read_text(encoding="utf-8"))
PRODUCTS = pd.read_csv(ROOT / "results/products.csv").set_index("name").gap
README = (ROOT / "README.md").read_text(encoding="utf-8")
S = N["elasticity"]["Supermarkets"]


def test_dashboard_file_is_current():
    assert json.loads((ROOT / "dashboard/data.json").read_text(encoding="utf-8")) == json.loads(json.dumps(build()))


@pytest.mark.parametrize("text", [
    f"{N['ipca_36_months']:.1f}%", f"{N['food_at_home_36_months']:.1f}%", f"{PRODUCTS['Ground coffee']:.0f} points", f"{PRODUCTS['Chocolate bars']:.0f}", f"{-PRODUCTS['Laundry powder']:.0f}",
    f"{S['panel']['elasticity']:.2f}", f"{S['panel']['low']:.2f}", f"{S['national']['elasticity']:.2f}", f"{N['supermarket_ceiling_for_1pct_volume']:.1f}", f"{1 / -S['national']['elasticity']:.1f}",
    *[f"{v['panel']['elasticity']:.2f}" for v in N["elasticity"].values()],
])
def test_readme_numbers_come_from_the_results(text):
    assert text.replace("-", "−") in README or text in README


def test_simulator_gives_zero_when_the_increase_equals_inflation():
    calc = next(c for c in build()["charts"] if c["type"] == "calc")
    for d in calc["data"].values():
        for o in d["outputs"]:
            assert o["a"] + o["b"] * N["ipca_12_months"] == pytest.approx(0, abs=1e-9)
