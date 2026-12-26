import json
from scripts.config import append_jsonl, wrap_response

def test_append_jsonl_creats_dirs_and_appends_valid_lines(tmp_path):
    target = tmp_path / "nested" / "vehicles_20261226.jsonl"
    r1 = wrap_response(
        source="open_vehicles",
        http_status=200,
        payload={"route": "70", "note": "test"},
        fetched_at_utc="2026-12-26T22:00:00+00:00",
    )

    append_jsonl(r1, target)

    r2 = wrap_response(
        source="open_vehicles",
        http_status=200,
        payload={"route": "70", "note": "second line"},
        fetched_at_utc="2026-12-26T22:01:00+00:00",
    )
    append_jsonl(r2, target)

    lines = target.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2

    parsed = [json.loads(line) for line in lines]
    assert parsed[0]["payload"]["note"] == "test"
    assert parsed[1]["source"] == "open_vehicles"
    assert parsed[1]["http_status"] == 200
    assert set(parsed[0].keys()) == {"fetched_at_utc", "source", "http_status", "payload"}

