# Log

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
