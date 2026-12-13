# Log

## 2026-12-13

- Benchmarked huihui abliterated ISTA IQ3_XXS with the RustingStrata
  Qwen4 Ora PLE shard. The shard-2 hash is
  `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`.
- Cold prefill, one run per row:
  | target | abliterated | Ora |
  |---|---:|---:|
  | 4K | 1439.1 | 1351.0 |
  | 32K | 1187.0 | 1127.6 |
  | 70K | 837.3 | 809.9 |
- 64-token decode with the same prompt:
  | target | abliterated | Ora |
  |---|---:|---:|
  | 4K | 91.6 | 110.7 |
  | 32K | 111.1 | 114.3 |
- Abliterated loaded 8,303 of 10,496 experts on GPU and left 2,193 on
  CPU. VRAM was 16.1-16.2 GB. Ora uses all experts and about 14.4 GB.
- Tight-VRAM abliterated run at `--vram-margin 256` loaded 10,143 of
  10,496 experts and used 16.83 GB. Prefill regressed to 1099.8 / 963.8 /
  720.9 tok/s at 4K / 32K / 70K, versus 1439.1 / 1187.0 / 837.3 at the
  1024 MB margin. Decode was unchanged: 90.3 / 114.3 tok/s.
- Conclusion: do not trade prefill workspace for the last experts. Keep
  the 1024 MB margin.
- Kept Ora live. The abliterated model is available but not deployed.
- Cleanup: kept one RustingStrata unit (`rustingstrata-iq2s`), one
  llama.cpp unit (`llama-server-inkling`), the Ora model, the Inkling
  reference, and the abliterated model. Other models and unit files were
  archived/removed.
- Inkling: the local GGUF hash matches the current unsloth file; no new
  Inkling GGUF update.

## 2026-12-12

- Added `bench/prefill.py`, which runs controlled OpenAI-compatible prefill
  measurements and writes CSV, JSONL, and metadata per run.
- Added `bench/README.md` with the cold-prefix, ABBA, parity, and acceptance
  rules.
- Stored a smoke run as `bench/results/20261212-script-smoke.*`. It verifies
  the runner and is not a configuration comparison: one 1,093-token cold
  prompt at 515.1 tok/s prefill.
- Ran calibration with the same 128K q4/host-KV service settings. Best
  profile: chunk 4096, mtp 1, short 129. The bounded calibration matrix only
  went to 2048 prompt tokens, so its chunk comparison did not cover long
  prompts.
- Ran an ABBA chunk test on cold 4K/32K/70K prompts with MTP4 and host KV:
  | target | chunk 2048 median | chunk 4096 median | gain |
  |---|---:|---:|---:|
  | 4K | 1296.4 | 1351.0 | +4.22% |
  | 32K | 1102.0 | 1127.6 | +2.32% |
  | 70K | 791.1 | 809.9 | +2.38% |
- Kept chunk 2048 in production: the long-prompt gain is below the 5%
  acceptance threshold, while chunk 4096 consumes the larger prefill buffer.
- Stored the raw ABBA CSVs/JSONL/metadata, summary, calibration report, and
  calibration profile under `bench/results/`.

## 2026-12-10

- Created this benchmark repo because `mdrecall` found no existing Ora 2.6 benchmark. The closest existing repo covers IQ2_S.
- Captured hardware while the service was live: RX 6800 XT, RADV/Mesa 26.3.1, 31 GiB RAM.
- Exported 1,474 requests for service PID 1823225 from `llm-visuals`.
- Recorded 97.1% prefix-cache reuse, 143.5 tok/s decode median, 329.9 tok/s prefill median, and 785.2 tok/s cold prefill.
- Recorded 75.5% median MTP acceptance.
- Ran readiness checks: Python gcd, exact JSON, image OCR.
- Open: no Ora calibration file. The service used defaults.
- Open: no loop detector. The 16,401-token tool-call response is unclassified.
- Open: compare calibrated cold prefill against this baseline.
