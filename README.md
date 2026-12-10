---
type: Benchmark
title: "RX 6800 XT: Qwen4-35B-A3B Ora 2.6bpw on RustingStrata Vulkan"
description: "Live and controlled performance for an image-capable Qwen4 MoE service on a 16 GB RX 6800 XT, with VRAM, cache, and loop caveats."
generated:
  by: "agent:omp"
  at: "2026-12-10T21:35:00+01:00"
sources:
  - id: live
    resource: "03_results/data/ora26-live-20261210.csv"
    title: "1,474 live requests exported from llm-visuals"
  - id: unit
    resource: "02_service/units/rustingstrata-ora26.service"
    title: "the measured service flags"
  - id: hardware
    resource: "01_hardware/output/host-20261210.json"
    title: "host snapshot"
---

# RX 6800 XT: Qwen4-35B-A3B Ora 2.6bpw on RustingStrata Vulkan

This repo records one working service: Qwen4-35B-A3B Ora 2.6bpw, its image projector, and RustingStrata 1.8.2 on Vulkan. The live traffic came from a coding agent, not a synthetic prompt set.

## Result

The service fits all 10,496 experts on the GPU at 128K context. It kept 15.9 to 16.0 GB of the card's 17.16 GB in use under load.

| item | value |
|---|---:|
| live requests | 1,474 |
| prompt tokens | 92,731,358 |
| prefix-cache hit rate | 97.1% |
| generated tokens | 378,391 |
| decode, median / p90 | 143.5 / 178.4 tok/s |
| prefill, median / p90 | 329.9 / 569.6 tok/s |
| cold prefill, 44 samples | 785.2 tok/s |
| cold decode, 44 samples | 108.6 tok/s |
| time to first token, median / p90 | 1.57 / 3.64 s |
| MTP draft acceptance, median | 75.5% |
| VRAM under live load | 16.03 / 17.16 GB |
| context | 131,072 tokens, KV q4 |

The median prompt was 63,919 tokens. The median completion was 145 tokens. See [the live report](03_results/2026-12-10-live-ora26.md) for distributions and method.

## Real-world readiness

The smoke set passed three ordinary tasks:

| task | result |
|---|---|
| Python code | `gcd` function, `finish=stop` |
| JSON output | `{"ok": true, "count": 3}`, `finish=stop` |
| image OCR | `VISION 42 OK` |

The live service handled coding-agent traffic with tool calls, long prompts, and image requests. It is not loop-certified. The database has no loop detector, and one 16,401-token completion ended with `finish=tool_calls`. Treat loop rate as unmeasured until a detector and replay corpus exist.

The current sampling profile follows the Ora thinking-mode card: temperature 1.0, top-p 0.95, top-k 20, min-p 0, presence penalty 0.0. The measured service had no calibration file, so engine defaults were used.

## Model and service

| item | value |
|---|---|
| model | `oracomputing/Qwen4-35B-A3B-Ora-GGUF` |
| quant | Ora 2.6bpw, two shards |
| model bytes | 23,388,860,896 |
| projector | `mmproj-Qwen4-35B-A3B-BF16.gguf` |
| projector bytes | 902,822,144 |
| engine | RustingStrata 1.8.2 |
| live binary SHA-256 | `ab2eb7dbde8802c12dece1d0038bc46772e37b3c2d5863f75e2c3eddad65e312` |
| backend | Vulkan, RADV, Mesa 26.3.1 |
| experts resident | 10,496 / 10,496 |
| KV cache | q4 |
| MTP | 4 |
| vision | enabled |

The unit is [rustingstrata-ora26.service](02_service/units/rustingstrata-ora26.service). It uses `--vram-margin 1024`, which leaves 1 GiB free for desktop spikes.

## Reproduce

```sh
hf download oracomputing/Qwen4-35B-A3B-Ora-GGUF \
  Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf \
  mmproj-Qwen4-35B-A3B-BF16.gguf \
  --local-dir /var/tmp/qwen4-ora-2.6bpw

cargo build --release
systemctl --user link "$PWD/02_service/units/rustingstrata-ora26.service"
```

The unit assumes `%h/src/RustingStrata` and the model at `/var/tmp/qwen4-ora-2.6bpw`. Adjust both paths before installing.

## Layout

```text
01_hardware/     GPU, driver, host snapshot
02_service/      flags and the systemd unit
03_results/      live data, CSV and readiness checks
_tools/          journal and database export helpers
```

## Caveats

- The live window is observational. Its traffic mix, cache hit rate, and context lengths changed over time.
- The median prefill includes cached prefixes. Use the cold subset for a conservative prefill number.
- The 16.4K-token tool-call response is not classified as a loop. The repo has no content logs, so it cannot be replayed.
- RustingStrata and the model can change independently. Pin the binary SHA and model files when comparing runs.
- The service had no calibration file. A calibrated run may change prefill settings.

Data: [CSV](03_results/data/ora26-live-20261210.csv). Summary: [JSON](03_results/data/summary-20261210.json). Raw host: [JSON](01_hardware/output/host-20261210.json).
