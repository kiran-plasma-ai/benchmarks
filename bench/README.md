# Prefill benchmark runner

`prefill.py` measures prefill on a running OpenAI-compatible RustingStrata server and writes the result immediately to CSV, JSONL, and a metadata file.

## Run

```sh
python3 bench/prefill.py \
  --label chunk2048 \
  --base-url http://127.0.0.1:8882 \
  --model qwen4-iq2s-rs \
  --targets 4096,32768,70000 \
  --reps 2 \
  --max-tokens 1 \
  --binary /path/to/rustingstrata \
  --unit ~/.config/systemd/user/rustingstrata-iq2s.service \
  --config-json '{"chunk":2048,"vram_margin":1024}'
```

Each invocation creates a new run named by UTC time and label:

```text
bench/results/<run-id>.csv
bench/results/<run-id>.jsonl
bench/results/<run-id>.meta.json
```

Rows are flushed as they complete. A failed request is stored with an `error` field and the process exits non-zero.

## Measurement rules

1. One service configuration per label. Change one variable between labels.
2. Use unique prompts for cold-prefix measurements. The runner adds a unique tag to every row.
3. Keep `max_tokens` small for prefill tests. `1` is enough unless decode is also being measured.
4. Run labels in ABBA order: A, B, B, A. Repeat at least twice.
5. Start each label from an idle service with no other clients.
6. Record the binary, unit, model, and config through the metadata arguments.
7. Compare only rows with matching `prompt_tokens` and `cached_tokens=0`.
8. Reject a change that does not preserve output parity, or that improves prefill by less than 5% at 32K and 70K.
9. Check VRAM from `/api/stats`; do not accept a change that violates the configured margin.
10. Keep controlled results separate from live `llm-visuals` observations.

## Fields

`prefill_tps` is the server-reported `timings.prompt_per_second`. `ttft_s` is server prefill time, not streamed client time-to-first-token. `wall_s` includes HTTP and generation. `cached_tokens` must be zero for a cold row.

Use `--instruction` with `--max-tokens` above 1 for a decode measurement. The default instruction asks for one word, which makes decode rates meaningless.

The script uses only the Python standard library. It does not start or stop a service.
