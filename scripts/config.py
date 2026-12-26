import json
import logging
import os
import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Any
from logging.handlers import RotatingFileHandler
import requests
from dotenv import load_dotenv
import time

REQUEST_TIMEOUT = 10
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_RAW_DIR = BASE_DIR / "data" / "raw"
load_dotenv(BASE_DIR / ".env")

LOGS_DIR = BASE_DIR / "logs"
LOG_FILE = LOGS_DIR/"collector.log"



def format_utc_timestamp(dt: datetime, fmt: str = TIMESTAMP_FORMAT) -> str:
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc)
    return dt.strftime(fmt)

def build_raw_filepath(prefix:str,dt:datetime,output_dir : Path = DEFAULT_RAW_DIR,fmt: str=TIMESTAMP_FORMAT) -> Path:
    ts = format_utc_timestamp(dt, fmt)
    return output_dir/f"{prefix}_{ts}.json"

def _get_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw.strip())


def _get_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return float(raw.strip())


TRANSPORT_URL = os.getenv(
    "TRANSPORT_URL",
    "https://api.open-data.cui.wroclaw.pl/od3-records/data/14",
)
METEO_URL = os.getenv(
    "METEO_URL",
    "https://api.open-meteo.com/v1/forecast?latitude=51.1079&longitude=17.0385&hourly=temperature_2m,precipitation,weather_code,wind_speed_10m&timezone=UTC&forecast_days=1",
)
OPEN_METEO_LAT = _get_float("OPEN_METEO_LAT", 51.1079)
OPEN_METEO_LON = _get_float("OPEN_METEO_LON", 17.0385)

_raw_dir = Path(os.getenv("RAW_DATA_DIR", "data/raw"))
RAW_DATA_DIR = _raw_dir if _raw_dir.is_absolute() else BASE_DIR / _raw_dir

VEHICLES_POLL_INTERVAL_SEC = _get_int("VEHICLES_POLL_INTERVAL_SEC", 60)
WEATHER_POLL_INTERVAL_SEC = _get_int("WEATHER_POLL_INTERVAL_SEC", 3600)
REQUEST_TIMEOUT_SEC = _get_int("REQUEST_TIMEOUT_SEC", 15)

def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_daily_jsonl_path(prefix: str, output_dir: Path = RAW_DATA_DIR) -> Path:
    day_utc = datetime.now(timezone.utc).strftime("%Y%m%d")
    return output_dir / f"{prefix}_{day_utc}.jsonl"


def append_jsonl(record: dict[str, Any], path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False)
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    return path


def wrap_response(
    source: str,
    http_status: int,
    payload: Any,
    fetched_at_utc: str | None = None,
) -> dict[str, Any]:
    return {
        "fetched_at_utc": fetched_at_utc or utc_now_iso(),
        "source": source,
        "http_status": http_status,
        "payload": payload,
    }

def setup_logging(level : int = logging.INFO)-> logging.Logger:
    pipeline_logger = logging.getLogger("wroclaw_pipeline")
    pipeline_logger.setLevel(level)
    pipeline_logger.propagate = False

    if pipeline_logger.handlers:
        return pipeline_logger

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s : %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(LOG_FILE,maxBytes = 1_000_000, backupCount=3, encoding ="utf-8",)
    file_handler.setFormatter(formatter)

    pipeline_logger.addHandler(console_handler)
    pipeline_logger.addHandler(file_handler)
    return pipeline_logger


logger = setup_logging()

def fetch_json_with_retries( url:str, timeout:int = REQUEST_TIMEOUT_SEC, max_attempts : int = 3,backoff_base : float = 1.0,) -> tuple[int | None, dict|list|None]:
    for attempt in range(1,max_attempts+1):
        try:
            response = requests.get(url, timeout = timeout)
            status = response.status_code

            if status != 200:
                logger.warning("Attempt %d/%d : HTTP %s for %s", attempt, max_attempts, status, url,
                )
            else:
                try:
                    payload = response.json()
                except ValueError as exc:
                    logger.warning("Attempt %d/%d : HTTP %s for %s", attempt, max_attempts, url, exc,)
                    payload = None

                if payload:
                    return status, payload
                logger.warning("Attempt %d/%d : HTTP %s for %s", attempt, max_attempts, url,)
        except requests.RequestException as exc:
            logger.warning("Attempt %d/%d : HTTP %s for %s", attempt, max_attempts, url, exc,)

        if attempt < max_attempts:
            sleep_sec = backoff_base * (2 ** (attempt-1))
            time.sleep(sleep_sec)

    logger.error("All %d attempts failed for %s", max_attempts, url)
    return None, None

