---
type: Reference
title: "Hardware: RX 6800 XT, driver, VRAM, host (v29 MTP4 full experts)"
description: "The machine behind the v29 Qwen4 Ora 2.6bpw + Q8 engram MTP4 measurements: GPU, RADV, VRAM, CPU, and calibration availability."
generated:
  by: "agent:omp"
  at: "2026-12-16T20:00:04+01:00"
sources:
  - id: snapshot
    resource: "output/host-20261216.json"
    title: "captured 2026-12-16 while the v29 service was running with all experts resident"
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
| used while serving | 15,155,793,920 B = 14.12 GiB, observed in `/api/stats` |
| Vulkan | 1.4.363, RADV, Mesa 26.3.2-arch3.2 |
| backend | `--backend vulkan`, explicit |
| context | 131,072 tokens |
| KV cache | q4 |
| chunk | 4096 |
| MTP | 4 (adaptive) |
| experts resident | 10,496 / 10,496 |
| VRAM margin | 1024 MiB |

The model's two Ora 2.6bpw shards hold the quantized text weights (23,388,860,896 B total); the 861 MiB vision projector loads beside them, and the 21.76 GB Q8_0 engram/PLE table is passed separately via `--ple` and lives in host/system RAM. At `--vram-margin 1024`, all 10,496 experts stay on the GPU and about 1.8 GiB remains free for desktop VRAM spikes.

## Host

| item | value |
|---|---|
| CPU | AMD Ryzen 5 5600X, 6 cores / 12 threads |
| RAM | 31 GiB total |
| kernel | 7.3.8-1-cachyos |
| storage | model and engram on NVMe under `/var/tmp/qwen4-ora-2.6bpw` |

The model does not fit in VRAM as one flat allocation. The engine keeps the text weights, resident experts, KV cache, projector, and scratch inside the 16 GB card. The Q8 engram table and page cache live in system RAM.

## Calibration

A calibration profile is present for this model and GPU (`02_service/calibration-vulkan.json`): best `chunk 4096`, `mtp 1`, `short 129`, with measured decode 157.2 tok/s and prefill 377.6 tok/s over its small prose workloads (`pp` 128 / 512 / 2048, `tg` 64). The MTP4 service unit overrides `--mtp 4` explicitly and measured 253.3 / 235.4 tok/s decode at 4K / 20K in the standard bench with all experts resident.

## Snapshot

The raw capture is in [host-20261216.json](output/host-20261216.json). It records the kernel, CPU, GPU, Vulkan device/driver, VRAM size and observed use, binary version/SHA, and calibration presence.
