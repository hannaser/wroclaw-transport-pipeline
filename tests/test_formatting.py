from datetime import datetime, timezone, timedelta
from pathlib import Path

from scripts.config import format_utc_timestamp, build_raw_filepath


def test_timezone_convert() -> None:
    warsaw_dt = datetime(2026,12,22,19,32,33, tzinfo=timezone(timedelta(hours=1)))
    result = format_utc_timestamp(warsaw_dt, "%Y%d%m_%H%M%S")
    assert result == "20262212_183233"


def test_build_raw_filepath() -> None:
    dt = datetime(2026,12,22,19,32,33, tzinfo=timezone.utc)
    tmp_dir = Path("tmp_raw")
    ts_fmt = "%Y%m%d_%H%M%S"
    path = build_raw_filepath("weather", dt, output_dir = tmp_dir, fmt=ts_fmt)
    assert path == Path("tmp_raw/weather_20261222_193233.json")


