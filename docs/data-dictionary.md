# Data dictionary

| Table | Column | Meaning |
|---|---|---|
| `prices` | `month`, `code`, `name` | Month and IBGE code of the item; `0` is general inflation |
| | `change` | Monthly change in %, as published |
| | `weight` | Weight in the basket in that month, in % |
| | `price_index` | Changes compounded since the first month of the item |
| `relative_prices` | `relative` | Item index divided by the general index |
| `retail` | `state`, `activity`, `month` | IBGE code of the state and of the retail activity |
| | `revenue`, `volume` | Index, average of 2022 = 100, not seasonally adjusted |
| `local_prices` | `price_index` | IPCA of the capital's region (city of Goiânia and Brasília) |
| `panel` | `volume`, `price` | 12-month change in logs; `price` is relative to local inflation |
| | `deflator` | 12-month change of revenue divided by volume |
| | `future_price` | Change in `price` over the following 12 months, for the placebo |

In `results/`: `gap` is in percentage points against the IPCA; `swing` is the dearest month against the cheapest, in %.
