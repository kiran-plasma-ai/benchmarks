---
type: Reference
title: "Service: Qwen4-35B-A3B Ora 2.6bpw on RustingStrata 1.8.4 v22"
description: "Model files, engine binary and patches, sampling profile, calibration, vision projector, and systemd flags."
generated:
  by: "agent:omp"
  at: "2026-12-14T15:04:00+01:00"
sources:
  - id: unit
    resource: "units/rustingstrata-ora26.service"
    title: "sanitized copy of the measured service unit"
  - id: cal
    resource: "calibration-vulkan.json"
    title: "calibration profile for this model and GPU"
  - id: bench
    resource: "../bench/results/20261214-v22-standard-bench.json"
    title: "standard benchmark result"
---
# Service

## Model

Source: [oracomputing/Qwen4-35B-A3B-Ora-GGUF](https://huggingface.co/oracomputing/Qwen4-35B-A3B-Ora-GGUF)

| file | bytes |
|---|---:|
| `Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf` | 11,868,602,656 |
| `Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf` | 11,520,258,240 |
| `mmproj-Qwen4-35B-A3B-BF16.gguf` | 902,822,144 |

Both shards must stay together. The second shard carries `per_layer_token_embd.weight`; the engine loads it through the split-model path.

```sh
mkdir -p /var/tmp/qwen4-ora-2.6bpw
hf download oracomputing/Qwen4-35B-A3B-Ora-GGUF \
  Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf \
  mmproj-Qwen4-35B-A3B-BF16.gguf \
  --local-dir /var/tmp/qwen4-ora-2.6bpw
```

## Engine

| item | value |
|---|---|
| version | RustingStrata 1.8.4 |
| source branch | `integration/v184-engine` at `82afbc15` |
| upstream base | `ea248e2a` |
| local commits above upstream | 9: MoE sub-stage timing, Inkling tile, Vulkan QSA gather, gemmi single-buffer LDS (3 commits), MoE skip/backoff, Inkling 2 LoRA, Inkling2 unique tool-call ids |
| binary | `rustingstrata-v22` (invoked through symlink `rustingstrata`) |
| binary SHA-256 | `386cd2a63d1b39d90703bf5961d00dd9370ae13a5e0d6e69d3bda3656f5b7a8e` |
| backend | Vulkan, explicit |
| context | 131,072 |
| KV | q4 |
| chunk | 4096 |
| MTP | 1, adapted (`STRATA_MTP_ADAPT=1`) |
| short | 129 |
| host KV | `STRATA_KV_HOST=all` |
| vision | `mmproj-Qwen4-35B-A3B-BF16.gguf` |
| prompt cache | per-model directory `/var/tmp/rustingstrata/qwen4-ora26-prompt-cache`, 2 GiB cap, 4 entries, 64 MB/s writer |
| VRAM margin | 1024 MiB |
| alias | `qwen4-iq2s-rs` |

The binary was built from the local fork tree; upstream is `RustingStudio/RustingStrata`. Qwen4 uses the main `gpu_model` path with the local Vulkan QSA gather prefill, gemmi single-buffer LDS, and MoE skip/backoff commits. The v22 change over v21 is the Inkling2 unique tool-call ID fix; Qwen4's code path is unchanged.

**Invoke via basename `rustingstrata`.** A versioned name such as `rustingstrata-v22` is treated by `llm-visuals` as a generic `llm` process, so its `/api/stats` live fields are not polled. The unit uses a symlink `%h/strata/bin/rustingstrata -> rustingstrata-v22`.

## Sampling

The profile matches the Ora card's thinking-mode recommendation:

```text
temperature 1.0
top-k 20
top-p 0.95
min-p 0
presence penalty 0.0
repeat penalty 1.05, last 128 tokens
DRY 0.8 / 1.75 / 2
force sampling
reasoning effort high
```

The service applies these values to every request because `--force-sampling` is set. A client cannot override them.

## Calibration

The calibration profile [calibration-vulkan.json](calibration-vulkan.json) selects:

- `chunk 4096`, `mtp 1`, `short 129`
- measured decode 157.2 tok/s and prefill 377.6 tok/s on its calibration workloads (`pp` 128 / 512 / 2048, `tg` 64)

The unit passes those winning values explicitly. Calibration workload lengths are small; the 4K/20K standard benchmark comes from the separate `strata.bench.v1` run.

## Service unit

The copy in this repo is [units/rustingstrata-ora26.service](units/rustingstrata-ora26.service). It is a sanitized copy of the live `rustingstrata-iq2s.service`: private `--allowed-hosts` entries were removed and the executable paths use `%h/strata/`. It expects:

```text
%h/strata/tools/logfilter-serve.sh
%h/strata/bin/rustingstrata
/var/tmp/qwen4-ora-2.6bpw
/var/tmp/rustingstrata/qwen4-ora26-prompt-cache
```

```sh
systemctl --user link "$PWD/02_service/units/rustingstrata-ora26.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-ora26
```

Adjust the paths before installing. The live measurement used unit `rustingstrata-iq2s`; the flags and environment are the same apart from the sanitized paths and allowed-hosts list.

## Why 1024 MiB margin

The smaller margin left too little free VRAM on earlier builds; at 1024 MiB all 10,496 experts stay resident and the service keeps room for desktop VRAM spikes. A larger margin would push experts to CPU and cost more than it saves.
