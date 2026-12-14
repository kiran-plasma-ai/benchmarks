---
type: Reference
title: "Hardware: RX 6800 XT, driver, VRAM, host"
description: "The machine behind the v22 Inkling 2 Mini measurements: GPU, RADV, VRAM, CPU, and service memory footprint."
generated:
  by: "agent:omp"
  at: "2026-12-14T14:50:00+01:00"
sources:
  - id: snapshot
    resource: "output/host-20261214.json"
    title: "captured 2026-12-14 after the v22 Inkling service was restarted"
---
# Hardware

## GPU

| item | value |
|---|---|
| card | AMD Radeon RX 6800 XT (NAVI21, `[1002:73bf]`) |
| VRAM | 17,163,091,968 B = 15.98 GiB |
| used while serving | 14,706,847,744 B = 13.70 GiB, 85.7% observed in `/api/stats` |
| Vulkan | 1.4.363, RADV, Mesa 26.3.2-arch3.2 |
| backend | `--backend vulkan`, explicit |
| context | 131,072 tokens |
| KV cache | q4 |
| prefill chunk | 512 rows (`STRATA_DS_PF_TOKENS=512`) |
| VRAM margin | 1024 MiB |

The 13.63 GB Q3_K_XL model and 27 MB LoRA fit on the card with the q4 KV cache and 512-row prefill scratch. The v22 service restart logged 15,543 MiB free and a 13,938 MiB weight budget; the bench run logged 15,297 MiB free and a 13,717 MiB weight budget with the 1024 MiB margin. All expert layers use the slab-resident path; the bench log reports 0 expert-cache slots.

## Host

| item | value |
|---|---|
| CPU | AMD Ryzen 5 5600X, 6 cores / 12 threads |
| RAM | 31 GiB total |
| kernel | 7.3.8-1-cachyos |
| storage | model and adapter on local NVMe under `~/models/inkling2` |

The 512-row prefill chunk was chosen on this card to leave room for the expert slabs: 2048 rows left only 13 expert-cache slots and cost decode throughput at depth.

## Snapshot

The raw capture is in [host-20261214.json](output/host-20261214.json). It records the kernel, CPU, GPU, Vulkan device/driver, VRAM size and observed service use, binary version/SHA, and whether a calibration profile exists. No Inkling calibration profile was present in `~/.cache/rusting_strata`; the service flags are explicit in the unit.
