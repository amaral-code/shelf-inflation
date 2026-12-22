"""Loads the raw JSON into DuckDB and runs the SQL files in order."""

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from analysis.names import SEGMENTS

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
END = "2026-11"  # last IPCA month used; later months are ignored so the numbers can be reproduced


def raw(pattern: str) -> pd.DataFrame:
    rows = [row for file in sorted(RAW.glob(pattern)) for row in json.loads(file.read_text(encoding="utf-8"))[1:]]
    if not rows:
        raise FileNotFoundError(f"no data for {pattern}; run python -m extract.sidra")
    df = pd.DataFrame(rows)
    return df[df.D3C <= END.replace("-", "")]


def warehouse() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.register("raw_ipca_br", raw("ipca_br_*.json"))
    con.register("raw_ipca_local", pd.concat([raw("ipca_metro_*.json"), raw("ipca_city_*.json")]))
    con.register("raw_pmc", raw("pmc_uf.json"))
    con.register("segments", pd.DataFrame([(k, *v) for k, v in SEGMENTS.items()], columns=["segment", "activity", "category"]))
    for file in sorted((ROOT / "sql").glob("*.sql")):
        con.execute(file.read_text(encoding="utf-8"))
    return con


def national(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Monthly national series: volume by segment, relative price and real wage bill, 12-month log changes."""
    pmc = raw("pmc_br.json").query("D4C == '56734'").assign(V=lambda d: pd.to_numeric(d.V, errors="coerce"))
    volume = pmc.pivot_table(index="D3C", columns="D5C", values="V")
    price = con.execute("select strftime(month, '%Y%m') as m, code, price_index from prices where length(code) < 5").df()
    price = price.pivot(index="m", columns="code", values="price_index")
    wage = raw("wage_bill.json").set_index("D3C").V.pipe(pd.to_numeric, errors="coerce")
    code = {"Supermarkets": "11", "Pharmacy and cosmetics": "6101", "Clothing": "4", "Furniture and appliances": "3", "Vehicle fuel": "5104"}
    parts = []
    for segment, (activity, _) in SEGMENTS.items():
        d = pd.DataFrame({"volume": np.log(volume[activity]), "price": np.log(price[code[segment]] / price["0"]), "income": np.log(wage / price["0"])}).dropna()
        d.index = pd.PeriodIndex(pd.to_datetime(d.index, format="%Y%m"), freq="M")
        d = d.reindex(pd.period_range(d.index[0], d.index[-1], freq="M"))
        parts.append(d.diff(12).dropna().assign(segment=segment).rename_axis("month").reset_index())
    return pd.concat(parts, ignore_index=True)
