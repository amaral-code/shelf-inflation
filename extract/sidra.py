"""Downloads IPCA, retail sales (PMC) and labour income from the IBGE SIDRA API. No login.

Each request is saved as the raw JSON answer. A second run only asks for what is missing;
--refresh asks for everything again.
"""

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
API = "https://apisidra.ibge.gov.br/values"
LAST_YEAR = 2026

# regions with both a retail survey for the state and a price survey for its capital
IPCA_METRO = "n7/2301,2601,2901,3101,3201,3301,3501,4101,4301"
IPCA_CITY = "n6/5208707,5300108"  # Goiânia and Brasília are surveyed as cities
PMC_STATES = "n3/23,26,29,31,32,33,35,41,43,52,53"


@dataclass(frozen=True)
class Request:
    name: str
    path: str

    @property
    def file(self) -> Path:
        return RAW / f"{self.name}.json"


def plan() -> list[Request]:
    out = []
    for year in range(2012, LAST_YEAR + 1):
        table = 1419 if year < 2020 else 7060
        months = f"{year}01-{year}12"
        out.append(Request(f"ipca_br_{year}", f"t/{table}/n1/all/v/63,66/p/{months}/c315/all"))
        for kind, place in (("metro", IPCA_METRO), ("city", IPCA_CITY)):
            out.append(Request(f"ipca_{kind}_{year}", f"t/{table}/{place}/v/63,66/p/{months}/c315/{GROUPS_CSV}"))
    out.append(Request("pmc_br", "t/8882/n1/all/v/7169/p/201201-203012/c11046/all/c85/all"))
    out.append(Request("pmc_uf", f"t/8882/{PMC_STATES}/v/7169/p/201201-203012/c11046/all/c85/90671,90672,90673,2759,103155"))
    out.append(Request("income", "t/6390/n1/all/v/5929/p/all"))
    out.append(Request("wage_bill", "t/6392/n1/all/v/6288/p/all"))
    return out


# IPCA groups that match what each kind of store sells
GROUPS = {"7169": "All items", "7171": "Food at home", "7486": "Household items", "7558": "Clothing", "7656": "Vehicle fuel", "7662": "Pharmacy products", "7698": "Personal hygiene"}
GROUPS_CSV = ",".join(GROUPS)


def fetch(request: Request, refresh: bool = False) -> str:
    if request.file.exists() and not refresh:
        return "kept"
    for attempt in range(4):
        try:
            answer = requests.get(f"{API}/{request.path}", params={"formato": "json"}, timeout=120)
            answer.raise_for_status()
            rows = answer.json()
            break
        except (requests.RequestException, json.JSONDecodeError):
            if attempt == 3:
                raise
            time.sleep(5 * 2**attempt)
    if len(rows) < 2:
        raise ValueError(f"{request.name}: IBGE answered with no data")
    request.file.parent.mkdir(parents=True, exist_ok=True)
    request.file.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return f"{len(rows) - 1} rows"


def main() -> None:
    refresh = "--refresh" in sys.argv
    with ThreadPoolExecutor(3) as pool:
        for request, status in zip(plan(), pool.map(lambda r: fetch(r, refresh), plan()), strict=True):
            print(f"{request.name}: {status}")


if __name__ == "__main__":
    main()
