"""Turns results/ into dashboard/data.json, the only file the web page reads."""

import json

import pandas as pd

from analysis.data import ROOT

RESULTS = ROOT / "results"
OUT = ROOT / "dashboard" / "data.json"
PP = {"d": 1, "suf": " pp"}
PCT = {"d": 1, "suf": "%"}
LINES = ["Meat", "Coffee and drinks", "Milk and dairy", "Personal care", "Cleaning products", "Processed meat"]


def bars(table: pd.DataFrame) -> dict:
    return {"rows": [{"label": r.name_, "v": [r.gap], "note": f"price change {r.change:.1f}%"} for r in table.rename(columns={"name": "name_"}).itertuples()]}


def simulator(e: dict, inflation: float) -> dict:
    """Volume = elasticity x (increase - inflation). The slider is the increase, so inflation goes in the constant."""
    p = e["panel"]
    return {"slider": {"label": "Price increase over 12 months", "min": 0, "max": 20, "step": 0.5, "value": 8, "format": PCT},
            "outputs": [{"label": f"Change in volume (elasticity {p['elasticity']:.2f})", "a": -p["elasticity"] * inflation, "b": p["elasticity"], "format": PCT},
                        {"label": f"Bad end of the interval ({p['low']:.2f})", "a": -p["low"] * inflation, "b": p["low"], "format": PCT}]}


def build() -> dict:
    n = json.loads((RESULTS / "numbers.json").read_text(encoding="utf-8"))
    categories, products, season, history = (pd.read_csv(RESULTS / f"{t}.csv") for t in ("categories", "products", "season", "history"))
    study, first, last = n["elasticity"], products.iloc[0], products.iloc[-1]
    market = study["Supermarkets"]
    segments = sorted(study, key=lambda s: study[s]["panel"]["elasticity"])
    return {
        "title": "Shelf inflation: which prices ran ahead, and what the next increase costs",
        "question": "How far can a food or personal care brand raise prices in 2027? The pricing manager decides the increase by category; the metric is volume sold.",
        "answer": f"Hold {first['name'].lower()} and chocolate, which are more than 35 points above inflation. There is room in {last['name'].lower()}, sausage and pasta, which fell behind. "
                  f"As a rule, each point above inflation costs the category between {-market['national']['elasticity']:.1f}% and {-market['panel']['elasticity']:.1f}% of its volume.",
        "kpis": [
            {"label": "Inflation in 36 months (IPCA)", "value": f"{n['ipca_36_months']:.1f}%", "note": f"to {n['last_month']}"},
            {"label": "Food at home, same period", "value": f"{n['food_at_home_36_months']:.1f}%", "note": f"{n['food_at_home_36_months'] - n['ipca_36_months']:.1f} points above"},
            {"label": f"Most ahead: {first['name'].lower()}", "value": f"+{first.gap:.0f} pp", "note": f"price up {first.change:.0f}%"},
            {"label": f"Most behind: {last['name'].lower()}", "value": f"{last.gap:.0f} pp", "note": f"price change {last.change:.0f}%"},
        ],
        "filters": [{"key": "segment", "label": "Segment in the simulator", "options": list(study), "value": "Supermarkets"}],
        "charts": [
            {"title": "Packaged goods against inflation", "subtitle": "36 months, percentage points above or below the IPCA", "type": "bar", "diverging": True, "format": PP, "data": bars(products)},
            {"title": "All shelf categories", "subtitle": "36 months, percentage points above or below the IPCA", "type": "bar", "diverging": True, "format": PP, "data": bars(categories)},
            {"title": "Relative price since the end of 2019", "subtitle": "Price divided by the general index, December 2019 = 100", "type": "line", "wide": True, "zero": False, "format": {"d": 1},
             "data": {"x": history.month.tolist(), "series": [{"name": c, "y": history[c].round(2).tolist()} for c in LINES], "ref": {"y": 100, "label": "same as inflation"}}},
            {"title": "Try an increase", "subtitle": f"Expected change in volume of the whole segment if inflation stays at {n['ipca_12_months']:.1f}% a year", "type": "calc", "by": "segment",
             "data": {s: simulator(study[s], n["ipca_12_months"]) for s in study},
             "note": "This is for a whole segment raising prices together. A single brand loses more, because the customer can switch to the one beside it."},
            {"title": "Volume lost when a segment gets 1% dearer than inflation", "subtitle": "11 states, 12-month changes, lockdown period left out, 95% interval", "type": "bar", "diverging": True, "format": {"d": 2, "suf": "%"},
             "data": {"rows": [{"label": s, "v": [study[s]["panel"]["elasticity"]], "lo": study[s]["panel"]["low"], "hi": study[s]["panel"]["high"], "note": f"national series: {study[s]['national']['elasticity']:.2f}"} for s in segments]}},
            {"title": "The season is large in fresh food and almost nothing in packaged goods", "subtitle": "Swing between the cheapest and the dearest month", "type": "table", "wide": True,
             "data": {"cols": ["Category", "Swing", "Dearest", "Cheapest", "Held up in 3 new years"], "rows": [[r.name_, r.swing, r.peak, r.trough, "yes" if r.out_of_sample_r >= 0.3 else "no"] for r in season.rename(columns={"name": "name_"}).itertuples()], "formats": [{}, PCT]}},
        ],
        "source": "IBGE: consumer prices (IPCA), retail sales (PMC) and labour income (PNAD), through the SIDRA API.",
        "repo": "https://github.com/amaral-code/shelf-inflation",
    }


def main() -> None:
    OUT.write_text(json.dumps(build(), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print("dashboard/data.json written")


if __name__ == "__main__":
    main()
