# Wrocław Public Transport & Weather Pipeline

An end-to-end data pipeline that collects, cleans, and analyzes open data to explore how weather conditions affect public transport operations in Wrocław.

**Core research question:** How do weather factors (temperature, precipitation) correlate with public transport activity and delays in Wrocław?
# Wrocław Transport & Weather Data Pipeline

A modular Python data ingestion pipeline that fetches live public transport data from Open Data Wrocław and hourly weather forecasts from Open-Meteo, storing raw JSON snapshots with UTC timestamps.

## Project Structure

```text
wroclaw-transport-pipeline/
├── data/
│   └── raw/                  # Raw JSON snapshots (UTC timestamps)
├── scripts/
│   ├── config.py             # Centralized URLs, paths, logging, and timestamp helpers
│   ├── fetch_vehicles.py     # Fetches and saves Wrocław public transport data
│   ├── fetch_weather.py      # Fetches and saves Open-Meteo weather data
│   └── explore_apis.py       # Exploratory script for API inspection
├── tests/
│   └── test_formatting.py    # Unit tests for UTC formatting and filepath generation
├── notes.md                  # API schemas and pipeline notes
├── README.md
└── requirements.txt
## Setup

1. Create and activate a virtual environment:
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate

2. Install dependencies:
   pip install -r requirements.txt

## Usage

### Run Ingestion Scripts
From the project root (or directly via PyCharm):

python -m scripts.fetch_vehicles
python -m scripts.fetch_weather

Raw JSON files are saved to data/raw/ using the naming pattern:
<prefix>_YYYYMMDD_HHMMSS.json (in UTC).

### Run Tests
python -m pytest

## Data Sources & Notes

- Transport API: Open Data Wrocław (https://api.open-data.cui.wroclaw.pl/od3-records/data/14)
- Weather API: Open-Meteo Forecast API (https://api.open-meteo.com/v1/forecast) configured with Wrocław coordinates (51.1079, 17.0385) and timezone=UTC.
- Configuration: All shared constants, logging setup, and filepath/timestamp utilities are centralized in scripts/config.py.
- API & Parameter Changes: Endpoints and query parameters have been refined during development (notably switching weather timestamps from auto/local time to explicit timezone=UTC for consistency across raw files). See notes.md for schema details.


## Continuous Collection

- **Start time:** 2026-12-29 15:15 CET (Warsaw local time)
- **Mode:** Local execution on a laptop (target continuous window: 2–4 hours)
- **Command:** `python -m scripts.collect_loop` (run from repository root with `.venv` active)
- **Polling & storage:** Intervals come from `.env` (`VEHICLES_POLL_INTERVAL_SEC`, `WEATHER_POLL_INTERVAL_SEC`, with weather polled less frequently than vehicles). Raw records are appended daily to `data/raw/*.jsonl` (partitioned by UTC date), and logs are written to `logs/collector.log` with rotation.

### Known Limitations
- **Sleep / shutdown gaps:** Pausing execution does not collect data while the laptop is asleep, restarted, or powered off; gaps in timestamps are expected and handled after wake-up.
- **External APIs:** Open Data Wrocław and Open-Meteo endpoints may experience rate limits, temporary outages, or schema/URL changes.
- **UTC file naming:** Output filenames use UTC dates, so late-evening Warsaw runs (CET, UTC+1) can land in the previous calendar day's file.