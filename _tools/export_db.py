#!/usr/bin/env python3
"""Export one llm-visuals service PID to CSV. Standard library only."""
import argparse
import csv
import datetime
import json
import sqlite3
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(Path.home() / ".local/share/llm-visuals/llm.db"))
    ap.add_argument("--pid", type=int, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "select * from requests where pid=? order by ended_ts", (args.pid,)
    ).fetchall()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "ended_iso", "pid", "model", "task", "prompt_tokens",
            "cached_tokens", "decoded_tokens", "ttft_s", "duration_s",
            "prefill_tps", "decode_tps", "peak_decode_tps",
        ])
        for r in rows:
            w.writerow([
                datetime.datetime.fromtimestamp(r["ended_ts"]).isoformat(),
                r["pid"], r["model"], r["id_task"], r["prompt_tokens"],
                r["cached_tokens"], r["decoded"], r["ttft_s"],
                r["duration_s"], r["avg_prefill_tps"],
                r["avg_decode_tps"], r["peak_decode_tps"],
            ])

    prompt = sum(r["prompt_tokens"] for r in rows)
    cached = sum(r["cached_tokens"] for r in rows)
    summary = {
        "requests": len(rows),
        "first": datetime.datetime.fromtimestamp(rows[0]["ended_ts"]).isoformat() if rows else None,
        "last": datetime.datetime.fromtimestamp(rows[-1]["ended_ts"]).isoformat() if rows else None,
        "prompt_tokens": prompt,
        "cached_tokens": cached,
        "cache_hit_pct": round(100 * cached / prompt, 2) if prompt else None,
        "decoded_tokens": sum(r["decoded"] for r in rows),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
