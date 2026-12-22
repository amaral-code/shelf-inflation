"""How much volume falls when a segment gets 1% more expensive than general inflation.

Main estimate: a panel of 11 states. Month effects absorb everything national (income, credit, pandemic waves)
and state effects absorb local trends, so only the difference between states in the same month is used.
"""

import pandas as pd
import statsmodels.formula.api as smf

PANDEMIC = ("2020-03-01", "2022-06-30")


def normal_times(df: pd.DataFrame) -> pd.DataFrame:
    """12-month changes that touch the lockdowns compare two different worlds; they are left out."""
    month = df.month.dt.to_timestamp() if isinstance(df.month.dtype, pd.PeriodDtype) else df.month
    return df[(month < PANDEMIC[0]) | (month > PANDEMIC[1])]


def panel(df: pd.DataFrame, x: str = "price") -> dict:
    d = df.dropna(subset=["volume", x])
    d = d.assign(when=d.month.dt.strftime("%Y-%m"))
    # few clusters: the interval uses the t distribution with (states - 1) degrees of freedom
    fit = smf.ols(f"volume ~ {x} + C(when) + C(state)", d).fit(cov_type="cluster", cov_kwds={"groups": d.state.astype(int)}, use_t=True)
    low, high = fit.conf_int().loc[x]
    return {"elasticity": float(fit.params[x]), "low": float(low), "high": float(high), "rows": len(d)}


def leave_one_out(df: pd.DataFrame) -> tuple[float, float]:
    values = [panel(df[df.state != s])["elasticity"] for s in sorted(df.state.unique())]
    return min(values), max(values)


def series(df: pd.DataFrame) -> dict:
    """National check: relative price and real wage bill, errors robust to 12 months of autocorrelation."""
    fit = smf.ols("volume ~ price + income", df).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    low, high = fit.conf_int().loc["price"]
    return {"elasticity": float(fit.params["price"]), "low": float(low), "high": float(high), "income": float(fit.params["income"]), "rows": len(df)}


def study(con, national: pd.DataFrame) -> dict:
    df = con.execute("select * from panel order by segment, state, month").df()
    out = {}
    for segment, d in df.groupby("segment"):
        n = normal_times(d)
        low, high = leave_one_out(n)
        out[segment] = {"panel": panel(n), "panel_with_pandemic": panel(d), "without_one_state": {"min": low, "max": high},
                        "placebo_future_price": panel(normal_times(d.dropna(subset=["future_price"])), "future_price"),
                        "survey_deflator": panel(n, "deflator"), "national": series(normal_times(national[national.segment == segment]))}
    return out


def ceiling(elasticity: float, volume_loss: float = 1.0) -> float:
    """Increase above inflation, in percent, that costs `volume_loss` percent of volume."""
    return volume_loss / -elasticity
