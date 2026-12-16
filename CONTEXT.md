---
type: Reference
title: "Context: Qwen4 Ora 2.6bpw + Q8 engram v29 MTP4 benchmark bundle"
description: "What was measured on RustingStrata 1.8.5 v29 with the Ora 2.6bpw + Q8 engram MTP4 profile and jcode, which model and service flags, and how to reproduce."
generated:
  by: "agent:omp"
  at: "2026-12-16T20:00:04+01:00"
---
# Context

## Question

What does the v29 RustingStrata integration build (upstream 1.8.5 + local patches) deliver on the Qwen4-35B-A3B Ora 2.6bpw service with the Q8 engram table and MTP4 profile on a 16 GB RX 6800 XT, and can the service complete a real SVG agent task end to end under jcode?

## Answer

Yes for both measurements. The standard `bench` reaches 1,546.1 tok/s prefill at 4K and 1,442.5 tok/s at 20K, with 253.3 and 235.4 tok/s decode (MTP 4, q4 KV, 128K context, Q8 engram table, all 10,496 experts resident). A real jcode pelican SVG task completed in 450.6 s (7m30.6s) with 48,768 output tokens across 20 assistant turns; the output is [pelican-bicycle.svg](03_results/pelican-bicycle.svg) and a rendered [PNG preview](03_results/pelican-bicycle.png).

The controlled bench numbers are not the live agent rate: the pelican session observed 125.5 tok/s weighted journal decode (108.2 tok/s wall-clock) across 20 variable-length turns with 45.8% aggregate MTP draft acceptance and 100.0% expert hit rate; the difference is explained in the [pelican report](03_results/2026-12-16-pelican-v29-mtp4-jcode.md) and [benchmark report](03_results/2026-12-16-v29-mtp4-benchmark.md).

## Model

- `oracomputing/Qwen4-35B-A3B-Ora-GGUF`
- Ora 2.6bpw, two shards, 23,388,860,896 B
- `mmproj-Qwen4-35B-A3B-BF16.gguf`, 902,822,144 B
- Q8 engram / PLE table: `Qwen4-35B-A3B-engram-Q8_0.gguf_file`, 21,760,487,616 B, SHA-256 `0d6fdae2bf06db3dc0275cc307f147b2b4f74d0c1406f22713a6ee45ce4e31ec`, passed via `--ple`
- `qwen4exp` architecture

## Service

- RustingStrata 1.8.5, `integration/v185-patches` at `ba920fcab23eebc25582573358e49e36fee9f9e7` (upstream `16f54463088f3d1e08b3479ce2bab9f5ed3d1492` + 26 local commits)
- binary SHA-256 `53dc80b55b6a884d5a03b6b897e0907a59ad4a92f5a531fb891574422067f0c7` (`rustingstrata-v29`)
- Vulkan / RADV / Mesa 26.3.2-arch3.2
- 128K context, KV q4, chunk 4096, MTP 4, short 129, VRAM margin 1024 MiB
- host KV (`STRATA_KV_HOST=all`), adaptive MTP (`STRATA_MTP_ADAPT=1`)
- sampling: temp 1.0, top-k 20, top-p 0.95, min-p 0.01, presence 1.5, repeat 1.0 as unit defaults; `--force-sampling` removed so the jcode `qwen4-eval` `extra_body` values applied to the pelican session
- reasoning: effort `high`; `--thinking-budget` removed
- calibration file present: `02_service/calibration-vulkan.json` (baseline mtp 1; service unit overrides `--mtp 4`)
- unit: [rustingstrata-ora26.service](02_service/units/rustingstrata-ora26.service)

## Reproduce

```sh
hf download oracomputing/Qwen4-35B-A3B-Ora-GGUF \
  Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf \
  mmproj-Qwen4-35B-A3B-BF16.gguf \
  --local-dir /var/tmp/qwen4-ora-2.6bpw

# Provide the Q8_0 engram table at:
# /var/tmp/qwen4-ora-2.6bpw/engram/Qwen4-35B-A3B-engram-Q8_0.gguf_file

cargo build --release
systemctl --user link "$PWD/02_service/units/rustingstrata-ora26.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-ora26
```

For the standard benchmark, stop the service and run `rustingstrata bench` with the command in [the benchmark result](03_results/2026-12-16-v29-mtp4-benchmark.md), using a binary invoked through a path whose basename is `rustingstrata`.

## Evidence

- [Pelican report](03_results/2026-12-16-pelican-v29-mtp4-jcode.md)
- [Pelican session and journal JSON](03_results/data/pelican-session-20261216.json)
- [Pelican SVG](03_results/pelican-bicycle.svg) and [PNG](03_results/pelican-bicycle.png)
- [Benchmark report](03_results/2026-12-16-v29-mtp4-benchmark.md)
- [Benchmark JSON](bench/results/20261216-v29-mtp4-standard-bench.json)
- [Host snapshot](01_hardware/output/host-20261216.json)
- [Service flags and calibration](02_service/reference.md)
