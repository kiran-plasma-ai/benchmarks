# Standard benchmark runner

This bundle uses RustingStrata's built-in `bench` command, which loads the model directly, prefills the requested prompt lengths, then greedily decodes `--tg` tokens at each depth. It writes a human log and a machine-readable `strata.bench.v1` JSON file.

## Run

Stop the service first so nothing else holds VRAM, then run from the repo root:

```sh
env STRATA_DS_PF_TOKENS=512 STRATA_NO_UPDATE_CHECK=1 STRATA_VK_PRIORITY=low \
  rustingstrata-v22 bench \
  --model $HOME/models/inkling2/Inkling-2-Mini-UD-Q3_K_XL.gguf \
  --lora $HOME/models/inkling2/Inkling-2-Mini-pi-adapted-lora-F16.gguf \
  --mmproj $HOME/models/inkling2/mmproj-Inkling-2-Mini-Q8_0.gguf \
  --gpu --backend vulkan \
  --ctx 131072 --kv q4 --chunk 512 --vram-margin 1024 \
  --pp 512,4096,20000 --tg 128 --reps 2 \
  --json-out bench/results/20261214-v22-standard-bench.json
```

Restart the service afterwards.

## Measurement rules

1. One configuration per run; change one variable between runs.
2. No other GPU clients while benchmarking; stop the service.
3. Record the binary SHA-256, source commit, model files, flags, and environment in `*.meta.json` (see [results/20261214-v22-standard-bench.meta.json](results/20261214-v22-standard-bench.meta.json)).
4. Keep raw JSON and stdout per run; do not overwrite previous runs.
5. Use at least 2 reps; prefer more for pp 512 where startup jitter is visible.
6. Use `--json-out` and preserve the `strata.bench.v1` file next to the report.
7. Keep controlled benchmark numbers separate from the single-session pelican task result.
8. The Inkling2 bench path writes a hardcoded JSON `chunk=1`; the effective prefill chunk is 512 via `STRATA_DS_PF_TOKENS=512`.

## Files

- [results/20261214-v22-standard-bench.json](results/20261214-v22-standard-bench.json)
- [results/20261214-v22-standard-bench.log](results/20261214-v22-standard-bench.log)
- [results/20261214-v22-standard-bench.meta.json](results/20261214-v22-standard-bench.meta.json)

`_tools/tps.py` parses RustingStrata `done:` journal lines into per-request rates for session or live-traffic accounting.
