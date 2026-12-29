DATA EXPLORATION NOTES

1. WROCLAW PUBLIC TRANSPORT API
- Endpoint: https://api.open-data.cui.wroclaw.pl/od3-records/data/14
- Pagination & Structure: Returns a paginated JSON object.
  - count: Total number of records (~984).
  - results: Array of vehicle records (100 records per page by default).

Top-Level Record Fields (results[])
- id: Internal record identifier in the open data registry.
- remote: Dataset ID (14).
- data: Nested JSON object containing vehicle telemetry.
- harvested_at: ISO timestamp indicating when the portal collected the record.

Vehicle Telemetry Fields (results[].data)
- Line (Nazwa_Linii): String representing the route/line number or letter (e.g., "10", "145", "A"). Can be empty ("") or None for inactive/unassigned vehicles.
- Vehicle Type (Tram vs. Bus): Not explicitly provided as a separate field in data.
  - Question (?): Can vehicle type be reliably inferred from Nazwa_Linii (e.g., 1-2 digit numbers for trams vs. 3-digit numbers/letters for buses) or from Nr_Boczny (fleet number) ranges?
- Coordinates:
  - Ostatnia_Pozycja_Dlugosc: Longitude (approx. 17.0... for Wroclaw).
  - Ostatnia_Pozycja_Szerokosc: Latitude (approx. 51.1... for Wroclaw).
- Update Time (Data_Aktualizacji): ISO timestamp of the last GPS signal from the vehicle.
  - Observation: The first few records contain outdated timestamps (e.g., from 2024 or earlier months) and empty line names, meaning stale/inactive records will need to be filtered out during data cleaning.
- Other Fields:
  - Nr_Boczny: Fleet/side number of the vehicle (e.g., 0, 1, -1 for inactive entries).
  - Brygada: Brigade/shift identifier (often empty or None).
  - Nr_Rej: License plate number (frequently None).

Open Questions for Transport Data (?)
- How does pagination work on this endpoint (?page=2 or ?offset=100), and how many of the ~984 vehicles are actively transmitting today?
- What timezone is used in Data_Aktualizacji and harvested_at (UTC or local Europe/Warsaw)?


2. OPEN-METEO WEATHER API

- Endpoint: https://api.open-meteo.com/v1/forecast?latitude=51.1079&longitude=17.0385&hourly=temperature_2m,precipitation,weather_code,wind_speed_10m&timezone=UTC&forecast_days=1
- Structure: Returns metadata (latitude, longitude, elevation, timezone, timezone_abbreviation, utc_offset_seconds, hourly_units) and an hourly dictionary containing parallel arrays of equal length (24 values per day).
- Hourly Fields (hourly):
  - time: ISO datetime strings in UTC (YYYY-MM-DDTHH:MM), used to align weather data with vehicle timestamps.
  - temperature_2m: Air temperature at 2 meters (°C), useful for analyzing cold/heat effects on transit.
  - precipitation: Total hourly precipitation (mm), key field for checking rain and snow impact on delays and speeds.
  - weather_code: WMO weather condition code, useful for grouping weather states.
  - wind_speed_10m: Wind speed at 10 meters (km/h), secondary weather factor for strong winds.
- Note for Pipeline: Use explicit timezone=UTC in ingestion requests to match UTC timestamps across raw files and downstream analysis.

3. INGESTION & STORAGE DESIGN 
- Polling Cadence: Start with once per minute (1,440 requests/day) for transport to avoid overloading the API.
- Payload Size & Daily Estimate: ~42,626 bytes (~41.6 KB) per transport snapshot -> ~58.5 MB/day uncompressed at 1 req/min (before adding metadata or compression).
- Storage Format: Daily JSONL files (one JSON object per line with metadata: fetched_at_utc, source, http_status) instead of thousands of separate .json files.
- Freshness & Comparison Check (2026-12-15 snapshots):
  - vehicles_20261215_190748.json and vehicles_20261215_191005.json are byte-for-byte identical (matching SHA256 hash).
  - harvested_at range: 2026-12-11T15:32:13.014111+01:00 -> 2026-12-11T15:32:13.108145+01:00 (uses +01:00 offset, matching Europe/Warsaw winter time).
  - Max Data_Aktualizacji: 2026-12-11T15:32:09.323000.
  - Active entries (non-empty Nazwa_Linii): 54 in this snapshot.

4. WEEK 2 REVIEW 

- What clicked:
  - Checking raw JSONL files with pandas (inspect_raw.py) quickly catches bad lines, payload drift, and unexpected time gaps.
  - Keeping .env, data/, and logs/ out of Git via .gitignore keeps the repo clean.
  - Multi-interval polling (vehicles every minute, weather hourly) + RotatingFileHandler + clean Ctrl+C shutdown held up over ~4.5 hours with 0 errors.
- What's still unclear / next improvements:
  - Consolidate shared polling/retry boilerplate if more sources are added.
  - Decide on compression/archiving for older vehicles_*.jsonl files once multi-day runs start.
  - Later on, evaluate moving from manual laptop runs to a scheduled task or small VPS if 24/7 coverage becomes necessary.