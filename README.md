# Shelf inflation: which prices ran ahead, and what the next increase costs

**How far can a food or personal care brand raise prices in 2027?** The pricing manager decides the increase by category. The metric that moves is volume sold.

[**Open the dashboard**](https://amaral-code.github.io/shelf-inflation/) with a simulator · [Pricing note](docs/pricing-note.md) · [Decisions and limits](docs/decisions.md) · [Resumo em português](#resumo-em-português)

[![CI](https://github.com/amaral-code/shelf-inflation/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/shelf-inflation/actions/workflows/ci.yml)

![Dashboard: packaged goods above and below inflation in 36 months](docs/images/dashboard.png)

## Executive summary

1. **The shelf moved apart.** In the 36 months to November 2026 inflation was 14.8% and food at home rose 20.0%. Ground coffee is 39 points above inflation and chocolate 36. Laundry powder is 18 points below, with sausage, pasta and butter also far behind.
2. **Volume falls less than price rises.** Each 1% above inflation costs supermarkets between 0.33% (national series, −0.33) and 0.54% (comparison between states, −0.54) of volume. The bad end of the interval is −1.09, so the size is uncertain; the direction is not.
3. **The calendar does not help packaged goods.** The season moves tomatoes and roots by 32%, but bread, canned food, pasta and cleaning products by less than 1%.

**Recommendation:** hold coffee and chocolate at or below inflation in 2027. Recover price in laundry powder, sausage and pasta. To lose no more than 1% of category volume, keep the increase within 1.8 points above inflation (3.0 if the national series is right).

## How it works

```
IBGE SIDRA API → raw JSON → DuckDB + SQL (price index, retail panel) → Python (season, elasticity) → web dashboard
```

| Folder | What is there |
|---|---|
| `extract/` | IPCA by item since 2012, retail sales by state, labour income |
| `sql/` | Price index from monthly changes, relative price, 12-month panel by state |
| `analysis/` | Gap to inflation, season with a test on new years, elasticity with four checks |
| `dashboard/` | Static page published on GitHub Pages; reads one JSON file |
| `results/` | Every number quoted here |

## Run it

Python 3.13, no login. The first run downloads 50 MB and takes about one minute.

```
pip install -r requirements.txt
python run.py
pytest
```

## How the elasticity was measured

Volume and price come from different surveys. For each of 11 states, the 12-month change in volume is compared with the 12-month change in the local price relative to local inflation. Month effects remove everything national, such as income and credit. The months touched by the lockdowns are left out.

| Segment | Between states | 95% interval | National series |
|---|---|---|---|
| Furniture and appliances | −0.83 | −1.71 to 0.05 | −0.77 |
| Clothing | −0.58 | −0.92 to −0.25 | −1.43 |
| Vehicle fuel | −0.55 | −0.85 to −0.25 | −0.40 |
| Supermarkets | −0.54 | −1.09 to 0.01 | −0.33 |
| Pharmacy and cosmetics | −0.53 | −0.89 to −0.17 | −0.92 |

Checks in `results/numbers.json`: leaving out one state at a time (supermarkets go from −0.67 to −0.42), keeping the pandemic (−0.52), and a placebo with the price of the following year, which should have no effect. In supermarkets the placebo is 0.38, close to significant, one more reason to use the range and not a single number.

## Limits

- **This is the elasticity of a segment, not of a brand.** When one brand raises prices alone, customers switch to the one beside it and it loses more. A brand needs its own scanner data.
- IBGE computes volume as revenue divided by price. An error in the price therefore appears in both sides and pulls the estimate towards −1. The true sensitivity may be smaller.
- Prices are surveyed in the capital's region and sales in the whole state.
- "Behind inflation" is not proof of room to increase. Costs may have fallen too: soybeans, wheat and pork are outside this study.

## Data

IBGE, extracted on 2026-12-22 through the [SIDRA API](https://apisidra.ibge.gov.br/): consumer prices ([1419](https://sidra.ibge.gov.br/tabela/1419), [7060](https://sidra.ibge.gov.br/tabela/7060)), retail sales ([8882](https://sidra.ibge.gov.br/tabela/8882)) and labour income ([6392](https://sidra.ibge.gov.br/tabela/6392)). Column by column: [data dictionary](docs/data-dictionary.md). The CI runs every month against the live API.

## Resumo em português

**Pergunta:** quanto uma marca de alimentos ou higiene pode reajustar em 2027?

- Em 36 meses, o IPCA subiu 14,8% e a alimentação no domicílio 20,0%. O café moído ficou 39 pontos acima da inflação e o chocolate 36. O sabão em pó ficou 18 pontos abaixo.
- Cada 1% acima da inflação tira do supermercado entre 0,33% e 0,54% do volume. É a categoria inteira; uma marca sozinha perde mais.
- A época do ano mexe 32% no preço do tomate e das raízes, e menos de 1% em pão, enlatados, massas e limpeza.

**Recomendação:** segurar café e chocolate no máximo na inflação. Recuperar preço em sabão em pó, linguiça e massas. Para perder no máximo 1% do volume da categoria, o reajuste deve ficar até 1,8 ponto acima da inflação.
