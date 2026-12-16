---
type: Result
title: "Standard benchmark: Qwen4-35B-A3B Ora 2.6bpw + Q8 engram on RustingStrata 1.8.5 v29 (MTP4, full experts)"
description: "RustingStrata built-in bench at pp 512 / 4096 / 20000, tg 128, Vulkan, q4 KV, MTP 4, Q8 engram, all 10,496 experts resident on an RX 6800 XT."
generated:
  by: "agent:omp"
  at: "2026-12-16T20:00:04+01:00"
sources:
  - id: bench
    resource: "../bench/results/20261216-v29-mtp4-standard-bench.json"
    title: "strata.bench.v1 JSON result"
  - id: log
    resource: "../bench/results/20261216-v29-mtp4-standard-bench.log"
    title: "bench output log"
  - id: meta
    resource: "../bench/results/20261216-v29-mtp4-standard-bench.meta.json"
    title: "run configuration and command"
  - id: unit
    resource: "../02_service/units/rustingstrata-ora26.service"
    title: "service flags"
---
# Standard benchmark: Qwen4-35B-A3B Ora 2.6bpw + Q8 engram on RustingStrata 1.8.5 v29 (MTP4, full experts)

## Result

Measured with the RustingStrata built-in `bench` on the served model and flags: Vulkan, 128K context, q4 KV, chunk 4096, MTP 4, `--short 129`, `--vram-margin 1024`, 2 reps per prompt length, Q8 engram table via `--ple`, service stopped, all 10,496 experts resident.

| prompt length | prefill mean (min-max) tok/s | decode mean (min-max) tok/s |
|---:|---:|---:|
| 512 | 771.4 (636.4–906.4) | 267.7 (266.1–269.2) |
| 4,096 | 1,546.1 (1,545.9–1,546.2) | 253.3 (252.3–254.3) |
| 20,000 | 1,442.5 (1,437.8–1,447.2) | 235.4 (226.8–243.9) |

The pp 512 prefill has a wide min-max range across only two reps; the 4K and 20K prefill numbers are tight. Against the sibling v22 MTP4 bundle, the v29 4K/20K decode is 253.3/235.4 vs 255.4/247.5 tok/s and prefill is 1,546.1/1,442.5 vs 1,533.3/1,437.2 tok/s; this bundle additionally uses the Q8 engram table and upstream 1.8.5 rebase, and the 20K decode difference is ~4.9%.

## Controlled bench vs observational pelican rate

These are different measurements and should not be compared as if they were the same workload:

| measurement | decode rate | conditions |
|---|---:|---|
| built-in `bench`, pp 4K / 20K | 253.3 / 235.4 tok/s | greedy 128-token decode, fixed prompt lengths, 2 reps, MTP drafts accepted 612/614 (99.7%) |
| pelican session, service journal | **125.5 tok/s weighted** (per-request 74.8–221.7) | 48,768 output tokens over 388.52 s decode across 20 variable-length tool turns; MTP drafts accepted 31,556/68,932 (45.8%) |
| pelican session, wall clock | **108.2 tok/s** (48,768 / 450.6 s) | includes tool execution, prefill, and agent overhead |

The bench measures steady-state greedy decode on fixed-length prompts, where MTP acceptance stays at ~100%. The pelican run includes long varied assistant outputs and tool-call payloads, context growing from 11K to 39K, prefill work between turns, and lower MTP acceptance (45.8% aggregate). The 125.5 tok/s journal rate is the observational live decode rate; 108.2 tok/s is the end-to-end wall-clock rate. Details are in the [pelican report](2026-12-16-pelican-v29-mtp4-jcode.md).

## Engine and model state

| item | value |
|---|---|
| binary | `rustingstrata 1.8.5`, SHA-256 `53dc80b55b6a884d5a03b6b897e0907a59ad4a92f5a531fb891574422067f0c7` |
| source | `integration/v185-patches` at `ba920fca` (upstream `16f54463` + 26 local commits) |
| model | Ora 2.6bpw two shards, 23,388,860,896 B |
| engram | `Qwen4-35B-A3B-engram-Q8_0.gguf_file`, 21,760,487,616 B, supplied via `--ple` |
| experts | 10,496 / 10,496 resident, 0 misses, 0 swaps |
| expert hit rate | 100.0% |
| expert traffic | 294.8 MB/token |
| MTP drafts | 612 / 614 accepted (99.7%) |
| backend / GPU | Vulkan, AMD Radeon RX 6800 XT (RADV NAVI21) |
| context / KV | 131,072 tokens, q4 |
| chunk / MTP / short | 4096 / 4 / 129 |
| VRAM margin | 1024 MiB |

## Command

```sh
env STRATA_KV_HOST=all STRATA_MTP_ADAPT=1 STRATA_NO_UPDATE_CHECK=1 STRATA_VK_PRIORITY=low \
  rustingstrata bench \
  --model /var/tmp/qwen4-ora-2.6bpw/Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  --ple /var/tmp/qwen4-ora-2.6bpw/engram/Qwen4-35B-A3B-engram-Q8_0.gguf_file \
  --mmproj /var/tmp/qwen4-ora-2.6bpw/mmproj-Qwen4-35B-A3B-BF16.gguf \
  --gpu --backend vulkan \
  --ctx 131072 --kv q4 --chunk 4096 --mtp 4 --short 129 --vram-margin 1024 \
  --pp 512,4096,20000 --tg 128 --reps 2 \
  --json-out bench/results/20261216-v29-mtp4-standard-bench.json
```

The service was stopped for the run and restarted after it finished; no other RustingStrata or GPU benchmark client ran during the measurement. A previous run with 8,675/10,496 experts resident (another GPU client used ~4.3 GiB VRAM) was discarded; the saved run logs `GPU memory: 3310 MB ... plus 10496 of 10496 experts ... in 9432 MB`. Raw JSON is in [20261216-v29-mtp4-standard-bench.json](../bench/results/20261216-v29-mtp4-standard-bench.json); stdout is in [20261216-v29-mtp4-standard-bench.log](../bench/results/20261216-v29-mtp4-standard-bench.log).
