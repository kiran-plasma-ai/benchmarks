---
type: Result
title: "Standard benchmark: Qwen4-35B-A3B Ora 2.6bpw on RustingStrata 1.8.4 v22 (MTP4 tuned)"
description: "RustingStrata built-in bench at pp 512 / 4096 / 20000, tg 128, Vulkan, q4 KV, MTP 4 on an RX 6800 XT."
generated:
  by: "agent:omp"
  at: "2026-12-14T17:50:07+01:00"
sources:
  - id: bench
    resource: "../bench/results/20261214-v22-mtp4-standard-bench.json"
    title: "strata.bench.v1 JSON result"
  - id: log
    resource: "../bench/results/20261214-v22-mtp4-standard-bench.log"
    title: "bench output log"
  - id: meta
    resource: "../bench/results/20261214-v22-mtp4-standard-bench.meta.json"
    title: "run configuration and command"
  - id: unit
    resource: "../02_service/units/rustingstrata-ora26.service"
    title: "service flags"
---
# Standard benchmark: Qwen4-35B-A3B Ora 2.6bpw on RustingStrata 1.8.4 v22 (MTP4 tuned)

## Result

Measured with the RustingStrata built-in `bench` on the served model and flags: Vulkan, 128K context, q4 KV, chunk 4096, MTP 4, `--short 129`, `--vram-margin 1024`, 2 reps per prompt length.

| prompt length | prefill mean (min-max) tok/s | decode mean (min-max) tok/s |
|---:|---:|---:|
| 512 | 805.9 (707.9-903.9) | 268.6 (267.7-269.6) |
| 4,096 | 1,533.3 (1,530.1-1,536.6) | 255.4 (254.8-256.0) |
| 20,000 | 1,437.2 (1,434.7-1,439.7) | 247.5 (247.4-247.7) |

The pp 512 prefill has a wide min-max range across only two reps; the 4K and 20K prefill numbers are tight. Against the sibling v22 MTP1 bundle, decode rises from 172.2 / 159.1 / 155.4 to 268.6 / 255.4 / 247.5 tok/s (about 1.56-1.60x) while prefill is essentially unchanged (within ~0.5% at 4K and 20K).

## Controlled bench vs observational pelican rate

These are different measurements and should not be compared as if they were the same workload:

| measurement | decode rate | conditions |
|---|---:|---|
| built-in `bench`, pp 4K / 20K | 255.4 / 247.5 tok/s | greedy 128-token decode, fixed prompt lengths, 2 reps, MTP drafts accepted 612/612 (100.0%) |
| pelican session, service journal | **110.4 tok/s weighted** (per-request 92.2-208.7) | 31,283 output tokens over 283.45 s decode across 8 variable-length tool turns; MTP drafts accepted 20,749/41,967 (49.4%) |
| pelican session, wall clock | **97.8 tok/s** (31,283 / 319.9 s) | includes tool execution, prefill, and agent overhead |

The bench measures steady-state greedy decode on repetitive fixed-length prompts, where MTP acceptance stays at 100%. The pelican run includes long varied assistant outputs and tool-call payloads, context growing from 11K to 32K, prefill work between turns, and lower MTP acceptance (per-request range 40.3-92.5%). The 110.4 tok/s journal rate is the observational live decode rate; 97.8 tok/s is the end-to-end wall-clock rate. Details are in the [pelican report](2026-12-14-pelican-v22-mtp4-jcode.md).

## Engine and model state

| item | value |
|---|---|
| binary | `rustingstrata 1.8.4`, SHA-256 `386cd2a63d1b39d90703bf5961d00dd9370ae13a5e0d6e69d3bda3656f5b7a8e` |
| source | `integration/v184-engine` at `82afbc15` (upstream `ea248e2a` + local engine patches) |
| experts | 10,496 / 10,496 resident, 0 misses, 0 swaps |
| expert hit rate | 100.0% |
| expert traffic | 294.8 MB/token |
| MTP drafts | 612 / 612 accepted (100.0%) |
| backend / GPU | Vulkan, AMD Radeon RX 6800 XT (RADV NAVI21) |
| context / KV | 131,072 tokens, q4 |
| chunk / MTP / short | 4096 / 4 / 129 |
| VRAM margin | 1024 MiB |

## Command

```sh
env STRATA_KV_HOST=all STRATA_MTP_ADAPT=1 STRATA_NO_UPDATE_CHECK=1 STRATA_VK_PRIORITY=low \
  rustingstrata bench \
  --model /var/tmp/qwen4-ora-2.6bpw/Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  --mmproj /var/tmp/qwen4-ora-2.6bpw/mmproj-Qwen4-35B-A3B-BF16.gguf \
  --gpu --backend vulkan \
  --ctx 131072 --kv q4 --chunk 4096 --mtp 4 --short 129 --vram-margin 1024 \
  --pp 512,4096,20000 --tg 128 --reps 2 \
  --json-out bench/results/20261214-v22-mtp4-standard-bench.json
```

The service was stopped for the run and restarted after it finished; no other GPU clients ran during the measurement. Raw JSON is in [20261214-v22-mtp4-standard-bench.json](../bench/results/20261214-v22-mtp4-standard-bench.json); stdout is in [20261214-v22-mtp4-standard-bench.log](../bench/results/20261214-v22-mtp4-standard-bench.log).
