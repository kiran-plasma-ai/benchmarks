---
type: Reference
title: "Context: Qwen4 Ora 2.6bpw v21 benchmark bundle"
description: "What was measured on RustingStrata 1.8.4 v21, which model and service flags, and how to reproduce."
generated:
  by: "agent:omp"
  at: "2026-12-14T13:44:12+01:00"
---
# Context

## Question

What does the v21 RustingStrata integration build deliver on the Qwen4-35B-A3B Ora 2.6bpw service on a 16 GB RX 6800 XT, and can the service complete a real SVG agent task end to end?

## Answer

Yes for both measurements. The standard `bench` reaches 1,534 tok/s prefill at 4K and 1,436 tok/s at 20K, with 159 and 157 tok/s decode (MTP 1, q4 KV, 128K context, all 10,496 experts resident). A real pelican SVG task completed in 7m50s with 47,461 output tokens across 7 task assistant turns; the output is [pelican-bicycle.svg](03_results/pelican-bicycle.svg) and a rendered [PNG preview](03_results/pelican-bicycle.png).

The run is not loop-certified. The first pelican task turn hit the 16,384-token output limit in thinking only; a retry then wrote and repaired the SVG.

## Model

- `oracomputing/Qwen4-35B-A3B-Ora-GGUF`
- Ora 2.6bpw, two shards, 23,388,860,896 B
- `mmproj-Qwen4-35B-A3B-BF16.gguf`, 902,822,144 B
- `qwen4exp` architecture

## Service

- RustingStrata 1.8.4, `integration/v184-engine` at `f53261e4` (upstream `ea248e2a` + local engine patches)
- binary SHA-256 `2e67fc2f6a595452f9e3934231e4b4cb904bf53dd7e573bed8d310ee0f449250`
- Vulkan / RADV / Mesa 26.3.2-arch3.2
- 128K context, KV q4, chunk 4096, MTP 1, short 129, VRAM margin 1024 MiB
- host KV (`STRATA_KV_HOST=all`), adaptive MTP (`STRATA_MTP_ADAPT=1`)
- calibration file present: `02_service/calibration-vulkan.json`
- unit: [rustingstrata-ora26.service](02_service/units/rustingstrata-ora26.service)

## Reproduce

```sh
hf download oracomputing/Qwen4-35B-A3B-Ora-GGUF \
  Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf \
  mmproj-Qwen4-35B-A3B-BF16.gguf \
  --local-dir /var/tmp/qwen4-ora-2.6bpw

cargo build --release
systemctl --user link "$PWD/02_service/units/rustingstrata-ora26.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-ora26
```

For the standard benchmark, stop the service and run `rustingstrata bench` with the command in [the benchmark result](03_results/2026-12-14-v21-benchmark.md), using a binary invoked through a path whose basename is `rustingstrata`.

## Evidence

- [Pelican report](03_results/2026-12-14-pelican-v21.md)
- [Pelican session and journal JSON](03_results/data/pelican-session-20261214.json)
- [Pelican SVG](03_results/pelican-bicycle.svg) and [PNG](03_results/pelican-bicycle.png)
- [Benchmark report](03_results/2026-12-14-v21-benchmark.md)
- [Benchmark JSON](bench/results/20261214-v21-standard-bench.json)
- [Host snapshot](01_hardware/output/host-20261214.json)
- [Service flags and calibration](02_service/reference.md)
