---
type: Reference
title: "Hardware: RX 6800 XT, driver, VRAM, host"
description: "The machine behind the Ora 2.6bpw measurements: GPU, RADV, VRAM headroom, CPU, and storage."
generated:
  by: "agent:omp"
  at: "2026-12-10T21:35:00+01:00"
sources:
  - id: snapshot
    resource: "output/host-20261210.json"
    title: "captured 2026-12-10 while the service was running"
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
| used while serving | 16,034,758,656 B = 14.93 GiB, 93.4% |
| Vulkan | 1.4.363, RADV, Mesa 26.3.1-arch3.5 |
| backend | `--backend vulkan`, explicit |
| MTP | 4 |
| context | 131,072 tokens |
| KV cache | q4 |

The model's first shard holds the quantized text weights. The second shard carries `per_layer_token_embd.weight`; it is served through the same split-model path. The 861 MiB vision projector loads beside it.

At `--vram-margin 1024`, all 10,496 experts stay on the GPU. The service leaves about 1 GiB of VRAM for desktop spikes. That is the reason for `--vram-margin 1024` rather than 512.

## Host

| item | value |
|---|---|
| CPU | AMD Ryzen 5 5600X, 6 cores / 12 threads |
| RAM | 31 GiB total, 17 GiB available during the snapshot |
| swap | 31 GiB, 18 GiB free |
| kernel | 7.3.8-1-cachyos |
| storage | model on NVMe at `/var/tmp/qwen4-ora-2.6bpw` |

The model does not fit in VRAM as one flat allocation. The engine keeps the text weights, resident experts, KV cache, projector, and scratch inside the 16 GB card. The PLE table and page cache live in system RAM.

## What limits the run

VRAM is the binding constraint. Prompt prefill is second. The 2.6bpw quantization is a compromise. It leaves enough room for all experts and vision, but cold prefill is slower than the previous IQ2 service on this card.

The service had no calibrated profile. Engine defaults selected chunk size 2048 and thread count 6; a calibration may choose different values.

## Snapshot

The raw capture is in [host-20261210.json](output/host-20261210.json). It records the unit hash, kernel, CPU, GPU, Vulkan device, VRAM size, and live VRAM use.
