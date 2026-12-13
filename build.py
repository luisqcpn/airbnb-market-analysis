"""
Download Inside Airbnb listings, clean them with SQL in DuckDB, and export
every query in sql/metrics/ to docs/data.json for the dashboard.

    python build.py
"""

import json
import urllib.request
from datetime import date
from pathlib import Path

import duckdb

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
BASE = "https://data.insideairbnb.com"
# city -> Inside Airbnb snapshot path (update the date to refresh the analysis)
CITIES = {
    "naples": "italy/campania/naples/2026-09-19",
    "lisbon": "portugal/lisbon/lisbon/2026-09-19",
    "barcelona": "spain/catalonia/barcelona/2026-09-17",
}


def download() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for city, path in CITIES.items():
        target = RAW / f"{city}_listings.csv.gz"
        if not target.exists():
            print(f"downloading {city}…")
            urllib.request.urlretrieve(f"{BASE}/{path}/data/listings.csv.gz", target)


def build(con: duckdb.DuckDBPyConnection, raw_dir: Path = RAW) -> dict:
    """Load the raw CSVs, run the cleaning SQL, return every metric query's rows."""
    con.execute(
        "CREATE OR REPLACE TABLE raw_listings AS "
        + " UNION ALL BY NAME ".join(
            f"SELECT '{city}' AS city, * FROM read_csv_auto('{raw_dir / f'{city}_listings.csv.gz'}', all_varchar = true)"
            for city in CITIES
        )
    )
    con.execute((ROOT / "sql" / "01_listings.sql").read_text())

    results = {}
    for query in sorted((ROOT / "sql" / "metrics").glob("*.sql")):
        cur = con.execute(query.read_text())
        cols = [c[0] for c in cur.description]
        results[query.stem] = [dict(zip(cols, row)) for row in cur.fetchall()]
    return results


def main() -> None:
    download()
    results = build(duckdb.connect())
    results["meta"] = {"snapshots": CITIES, "built": date.today().isoformat(), "source": "Inside Airbnb (CC BY 4.0)"}
    out = ROOT / "docs" / "data.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(results, indent=1, default=float))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
