---
type: Reference
title: "Service: Qwen4-35B-A3B Ora 2.6bpw + Q8 engram on RustingStrata 1.8.5 v29 (MTP4, full experts)"
description: "Model files, Q8 engram table, engine binary and patches, MTP4/sampling profile, calibration, vision projector, and systemd flags."
generated:
  by: "agent:omp"
  at: "2026-12-16T20:00:04+01:00"
sources:
  - id: unit
    resource: "units/rustingstrata-ora26.service"
    title: "sanitized copy of the measured service unit"
  - id: cal
    resource: "calibration-vulkan.json"
    title: "calibration profile for this model and GPU"
  - id: bench
    resource: "../bench/results/20261216-v29-mtp4-standard-bench.json"
    title: "standard benchmark result"
---
# Service

## Model and engram table

Source: [oracomputing/Qwen4-35B-A3B-Ora-GGUF](https://huggingface.co/oracomputing/Qwen4-35B-A3B-Ora-GGUF)

| file | bytes |
|---|---:|
| `Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf` | 11,868,602,656 |
| `Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf` | 11,520,258,240 |
| `mmproj-Qwen4-35B-A3B-BF16.gguf` | 902,822,144 |
| `engram/Qwen4-35B-A3B-engram-Q8_0.gguf_file` (Q8 engram/PLE table) | 21,760,487,616 |

Both model shards must stay together. The second shard carries `per_layer_token_embd.weight`; the engine loads the Q8_0 n-gram table separately through `--ple`:

```sh
mkdir -p /var/tmp/qwen4-ora-2.6bpw/engram
hf download oracomputing/Qwen4-35B-A3B-Ora-GGUF \
  Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf \
  mmproj-Qwen4-35B-A3B-BF16.gguf \
  --local-dir /var/tmp/qwen4-ora-2.6bpw

# Place the Q8_0 engram table at:
# /var/tmp/qwen4-ora-2.6bpw/engram/Qwen4-35B-A3B-engram-Q8_0.gguf_file
# SHA-256: 0d6fdae2bf06db3dc0275cc307f147b2b4f74d0c1406f22713a6ee45ce4e31ec
```

## Engine

| item | value |
|---|---|
| version | RustingStrata 1.8.5 |
| source branch | `integration/v185-patches` at `ba920fcab23eebc25582573358e49e36fee9f9e7` |
| upstream base | `16f54463088f3d1e08b3479ce2bab9f5ed3d1492` (`v1.8.5-51-g16f54463`) |
| local commits above upstream | 26 |
| binary | `rustingstrata-v29` (invoked through symlink `rustingstrata`) |
| binary SHA-256 | `53dc80b55b6a884d5a03b6b897e0907a59ad4a92f5a531fb891574422067f0c7` |
| backend | Vulkan, explicit |
| context | 131,072 |
| KV | q4 |
| chunk | 4096 |
| MTP | 4, adapted (`STRATA_MTP_ADAPT=1`) |
| short | 129 |
| host KV | `STRATA_KV_HOST=all` |
| vision | `mmproj-Qwen4-35B-A3B-BF16.gguf` |
| engram | Q8_0 via `--ple` |
| prompt cache | per-model directory `/var/tmp/rustingstrata/qwen4-ora26-prompt-cache`, 2 GiB cap, 4 entries, 64 MB/s writer |
| VRAM margin | 1024 MiB |
| alias | `qwen4-iq2s-rs` |

The binary was built from the local fork tree; upstream is `RustingStudio/RustingStrata`. The branch contains the earlier v184 engine patches (MoE sub-stage timing/skip/backoff, Inkling tiled prefill, Vulkan QSA gather, gemmi single-buffer LDS, Inkling LoRA, configs), Inkling v23–v28 work (opt-in pool, GPU top-k sampling, fused decode, tiled `ink_attn` and Q4_K warp GEMV), prompt-cache streaming, f16 dot-product GEMM, warm-up, cvec, and Inkling2 live stats, rebased onto upstream `16f54463` with SPIR-V refreshed. Qwen4 uses the main `gpu_model` Vulkan path.

**Invoke via basename `rustingstrata`.** A versioned name such as `rustingstrata-v29` is treated by `llm-visuals` as a generic `llm` process, so its `/api/stats` live fields are not polled. The unit uses a symlink `%h/strata/bin/rustingstrata -> bin/v29/rustingstrata`.

## Sampling and tuning

Unit sampling defaults:

```text
temperature 1.0
top-k 20
top-p 0.95
min-p 0.01
presence penalty 1.5
repeat penalty 1.0
reasoning effort high
MTP 4 (adaptive)
```

Compared with the v22 MTP4 bundle, `--force-sampling` and `--thinking-budget` were removed. The unit defaults apply when a request omits sampling fields; clients can override them. The jcode `qwen4-eval` profile sends its own `extra_body` sampling (temp 0.8, top-p 0.95, top-k 20, min-p 0.0, presence 0.0, repeat 1.05, penalty-last-n 128, DRY 0.8/1.75/2), so the pelican agent session ran with those client values. The built-in greedy bench is unaffected by sampling flags.

The MTP4 setting increases bench decode over MTP1 while prefill stays near 1,546 tok/s at 4K; see the [benchmark report](../03_results/2026-12-16-v29-mtp4-benchmark.md). All 10,496 experts fit on the GPU with the Q8 engram table loaded separately via `--ple` and `--vram-margin 1024`.

## Calibration

The calibration profile [calibration-vulkan.json](calibration-vulkan.json) selects `chunk 4096`, `mtp 1`, `short 129` from its small prose workloads. The service unit overrides `--mtp 4` explicitly because the benchmark and live workload favor MTP4; keep the calibration file as the baseline record.

## Service unit

The copy in this repo is [units/rustingstrata-ora26.service](units/rustingstrata-ora26.service). It is a sanitized copy of the live `rustingstrata-iq2s.service`: private `--allowed-hosts` entries were trimmed to `host.docker.internal`, and the executable paths use `%h/strata/`. It expects:

```text
%h/strata/tools/logfilter-serve.sh
%h/strata/bin/rustingstrata -> %h/strata/bin/v29/rustingstrata
/var/tmp/qwen4-ora-2.6bpw
/var/tmp/qwen4-ora-2.6bpw/engram/Qwen4-35B-A3B-engram-Q8_0.gguf_file
/var/tmp/rustingstrata/qwen4-ora26-prompt-cache
```

```sh
systemctl --user link "$PWD/02_service/units/rustingstrata-ora26.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-ora26
```

Adjust the paths before installing. The live measurement used unit `rustingstrata-iq2s`; the flags and environment are the same apart from the sanitized paths and allowed-hosts list.

## Why 1024 MiB margin

The smaller margin left too little free VRAM on earlier builds; at 1024 MiB all 10,496 experts stay resident and the service keeps room for desktop VRAM spikes. A larger margin would push experts to CPU and cost more than it saves. During the benchmark, the GPU must be free of other large clients; one run with ~4.3 GiB of other VRAM in use only fit 8,676 experts and was discarded in favor of the full-residency run.
