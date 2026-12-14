---
type: Reference
title: "Hardware: RX 6800 XT, driver, VRAM, host"
description: "The machine behind the v22 Qwen4 Ora 2.6bpw measurements: GPU, RADV, VRAM, CPU, and calibration availability."
generated:
  by: "agent:omp"
  at: "2026-12-14T15:04:00+01:00"
sources:
  - id: snapshot
    resource: "output/host-20261214.json"
    title: "captured 2026-12-14 while the v22 service was running"
  - id: unit
    resource: "../02_service/units/rustingstrata-ora26.service"
    title: "the measured service flags"
---
# Hardware

## GPU

| item | value |
|---|---|
| card | AMD Radeon RX 6800 XT (NAVI21, `[1002:73bf]`) |
| VRAM | 17,163,091,968 B = 15.98 GiB |
| used while serving | 14,873,579,520 B = 13.85 GiB, 86.7% observed in `/api/stats` |
| Vulkan | 1.4.363, RADV, Mesa 26.3.2-arch3.2 |
| backend | `--backend vulkan`, explicit |
| context | 131,072 tokens |
| KV cache | q4 |
| chunk | 4096 |
| MTP | 1 |
| VRAM margin | 1024 MiB |

The model's first shard holds the quantized text weights. The second shard carries `per_layer_token_embd.weight`; it is served through the same split-model path. The 861 MiB vision projector loads beside it.

At `--vram-margin 1024`, all 10,496 experts stay on the GPU and about 1 GiB remains free for desktop VRAM spikes.

## Host

| item | value |
|---|---|
| CPU | AMD Ryzen 5 5600X, 6 cores / 12 threads |
| RAM | 31 GiB total |
| kernel | 7.3.8-1-cachyos |
| storage | model on NVMe at `/var/tmp/qwen4-ora-2.6bpw` |

The model does not fit in VRAM as one flat allocation. The engine keeps the text weights, resident experts, KV cache, projector, and scratch inside the 16 GB card. The PLE table and page cache live in system RAM.

## Calibration

A calibration profile is present for this model and GPU (`02_service/calibration-vulkan.json`): best `chunk 4096`, `mtp 1`, `short 129`, with measured decode 157.2 tok/s and prefill 377.6 tok/s over its small prose workloads (`pp` 128 / 512 / 2048, `tg` 64). The service passes the winning values explicitly in the unit.

## Snapshot

The raw capture is in [host-20261214.json](output/host-20261214.json). It records the kernel, CPU, GPU, Vulkan device/driver, VRAM size and observed use, binary version/SHA, and calibration presence.
