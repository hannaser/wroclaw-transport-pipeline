import time

from scripts.config import (
    METEO_URL,
    REQUEST_TIMEOUT_SEC,
    TRANSPORT_URL,
    VEHICLES_POLL_INTERVAL_SEC,
    WEATHER_POLL_INTERVAL_SEC,
    append_jsonl,
    build_daily_jsonl_path,
    fetch_json_with_retries,
    logger,
    wrap_response,
)


def collect_source(source: str, url: str, prefix: str) -> None:
    status_code, payload = fetch_json_with_retries(url, timeout=REQUEST_TIMEOUT_SEC)
    if payload is None or status_code is None:
        logger.error("Skipping JSONL write for %s due to failed fetch", source)
        return

    record = wrap_response(source=source, http_status=status_code, payload=payload)
    target = build_daily_jsonl_path(prefix)
    append_jsonl(record, target)
    logger.info("Saved %s record to %s", source, target)


def run_loop() -> None:
    last_weather_ts = 0.0
    logger.info(
        "Starting collector loop (vehicles=%ss, weather=%ss)",
        VEHICLES_POLL_INTERVAL_SEC,
        WEATHER_POLL_INTERVAL_SEC,
    )

    try:
        while True:
            now = time.monotonic()

            collect_source("open_vehicles", TRANSPORT_URL, "vehicles")

            if last_weather_ts == 0.0 or (now - last_weather_ts) >= WEATHER_POLL_INTERVAL_SEC:
                collect_source("open_meteo", METEO_URL, "weather")
                last_weather_ts = time.monotonic()

            time.sleep(VEHICLES_POLL_INTERVAL_SEC)
    except KeyboardInterrupt:
        logger.info("Collector loop stopped by user (Ctrl+C)")


if __name__ == "__main__":
    run_loop()