# Who earns from short-term rentals? Naples vs Lisbon vs Barcelona

![tests](https://github.com/luisqcpn/airbnb-market-analysis/actions/workflows/tests.yml/badge.svg)

**Live dashboard → [luisqcpn.github.io/airbnb-market-analysis](https://luisqcpn.github.io/airbnb-market-analysis/)**

An end-to-end analysis of 36,000 active Airbnb listings in three Southern European cities, built with **SQL in DuckDB**, a small Python build step and a static dashboard. The question: how much of each market is run by professional operators rather than individual hosts?

## Key findings

Data: Inside Airbnb snapshots from September 2026; "active" = at least one review in the last 12 months.

| | Naples | Lisbon | Barcelona |
|---|---|---|---|
| Active listings | 7,041 | 18,908 | 9,938 |
| **Revenue earned by hosts with 10+ listings** | **11%** | **37%** | **49%** |
| Share of listings run by those hosts | 16% | 36% | 48% |
| Revenue to the top 10% of hosts | 48% | 60% | 63% |
| Median price, entire home / night | €121 | €158 | €231 |
| Median booked nights / year | 60 | 72 | 150 |
| Listings with a 31+ night minimum | 1% | 0% | 28% |

1. **Naples is still a market of small hosts.** Hosts with one listing earn 39% of the city's estimated Airbnb revenue, and hosts with 10+ listings only 11%. In Lisbon and Barcelona those professional hosts are the largest group.
2. **Professional hosts in Naples earn less per listing than small hosts** (16% of listings, 11% of revenue). In Lisbon and Barcelona their share of revenue matches their share of listings.
3. **Barcelona shows the effect of regulation.** 28% of active listings require stays of 31+ nights, which keeps them outside short-term rules; in Naples and Lisbon this barely exists.
4. **Barcelona listings work much harder:** a median of 150 booked nights a year, against 60 in Naples.

## How it works

```
Inside Airbnb CSVs ──► DuckDB ──► sql/01_listings.sql   (clean, typed table + "active" view)
                                   sql/metrics/*.sql     (one file = one result set)
                                        │
                                        ▼
                                  docs/data.json ──► docs/index.html (dashboard, GitHub Pages)
```

- **SQL does the analysis.** Every number on the dashboard comes from a versioned query in `sql/metrics/`; `build.py` only downloads the data, runs the files in order and writes the results to JSON.
- **Window functions** compute shares within each city (`sum(...) OVER (PARTITION BY city)`) and the top-10%-of-hosts revenue share (`percent_rank()`).
- **The dashboard** is plain HTML and SVG with no framework: hover tooltips, a table view of the stacked chart, light/dark mode and a colour-blind-safe palette.

## Tests

```bash
pytest -q
```

The tests run the **real SQL** on a tiny hand-made dataset whose answers are known: price parsing (`"$1,200.00"` → 1200), exclusion of inactive listings, professional-host shares, missing licences, shares summing to 100% per city, and the Lisbon name fix. They run on every push with GitHub Actions.

## Run it

```bash
git clone https://github.com/luisqcpn/airbnb-market-analysis.git
cd airbnb-market-analysis
pip install -r requirements.txt
python build.py          # downloads ~28 MB of listings, writes docs/data.json
python -m http.server -d docs 8000   # open http://localhost:8000
```

To refresh the analysis, change the snapshot dates in `CITIES` in `build.py`.

## Data caveats

- **Revenue and booked nights are estimates** made by Inside Airbnb from review counts, not real bookings. They are good for comparing cities, not for exact figures.
- **"Active" relies on reviews**, so listings booked by guests who never review are undercounted.
- Prices are in EUR; the source shows a `$` sign for every city.
- The Lisbon source drops accented letters in neighbourhood names (`Misericrdia`); the names shown on the dashboard are fixed in SQL.
- A licence number on the listing does not prove the licence is valid.

## Next step

Classify a sample of guest reviews with an LLM (structured output) to compare what guests complain about in each city, validated against a hand-labelled sample.

## Data source

[Inside Airbnb](https://insideairbnb.com/get-the-data/), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
