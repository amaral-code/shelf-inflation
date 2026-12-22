"""Runs the study and writes results/."""

import json

from analysis import elasticity, inflation
from analysis.data import END, ROOT, national, warehouse

RESULTS = ROOT / "results"


def rounded(value, digits: int = 3):
    if isinstance(value, dict):
        return {k: rounded(v, digits) for k, v in value.items()}
    return round(value, digits) if isinstance(value, float) else value


def main() -> None:
    con = warehouse()
    index = inflation.index_table(con)
    general = inflation.accumulated(index, 36)["0"]
    study = elasticity.study(con, national(con))
    market = study["Supermarkets"]
    numbers = {
        "last_month": END,
        "ipca_12_months": float(inflation.accumulated(index, 12)["0"]),
        "ipca_36_months": float(general),
        "food_at_home_36_months": float(inflation.accumulated(index, 36)["11"]),
        "elasticity": study,
        "supermarket_ceiling_for_1pct_volume": elasticity.ceiling(market["panel"]["elasticity"]),
        "supermarket_ceiling_worst_case": elasticity.ceiling(market["panel"]["low"]),
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "numbers.json").write_text(json.dumps(rounded(numbers), indent=2) + "\n", encoding="utf-8", newline="\n")
    tables = {
        "categories": inflation.gap(index, inflation.CATEGORIES), "products": inflation.gap(index, inflation.PRODUCTS), "season": inflation.season_table(index),
        "history": inflation.history(index, inflation.CATEGORIES).reset_index(),
    }
    for name, table in tables.items():
        table.round({c: 3 for c in table.select_dtypes("number")}).to_csv(RESULTS / f"{name}.csv", index=False, lineterminator="\n", date_format="%Y-%m")
    print(f"results written up to {END}")


if __name__ == "__main__":
    main()
