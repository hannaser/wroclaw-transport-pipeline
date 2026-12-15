import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

METEO_URL="https://api.open-meteo.com/v1/forecast?latitude=51.1079&longitude=17.0385&hourly=temperature_2m,precipitation,weather_code,wind_speed_10m&timezone=UTC&forecast_days=1"


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_RAW_DIR = BASE_DIR / "data" / "raw"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def fetch_weather(url: str = METEO_URL, timeout: int = 10) -> dict | None:
    try:
        response = requests.get(url, timeout=timeout)
    except requests.exceptions.Timeout:
        logger.error("Request timed out after %s seconds for URL: %s", timeout, url)
        return None
    except requests.exceptions.RequestException as exc:
        logger.error("HTTP request failed for URL %s: %s", url, exc)
        return None

    if response.status_code != 200:
        logger.error("Unexpected status code %s for URL %s: %s", response.status_code, url, response.text)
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


def safe_raw_weather (payload: dict, output_dir: Path = DEFAULT_RAW_DIR)-> Path|None:
    if not payload:
        logger.warning("Empty payload received")
        return None
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    file_path = output_dir /f"weather_{timestamp}.json"
    try:
        with file_path.open( "w", encoding= "utf-8") as file:
            json.dump(payload, file, ensure_ascii= False, indent=2)
    except Exception as exc:
        logger.error("Failed to write data to %s : %s",file_path, exc)
        return None

    logger.info(f"Saved raw weather data to {file_path}")
    return file_path



if __name__ == '__main__' :
    data = fetch_weather(METEO_URL)
    if data is not None:
        saved_path = safe_raw_weather(data)
        print(f'Saved raw weather data to {saved_path}')