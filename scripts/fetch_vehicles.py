import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

from scripts.config import (
    DEFAULT_RAW_DIR,
    TRANSPORT_URL,
    REQUEST_TIMEOUT,
    REQUEST_TIMEOUT_SEC,
    TIMESTAMP_FORMAT,
    append_jsonl,
    build_daily_jsonl_path,
    build_raw_filepath,
    format_utc_timestamp,
    logger,
    wrap_response,
    fetch_json_with_retries,
)
def fetch_vehicles(url: str = TRANSPORT_URL, timeout: int = 10) -> dict | None:
    try:
        response = requests.get(url, timeout=timeout)
    except requests.exceptions.Timeout:
        logger.error("Request timed out after %s seconds for URL: %s", timeout, url)
        return None
    except requests.exceptions.RequestException as exc:
        logger.error("HTTP request failed for URL %s: %s", url, exc)
        return None

    if response.status_code != 200:
        logger.error("Unexpected status code %s for URL: %s", response.status_code, url)
        return None

    try:
        payload = response.json()
    except ValueError as exc:
        logger.error("Failed to decode JSON response from %s: %s", url, exc)
        return None

    if not payload:
        logger.warning("Empty JSON payload received from %s", url)
        return None

    return payload


def save_raw_vehicles (payload: dict, output_dir: Path = DEFAULT_RAW_DIR)-> Path|None:
    if not payload:
        logger.warning("Empty payload received")
        return None
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = build_raw_filepath("vehicles",datetime.now(timezone.utc))
    try:
        with file_path.open( "w", encoding= "utf-8") as file:
            json.dump(payload, file, ensure_ascii= False, indent=2)
    except Exception as exc:
        logger.error("Failed to write data to %s : %s",file_path, exc)
        return None

    logger.info("Saved raw vehicles data to %s",file_path)
    return file_path



if __name__ == '__main__' :
    status_code, payload = fetch_json_with_retries(
        TRANSPORT_URL,
        timeout=REQUEST_TIMEOUT_SEC,
    )

    if payload is None or status_code is None:
        logger.error("Skipping JSONL write for open_vehicles due to failde fetch")
    else:
        record = wrap_response(
            source="open_vehicles",
            http_status=status_code,
            payload=payload,
        )
        target_path = build_daily_jsonl_path("vehicles")
        append_jsonl(record, target_path)
        logger.info(f"Saved vehicles record to %s", target_path)