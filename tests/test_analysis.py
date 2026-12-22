"""Known answers: the SQL and the estimators on made-up series."""

import duckdb
import numpy as np
import pandas as pd
import pytest

from analysis import elasticity, inflation
from analysis.data import ROOT
from extract.sidra import plan

TRUE = -0.6


def prices(rows: list[tuple]) -> pd.DataFrame:
    con = duckdb.connect()
    con.register("raw_ipca_br", pd.DataFrame(rows, columns=["D3C", "D4N", "D2C", "V"]))
    con.execute((ROOT / "sql/01_prices.sql").read_text(encoding="utf-8"))
    return con.execute("select * from relative_prices order by code, month").df()


def test_index_compounds_the_monthly_changes():
    rows = [(m, name, "63", v) for m, a, b in (("202401", "10", "0"), ("202402", "10", "5")) for name, v in (("1101002.Arroz", a), ("Índice geral", b))]
    out = prices(rows)
    rice = out[out.code == "1101002"]
    assert rice.name.unique().tolist() == ["Arroz"]
    assert rice.price_index.tolist() == pytest.approx([1.10, 1.21])
    assert rice.relative.tolist() == pytest.approx([1.10, 1.21 / 1.05])


def test_missing_month_is_not_a_zero():
    """IBGE writes '...' when an item has no price. It must not become a change of 0%."""
    out = prices([("202401", "1101002.Arroz", "63", "..."), ("202402", "1101002.Arroz", "63", "10"), ("202401", "Índice geral", "63", "1"), ("202402", "Índice geral", "63", "1")])
    assert len(out[out.code == "1101002"]) == 1


def test_gap_is_the_difference_to_general_inflation():
    index = pd.DataFrame({"0": [1.0, 1.10], "a": [2.0, 2.6], "b": [np.nan, 1.0]})
    out = inflation.gap(index, {"a": "Item", "b": "New item"}, months=1)
    assert out.name.tolist() == ["Item"]
    assert out.change[0] == pytest.approx(30)
    assert out.gap[0] == pytest.approx(20)


def test_season_finds_the_planted_peak():
    months = pd.date_range("2012-01-01", periods=179, freq="MS")
    wave = np.exp(0.05 * np.cos(2 * np.pi * (months.month - 4) / 12) + 0.004 * np.arange(179))
    index = pd.DataFrame({code: wave for code in inflation.CATEGORIES}, index=months)
    row = inflation.season_table(index).iloc[0]
    assert row.peak == "Apr"
    assert row.trough == "Oct"
    assert row.swing == pytest.approx(100 * (np.exp(0.10) - 1), abs=0.3)
    assert row.out_of_sample_r > 0.95


@pytest.fixture(scope="module")
def panel() -> pd.DataFrame:
    """A national shock raises prices and volume together. Without month effects the elasticity looks positive."""
    rng = np.random.default_rng(3)
    months = pd.date_range("2013-01-01", "2026-10-01", freq="MS")
    states = [str(s) for s in range(20, 31)]
    shock = dict(zip(months, rng.normal(0, 0.05, len(months)), strict=True))
    df = pd.DataFrame([(s, m) for s in states for m in months], columns=["state", "month"])
    national = df.month.map(shock)
    df["price"] = national + rng.normal(0, 0.03, len(df))
    df["volume"] = 2 * national + TRUE * df.price + rng.normal(0, 0.02, len(df))
    return df


def test_panel_recovers_the_planted_elasticity(panel):
    naive = np.polyfit(panel.price, panel.volume, 1)[0]
    out = elasticity.panel(panel)
    assert naive > 0
    assert out["low"] < TRUE < out["high"]
    assert out["elasticity"] == pytest.approx(TRUE, abs=0.05)


def test_lockdown_months_are_left_out(panel):
    kept = elasticity.normal_times(panel).month
    assert not kept.between("2020-03-01", "2022-06-30").any()
    assert (kept == "2020-02-01").any() and (kept == "2022-07-01").any()


def test_ceiling():
    assert elasticity.ceiling(-0.5) == pytest.approx(2)


def test_panel_sql_compares_the_same_month_of_the_year_before():
    con = duckdb.connect()
    con.execute("create table segments as select 'S' as segment, 'a' as activity, 'c' as category")
    months = [d for d in pd.date_range("2020-01-01", "2022-03-01", freq="MS") if d != pd.Timestamp("2020-02-01")]
    con.register("r", pd.DataFrame({"state": "35", "activity": "a", "month": months, "revenue": 2.0, "volume": np.exp(np.arange(len(months)))}))
    con.register("p", pd.DataFrame([("35", c, m, 1.0) for c in ("c", "7169") for m in months], columns=["state", "category", "month", "price_index"]))
    con.execute("create table retail as select * replace (month::date as month) from r")
    con.execute("create table local_prices as select * replace (month::date as month) from p")
    con.execute((ROOT / "sql/03_panel.sql").read_text(encoding="utf-8"))
    out = con.execute("select month, volume from panel order by month").df().set_index("month").volume
    assert pd.Timestamp("2021-02-01") not in out.index  # its pair is missing
    assert out[pd.Timestamp("2021-01-01")] == pytest.approx(11)
    assert out[pd.Timestamp("2021-03-01")] == pytest.approx(12)


def test_every_year_is_asked_from_the_right_table():
    paths = {r.name: r.path for r in plan()}
    assert "t/1419/" in paths["ipca_br_2019"] and "t/7060/" in paths["ipca_br_2020"]
    assert len(paths) == len(plan())
