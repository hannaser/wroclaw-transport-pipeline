from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

def load_jsonl(path: Path) -> pd.DataFrame:
    rows : list[dict] = []
    bad_lines = 0

    with path.open("r", encoding = "utf-8") as f:
        for line in f:
            line = line.strip()
            if not line :
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                bad_lines += 1
                continue


            payload = rec.get("payload")
            payload_bytes = len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
            rows.append(
                {
                    "fetched_at_utc": rec.get("fetched_at_utc"),
                    "source": rec.get("source"),
                    "http_status": rec.get("http_status"),
                    "payload_is_none":payload is None,
                    "payload_bytes": payload_bytes,
                }
            )
    df = pd.DataFrame(rows)
    if not df.empty:
        df["fetched_at"] = pd.to_datetime(df["fetched_at_utc"], utc=True, errors = "coerce")
        df = df.sort_values("fetched_at").reset_index(drop = True)
        df["gap_sec"] = df["fetched_at"].diff().dt.total_seconds()
    df.attrs["bad_lines"] = bad_lines
    return df


def summarize_file(path: Path, gap_threshold_sec: float) -> None:
    df = load_jsonl(path)
    print(f"\n- {path} -")
    bad_lines = df.attrs.get("bad_lines", 0)
    if df.empty:
        print(f"Empty or unreadable file (bad JSON lines:{bad_lines})")
        return

    total = len(df)
    failed = int((df["http_status"] != 200).sum() + df["payload_is_none"].sum()+bad_lines)
    avg_bytes = df["payload_bytes"].mean()

    print(f"Total records: {total} | Failed/bad: {failed} | Avg payload: {avg_bytes:.0f} B")
    print(f"Time range: {df['fetched_at'].min()} -> {df['fetched_at'].max()}")

    gaps = df[df["gap_sec"] > gap_threshold_sec][["fetched_at","gap_sec"]]
    if gaps.empty:
        print(f"Gaps > {gap_threshold_sec:.0f}s: none")
    else:
        print(f"Gaps > {gap_threshold_sec:.0f}s ({len(gaps)}):")
        for _, row in gaps.iterrows():
            print(f"  - {row['fetched_at']} (+{row['gap_sec']:.1f}s)")

def main() -> None:
    parser = argparse.ArgumentParser(description = "Inspect collected JSONL files with pandas.")
    parser.add_argument(
        "files",
        nargs = "*",
        type = Path,
        help = "Path to .jsonl files (defaults to data/raw/*.jsonl",
    )
    parser.add_argument(
        "--gap-threshold",
        type = float,
        default = 180.0,
        help = "Highlight gaps between records exceeding this many seconds",
    )
    args = parser.parse_args()

    paths = args.files or sorted(Path("data/raw").glob("*.jsonl"))
    if not paths:
        print("No JSONL files found.")
        return

    for p in paths:
        summarize_file(p, args.gap_threshold)


if __name__ == "__main__":
    main()


