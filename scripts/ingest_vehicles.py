import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

TRANSPORT_URL = "https://api.open-data.cui.wroclaw.pl/od3-records/data/14"

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_RAW_DIR = BASE_DIR / "data" / "raw"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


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


def safe_raw_vehicles (payload: dict, output_dir: Path = DEFAULT_RAW_DIR)-> Path|None:
    if not payload:
        logger.warning("Empty payload received")
        return None
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    file_path = output_dir /f"vehicles_{timestamp}.json"
    try:
        with file_path.open( "w", encoding= "utf-8") as file:
            json.dump(payload, file, ensure_ascii= False, indent=2)
    except Exception as exc:
        logger.error("Failed to write data to %s : %s",file_path, exc)
        return None

    logger.info(f"Saved raw vehicles data to {file_path}")
    return file_path



if __name__ == '__main__' :
    data = fetch_vehicles(TRANSPORT_URL)
    if data is not None:
        saved_path = safe_raw_vehicles(data)
        print(f'Saved raw vehicles data to {saved_path}')