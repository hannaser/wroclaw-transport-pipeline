import logging
from pathlib import Path
from datetime import datetime, timezone

import requests

TRANSPORT_URL = "https://api.open-data.cui.wroclaw.pl/od3-records/data/14"
METEO_URL="https://api.open-meteo.com/v1/forecast?latitude=51.1079&longitude=17.0385&hourly=temperature_2m,precipitation,weather_code,wind_speed_10m&timezone=UTC&forecast_days=1"
REQUEST_TIMEOUT = 10
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_RAW_DIR = BASE_DIR / "data" / "raw"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def format_utc_timestamp(dt: datetime, fmt: str = TIMESTAMP_FORMAT) -> str:
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc)
    return dt.strftime(fmt)

def build_raw_filepath(prefix:str,dt:datetime,output_dir : Path = DEFAULT_RAW_DIR,fmt: str=TIMESTAMP_FORMAT) -> Path:
    ts = format_utc_timestamp(dt, fmt)
    return output_dir/f"{prefix}_{ts}.json"

