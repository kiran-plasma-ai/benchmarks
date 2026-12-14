---
type: Reference
title: "Context: Qwen4 Ora 2.6bpw v22 MTP4 benchmark bundle"
description: "What was measured on RustingStrata 1.8.4 v22 with the MTP4/small-quant profile and jcode, which model and service flags, and how to reproduce."
generated:
  by: "agent:omp"
  at: "2026-12-14T17:50:07+01:00"
---
# Context

## Question

What does the v22 RustingStrata integration build deliver on the Qwen4-35B-A3B Ora 2.6bpw service with MTP4 and the small-quant sampling profile on a 16 GB RX 6800 XT, and can the service complete a real SVG agent task end to end under jcode?

## Answer

Yes for both measurements. The standard `bench` reaches 1,533 tok/s prefill at 4K and 1,437 tok/s at 20K, with 255 and 248 tok/s decode (MTP 4, q4 KV, 128K context, all 10,496 experts resident). A real jcode pelican SVG task completed in 5m20s with 31,283 output tokens across 8 assistant turns; the output is [pelican-bicycle.svg](03_results/pelican-bicycle.svg) and a rendered [PNG preview](03_results/pelican-bicycle.png).

MTP4 raises decode about 1.56-1.60x over the sibling v22 MTP1 bundle while prefill stays within ~0.5% at 4K/20K. The controlled bench numbers are not the live agent rate: the pelican session observed 110.4 tok/s weighted journal decode (97.8 tok/s wall-clock) across 8 variable-length turns with 49.4% aggregate MTP draft acceptance; the difference is explained in the [pelican report](03_results/2026-12-14-pelican-v22-mtp4-jcode.md) and [benchmark report](03_results/2026-12-14-v22-mtp4-benchmark.md).

## Model

- `oracomputing/Qwen4-35B-A3B-Ora-GGUF`
- Ora 2.6bpw, two shards, 23,388,860,896 B
- `mmproj-Qwen4-35B-A3B-BF16.gguf`, 902,822,144 B
- `qwen4exp` architecture

## Service

- RustingStrata 1.8.4, `integration/v184-engine` at `82afbc15` (upstream `ea248e2a` + local engine patches)
- binary SHA-256 `386cd2a63d1b39d90703bf5961d00dd9370ae13a5e0d6e69d3bda3656f5b7a8e`
- Vulkan / RADV / Mesa 26.3.2-arch3.2
- 128K context, KV q4, chunk 4096, MTP 4, short 129, VRAM margin 1024 MiB
- host KV (`STRATA_KV_HOST=all`), adaptive MTP (`STRATA_MTP_ADAPT=1`)
- sampling: temp 1.0, top-k 20, top-p 0.95, min-p 0.01, presence penalty 1.5, repeat penalty 1.0, force sampling
- reasoning: effort `high`, thinking budget 8192
- calibration file present: `02_service/calibration-vulkan.json` (baseline mtp 1; service unit overrides `--mtp 4`)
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

For the standard benchmark, stop the service and run `rustingstrata bench` with the command in [the benchmark result](03_results/2026-12-14-v22-mtp4-benchmark.md), using a binary invoked through a path whose basename is `rustingstrata`.

## Evidence

- [Pelican report](03_results/2026-12-14-pelican-v22-mtp4-jcode.md)
- [Pelican session and journal JSON](03_results/data/pelican-session-20261214.json)
- [Pelican SVG](03_results/pelican-bicycle.svg), [HTML](03_results/pelican-bicycle.html), and [PNG](03_results/pelican-bicycle.png)
- [Benchmark report](03_results/2026-12-14-v22-mtp4-benchmark.md)
- [Benchmark JSON](bench/results/20261214-v22-mtp4-standard-bench.json)
- [Host snapshot](01_hardware/output/host-20261214.json)
- [Service flags and calibration](02_service/reference.md)
