"""Runs the real SQL on a tiny hand-made dataset whose answers are known."""

import csv
import gzip

import duckdb
import pytest

from build import CITIES, build

COLS = ["id", "host_id", "neighbourhood_cleansed", "room_type", "price", "calculated_host_listings_count",
        "availability_365", "minimum_nights", "number_of_reviews_ltm", "estimated_occupancy_l365d",
        "estimated_revenue_l365d", "review_scores_rating", "license", "latitude", "longitude"]

# (id, host, neighbourhood, room, price, host_listings, reviews_ltm, revenue, license, min_nights)
ROWS = [
    (1, 10, "Misericrdia", "Entire home/apt", "$1,200.00", 12, 5, 9000, "L1", 2),  # pro host
    (2, 10, "Misericrdia", "Entire home/apt", "$100.00", 12, 3, 1000, "L2", 2),    # pro host
    (3, 20, "Chiaia", "Private room", "$50.00", 1, 1, 0, "", 31),                  # single host, no licence
    (4, 30, "Chiaia", "Entire home/apt", "$80.00", 1, 0, 500, "L3", 2),            # inactive: no recent review
]


def _write(path, rows):
    with gzip.open(path, "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for i, h, nb, room, price, hl, rev_ltm, revenue, lic, min_n in rows:
            w.writerow([i, h, nb, room, price, hl, 100, min_n, rev_ltm, 30, revenue, 4.8, lic, 0, 0])


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    raw = tmp_path_factory.mktemp("raw")
    for city in CITIES:  # same rows for every city keeps the expectations simple
        _write(raw / f"{city}_listings.csv.gz", ROWS)
    con = duckdb.connect()
    return con, build(con, raw)


def test_price_parsing_handles_symbol_and_thousands(results):
    con, _ = results
    assert con.execute("SELECT max(price) FROM listings").fetchall()[0][0] == 1200.0


def test_inactive_listings_are_excluded(results):
    _, r = results
    naples = next(x for x in r["city_summary"] if x["city"] == "naples")
    assert naples["active_listings"] == 3
    assert naples["hosts"] == 2


def test_pro_host_shares(results):
    _, r = results
    naples = next(x for x in r["city_summary"] if x["city"] == "naples")
    assert naples["pro_host_listing_share"] == pytest.approx(2 / 3)
    assert naples["pro_host_revenue_share"] == pytest.approx(1.0)  # 10000 of 10000
    assert naples["licensed_share"] == pytest.approx(2 / 3)       # blank licence counts as missing
    assert naples["monthly_minimum_share"] == pytest.approx(1 / 3)


def test_host_size_shares_sum_to_one_per_city(results):
    _, r = results
    for city in CITIES:
        rows = [x for x in r["host_size"] if x["city"] == city]
        assert sum(x["listing_share"] for x in rows) == pytest.approx(1.0)
        assert sum(x["revenue_share"] for x in rows) == pytest.approx(1.0)


def test_broken_lisbon_accents_are_fixed(results):
    _, r = results
    names = {x["neighbourhood"] for x in r["neighbourhoods"]}
    assert "Misericórdia" in names and "Misericrdia" not in names
