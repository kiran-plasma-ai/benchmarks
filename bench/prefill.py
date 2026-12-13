#!/usr/bin/env python3
"""Controlled prefill benchmark for an OpenAI-compatible RustingStrata server.

Every invocation writes a new CSV and JSONL file plus metadata. The prompt is
unique per row, so a row is a cold-prefix measurement unless the server ignores
the tag. Use one label per service configuration and compare labels offline.

Example:
    python3 bench/prefill.py --label chunk2048 --model qwen4-iq2s-rs \
        --targets 4096,32768,70000 --reps 2 --max-tokens 1 \
        --binary /path/rustingstrata \
        --unit ~/.config/systemd/user/rustingstrata-iq2s.service
"""

import argparse
import csv
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

WORDS = (
    "the quick brown fox jumps over the lazy dog and keeps a steady pace "
    "through the quiet valley while the long benchmark prompt grows"
).split()


def sha256_file(path: str | None) -> str | None:
    if not path:
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def get_json(url: str, timeout: float) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def post_chat(base_url: str, payload: dict, timeout: float) -> tuple[dict, float, float]:
    started = time.monotonic()
    req = urllib.request.Request(
        base_url.rstrip("/") + "/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.load(resp)
    return body, time.monotonic() - started, started


def make_prompt(target_words: int, tag: str, instruction: str) -> str:
    # Repeating the same body keeps configurations comparable. The unique tag
    # at the front prevents the server's prefix cache from satisfying the row.
    body = " ".join(WORDS[i % len(WORDS)] for i in range(target_words))
    return (
        f"Benchmark tag {tag}. Read the context. {instruction}\n"
        f"{body}\nEnd of context. {instruction}"
    )


def stats(base_url: str, timeout: float) -> dict:
    try:
        d = get_json(base_url.rstrip("/") + "/api/stats", timeout)
    except Exception:
        return {}
    return {
        "vram_used": d.get("vram", [None, None])[0] if isinstance(d.get("vram"), list) else None,
        "vram_total": d.get("vram", [None, None])[1] if isinstance(d.get("vram"), list) else None,
        "state": d.get("state"),
        "slots": d.get("slots"),
        "experts": d.get("experts"),
        "draft_kind": d.get("draft_kind"),
        "ctx": d.get("ctx"),
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-url", default="http://127.0.0.1:8882")
    p.add_argument("--model", default="qwen4-iq2s-rs")
    p.add_argument("--label", required=True, help="service/configuration label")
    p.add_argument("--targets", default="4096,32768,70000", help="comma-separated word targets")
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--max-tokens", type=int, default=1)
    p.add_argument("--instruction", default="Reply with the single word ready.")
    p.add_argument("--timeout", type=float, default=1800.0)
    p.add_argument("--out-dir", default="bench/results")
    p.add_argument("--run-id", default=None)
    p.add_argument("--config-json", default="{}", help="arbitrary configuration JSON for provenance")
    p.add_argument("--binary", default=None, help="engine binary to hash")
    p.add_argument("--unit", default=None, help="systemd unit file to hash")
    args = p.parse_args()

    targets = [int(x) for x in args.targets.split(",") if x.strip()]
    if not targets:
        p.error("--targets is empty")
    if args.reps < 1:
        p.error("--reps must be positive")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    run_id = args.run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + args.label
    stem = out_dir / run_id
    csv_path = stem.with_suffix(".csv")
    jsonl_path = stem.with_suffix(".jsonl")
    meta_path = stem.with_suffix(".meta.json")

    try:
        config = json.loads(args.config_json)
    except json.JSONDecodeError as e:
        p.error(f"--config-json: {e}")

    binary_sha = sha256_file(args.binary)
    unit_sha = sha256_file(args.unit)
    meta = {
        "run_id": run_id,
        "label": args.label,
        "started": datetime.now(timezone.utc).isoformat(),
        "base_url": args.base_url,
        "model": args.model,
        "targets": targets,
        "reps": args.reps,
        "max_tokens": args.max_tokens,
        "instruction": args.instruction,
        "config": config,
        "binary": args.binary,
        "binary_sha256": binary_sha,
        "unit": args.unit,
        "unit_sha256": unit_sha,
        "protocol": {
            "cold_prefix": "unique tag per row",
            "metric": "server timings.prompt_per_second",
            "ttft_s": "server timings.prompt_ms / 1000",
            "ordering": "caller runs ABBA across labels; rows are single configuration",
        },
        "initial_stats": stats(args.base_url, min(args.timeout, 30)),
    }
    meta_path.write_text(json.dumps(meta, indent=2) + "\n")

    fields = [
        "run_id", "label", "rep", "target_words", "prompt_sha256", "prompt_tokens",
        "cached_tokens", "predicted_tokens", "prefill_tps", "decode_tps", "ttft_s",
        "wall_s", "finish_reason", "content_len", "vram_used", "vram_total",
        "slots", "experts", "state", "error",
    ]
    csv_file = csv_path.open("w", newline="")
    writer = csv.DictWriter(csv_file, fieldnames=fields)
    writer.writeheader()
    csv_file.flush()
    jsonl = jsonl_path.open("w")

    failures = 0
    try:
        for rep in range(args.reps):
            for target in targets:
                tag = f"{run_id}-r{rep}-t{target}"
                prompt = make_prompt(target, tag, args.instruction)
                payload = {
                    "model": args.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": args.max_tokens,
                    "temperature": 0,
                    "reasoning_effort": "none",
                    "stream": False,
                }
                row = {
                    "run_id": run_id, "label": args.label, "rep": rep,
                    "target_words": target,
                    "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                    "error": "",
                }
                try:
                    body, wall, _ = post_chat(args.base_url, payload, args.timeout)
                    usage = body.get("usage") or {}
                    timings = body.get("timings") or {}
                    choice = (body.get("choices") or [{}])[0]
                    message = choice.get("message") or {}
                    content = message.get("content") or ""
                    row.update({
                        "prompt_tokens": usage.get("prompt_tokens"),
                        "cached_tokens": ((usage.get("prompt_tokens_details") or {}).get("cached_tokens")),
                        "predicted_tokens": usage.get("completion_tokens"),
                        "prefill_tps": timings.get("prompt_per_second"),
                        "decode_tps": timings.get("predicted_per_second"),
                        "ttft_s": (timings.get("prompt_ms") / 1000.0) if timings.get("prompt_ms") is not None else None,
                        "wall_s": wall,
                        "finish_reason": choice.get("finish_reason"),
                        "content_len": len(content),
                    })
                except Exception as e:
                    failures += 1
                    row["error"] = f"{type(e).__name__}: {e}"
                row.update({k: v for k, v in stats(args.base_url, min(args.timeout, 20)).items() if k in ("vram_used", "vram_total", "slots", "experts", "state")})
                writer.writerow(row)
                csv_file.flush()
                jsonl.write(json.dumps(row, ensure_ascii=False) + "\n")
                jsonl.flush()
                print(
                    f"{args.label} rep={rep} target={target} prompt={row.get('prompt_tokens')} "
                    f"cached={row.get('cached_tokens')} prefill={row.get('prefill_tps')} "
                    f"decode={row.get('decode_tps')} wall={row.get('wall_s')}"
                    + (f" error={row['error']}" if row["error"] else ""),
                    flush=True,
                )
    finally:
        csv_file.close()
        jsonl.close()

    print(f"wrote {csv_path}")
    print(f"wrote {jsonl_path}")
    print(f"wrote {meta_path}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
