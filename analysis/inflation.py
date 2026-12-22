"""How far each category moved from general inflation, and how much of it is just the season."""

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL

from analysis.names import CATEGORIES, PRODUCTS


def index_table(con) -> pd.DataFrame:
    return con.execute("select month, code, price_index from prices order by month").df().pivot(index="month", columns="code", values="price_index")


def accumulated(index: pd.DataFrame, months: int) -> pd.Series:
    """Percent change over the last n months. Empty when the item did not exist at the start."""
    return (index.iloc[-1] / index.iloc[-1 - months] - 1) * 100


def gap(index: pd.DataFrame, names: dict[str, str], months: int = 36) -> pd.DataFrame:
    """Difference to the general index in percentage points, the way a buyer and a seller would discuss it."""
    a = accumulated(index, months)
    out = pd.DataFrame({"code": list(names), "name": list(names.values())})
    out["change"] = out.code.map(a)
    out["gap"] = out.change - a["0"]
    return out.dropna().sort_values("gap", ascending=False).reset_index(drop=True)


def seasonal(series: pd.Series) -> pd.Series:
    fit = STL(np.log(series.to_numpy()), period=12, seasonal=13, robust=True).fit()
    return pd.Series(fit.seasonal, index=series.index)


def season_table(index: pd.DataFrame, holdout: int = 36) -> pd.DataFrame:
    """Size of the season, its peak and trough, and whether last years' season predicted the next three years."""
    rows = []
    for code, name in CATEGORIES.items():
        series = index[code].dropna()
        last = seasonal(series).iloc[-12:]
        past = seasonal(series.iloc[:-holdout]).iloc[-12:]
        by_month = past.groupby(past.index.month).mean()
        expected = {m: by_month[m] - by_month[12 if m == 1 else m - 1] for m in range(1, 13)}
        actual = np.log(series).diff().iloc[-holdout:]
        r = np.corrcoef(actual, actual.index.month.map(expected))[0, 1]
        rows.append((code, name, 100 * (np.exp(last.max() - last.min()) - 1), last.idxmax().strftime("%b"), last.idxmin().strftime("%b"), r))
    return pd.DataFrame(rows, columns=["code", "name", "swing", "peak", "trough", "out_of_sample_r"]).sort_values("swing", ascending=False).reset_index(drop=True)


def history(index: pd.DataFrame, codes: dict[str, str], start: str = "2019-12-01") -> pd.DataFrame:
    """Relative price, start = 100."""
    relative = index[list(codes)].div(index["0"], axis=0).loc[start:]
    return (relative / relative.iloc[0] * 100).rename(columns=codes)


__all__ = ["CATEGORIES", "PRODUCTS", "accumulated", "gap", "history", "index_table", "season_table"]
