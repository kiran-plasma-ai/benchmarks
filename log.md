# Log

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
