# Standard benchmark runner

This bundle uses RustingStrata's built-in `bench` command. The Inkling 2 path loads the model, LoRA adapter and projector, runs one untimed warm-up prefill, then measures `--pp` prompt depths with greedy decode of `--tg` tokens at each depth. It writes a human log and a machine-readable `strata.bench.v1` JSON file.

## Run

Stop the Inkling service first so nothing else holds VRAM, then run from the repo root:

```sh
env STRATA_DS_PF_TOKENS=512 STRATA_NO_UPDATE_CHECK=1 STRATA_VK_PRIORITY=low \
  rustingstrata bench \
  --model $HOME/models/inkling2/Inkling-2-Mini-UD-Q3_K_XL.gguf \
  --lora $HOME/models/inkling2/Inkling-2-Mini-pi-adapted-lora-F16.gguf \
  --mmproj $HOME/models/inkling2/mmproj-Inkling-2-Mini-Q8_0.gguf \
  --gpu --backend vulkan \
  --ctx 131072 --kv q4 --chunk 512 --vram-margin 1024 \
  --pp 512,4096,20000 --tg 128 --reps 2 \
  --json-out bench/results/20261214-v21-standard-bench.json
```

Restart the service afterwards.

## Measurement notes

- `STRATA_DS_PF_TOKENS=512` is the effective prefill-chunk control for Inkling 2; the Inkling2 bench writer records a hardcoded `"chunk": 1` in the JSON metadata even when `--chunk 512` is passed. The service unit uses the same env and chunk value.
- The bench uses one untimed warm-up prefill before the timed reps.
- The JSON expert block reports 9,216 / 9,216 resident, 100.0% hit rate, 0 misses, 0 swaps; `bytes_per_token` is 0.0 because that metric is not populated on the Inkling2 bench path. The log reports 0 expert-cache slots for the slab-resident path.
- One configuration per run; change one variable at a time.
- No other GPU clients while benchmarking; stop the service.
- Record binary SHA, source commit, model files, flags, and environment in `*.meta.json`.
- Keep raw JSON and stdout per run; do not overwrite previous runs.

## Files

- [results/20261214-v21-standard-bench.json](results/20261214-v21-standard-bench.json)
- [results/20261214-v21-standard-bench.log](results/20261214-v21-standard-bench.log)
- [results/20261214-v21-standard-bench.meta.json](results/20261214-v21-standard-bench.meta.json)

`_tools/tps.py` parses RustingStrata `done:` journal lines into per-request rates for session or live-traffic accounting.
