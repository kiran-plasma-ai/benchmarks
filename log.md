# Log

## 2026-12-12

- Added `bench/prefill.py`, which runs controlled OpenAI-compatible prefill
  measurements and writes CSV, JSONL, and metadata per run.
- Added `bench/README.md` with the cold-prefix, ABBA, parity, and acceptance
  rules.
- Stored a smoke run as `bench/results/20261212-script-smoke.*`. It verifies
  the runner and is not a configuration comparison: one 1,093-token cold
  prompt at 515.1 tok/s prefill.
- Open: run the calibrated and chunk-size matrix with repeat/ABBA ordering.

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
