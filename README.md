# Wrocław Public Transport & Weather Pipeline

An end-to-end data pipeline that collects, cleans, and analyzes open data to explore how weather conditions affect public transport operations in Wrocław.

**Core research question:** How do weather factors (temperature, precipitation) correlate with public transport activity and delays in Wrocław?

A modular Python data ingestion pipeline that fetches live public transport data from Open Data Wrocław and hourly weather forecasts from Open-Meteo, storing raw JSONL snapshots with UTC timestamps.

## Project Structure

```text
wroclaw-transport-pipeline/
├── data/
│   └── raw/                  # Raw JSONL snapshots (UTC timestamps)
├── logs/
│   └── collector.log         # Rotating application logs
├── scripts/
│   ├── config.py             # Centralized URLs, paths, logging, and timestamp helpers
│   ├── fetch_vehicles.py     # Fetches and saves Wrocław public transport data
│   ├── fetch_weather.py      # Fetches and saves Open-Meteo weather data
│   ├── collect_loop.py       # Multi-interval polling loop with retries
│   ├── inspect_raw.py        # Pandas-based integrity and gap audit script
│   └── explore_apis.py       # Exploratory script for API inspection
├── tests/
│   ├── test_formatting.py    # Unit tests for UTC formatting and filepath generation
│   └── test_storage.py       # Unit tests for JSONL appending
├── .env.example              # Template for environment variables
├── .gitignore                # Excludes .env, data/, logs/, and .venv/
├── notes.md                  # API schemas, reflections, and pipeline notes
├── README.md
└── requirements.txt
```

## Setup

1. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

3. Configure environment variables:
   Copy `.env.example` to `.env` and adjust polling intervals if needed (`VEHICLES_POLL_INTERVAL_SEC`, `WEATHER_POLL_INTERVAL_SEC`).

## Usage

### Run Ingestion Scripts
From the project root (or directly via PyCharm):

```powershell
python -m scripts.fetch_vehicles
python -m scripts.fetch_weather
python -m scripts.collect_loop
```

Raw records are appended daily to `data/raw/` using `<prefix>_YYYYMMDD.jsonl` (in UTC), and logs are written to `logs/collector.log` with rotation.

### Inspect Raw Data & Run Tests
```powershell
python -m scripts.inspect_raw --gap-threshold 180
python -m pytest -v
```

## Data Sources & Notes

- **Transport API:** Open Data Wrocław (`https://api.open-data.cui.wroclaw.pl/od3-records/data/14`)
- **Weather API:** Open-Meteo Forecast API (`https://api.open-meteo.com/v1/forecast`) configured with Wrocław coordinates (51.1079, 17.0385) and `timezone=UTC`.
- **Configuration:** All shared constants, logging setup, and filepath/timestamp utilities are centralized in `scripts/config.py`.
- **API & Parameter Changes:** Endpoints and query parameters have been refined during development (notably switching weather timestamps from auto/local time to explicit `timezone=UTC` for consistency across raw files). See `notes.md` for schema details.

## Architecture

```text
Open Data Wrocław (vehicles) ──┐
                               ├──► scripts/collect_loop.py (retries + RotatingFileHandler) ──► data/raw/*.jsonl
Open-Meteo (weather) ──────────┘                                                               └──► logs/collector.log
```

## Continuous Collection & Metrics

- **Start time:** 2026-12-29 15:15 CET (first records around 14:15 UTC)
- **Observed window:** ~4.47 hours (ended cleanly via `Ctrl+C` at 19:43 CET)
- **Command:** `python -m scripts.collect_loop` (from repository root with `.venv` active)
- **Records & errors:**
  - `vehicles_20261229.jsonl`: 266 records, 0 failed/bad, ~31.3 KB avg payload, 8,368,204 bytes (~8.0 MB), no gaps > 180s
  - `weather_20261229.jsonl`: 5 records, 0 failed/bad, ~1.38 KB avg payload, 7,456 bytes (~7.3 KB), ~1h polling intervals
- **Estimated daily growth (extrapolated):** ~45 MB/day (~8.38 MB × 24 / 4.47), dominated by transport data
- **Disk check (`D:`):** ~634.6 GiB free (681,390,575,616 bytes)

### Known Limitations

- **Sleep / shutdown gaps:** Pausing or sleeping the laptop stops collection; gaps are expected and do not crash the loop.
- **External APIs:** Open Data Wrocław and Open-Meteo endpoints may experience rate limits, temporary outages, or schema/URL changes.
- **UTC file naming:** Output filenames use UTC dates, so late-evening Warsaw runs (CET, UTC+1) can land in the previous calendar day's file.

## Summary & Next Steps

### Completed: 
- **Reliability:** Added HTTP retries and exception handling to prevent transient network issues from crashing the loop.
- **Multi-interval polling:** Implemented `collect_loop.py` to poll transport every minute and weather hourly, configured via `.env`.
- **Observability:** Configured `RotatingFileHandler` for `logs/collector.log` and built `scripts/inspect_raw.py` (with `pandas`) to audit payload sizes, corrupted lines, and time gaps.
- **Testing & Hygiene:** Covered UTC formatting, filepath generation, and JSONL appending with `pytest`; kept secrets, raw data, and logs out of Git via `.gitignore`.
- **Validation:** Verified stability with a ~4.5-hour live run resulting in zero errors and zero gaps in transport data.

### Planned Next Steps
- **Consolidate polling logic:** Extract shared retry/fetch boilerplate if additional data sources are added.
- **Storage optimization:** Add compression or archiving (e.g., `.gz` or Parquet conversion) for older `vehicles_*.jsonl` files once multi-day runs accumulate.
- **Automation / 24/7 uptime:** Evaluate Windows Task Scheduler for local automation or migrating to a lightweight cloud VPS if continuous collection is required.