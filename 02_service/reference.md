---
type: Reference
title: "Service: Inkling 2 Mini Q3_K_XL + pi LoRA on RustingStrata 1.8.4 v21"
description: "Model files, binary, service flags, sampling defaults, and the sanitized systemd unit for the Inkling run."
generated:
  by: "agent:omp"
  at: "2026-12-14T14:12:00+01:00"
sources:
  - id: unit
    resource: "units/rustingstrata-inkling.service"
    title: "sanitized systemd user unit"
  - id: host
    resource: "../01_hardware/output/host-20261214.json"
    title: "host and binary snapshot"
---
# Service

## Model files

| file | bytes | role |
|---|---:|---|
| `Inkling-2-Mini-UD-Q3_K_XL.gguf` | 13,631,779,296 | Q3_K_XL text weights (`inkling2_loop`) |
| `Inkling-2-Mini-pi-adapted-lora-F16.gguf` | 26,752,000 | pi harness LoRA adapter, 96 attention targets |
| `mmproj-Inkling-2-Mini-Q8_0.gguf` | 345,910,944 | vision projector |
| total | 14,004,442,240 | 13.04 GiB |

Model metadata: `inkling2_loop`, 24 blocks, loop count 3 over layers 6-17, 128 experts with 8 used, embedding 2304, expert FFN 1152, attention sliding window 1024, context length 1,048,576.

## Engine

- RustingStrata 1.8.4, `integration/v184-engine` at `f53261e4` (upstream `ea248e2a` + 8 local engine commits)
- binary SHA-256 `2e67fc2f6a595452f9e3934231e4b4cb904bf53dd7e573bed8d310ee0f449250`
- invoked through `~/strata/bin/rustingstrata -> rustingstrata-v21` so `llm-visuals` identifies it as RustingStrata
- Vulkan / RADV / Mesa 26.3.2-arch3.2

## Flags

| item | value |
|---|---|
| model / adapter / projector | `Inkling-2-Mini-UD-Q3_K_XL.gguf` / `Inkling-2-Mini-pi-adapted-lora-F16.gguf` / `mmproj-Inkling-2-Mini-Q8_0.gguf` |
| backend | `--gpu --backend vulkan` |
| context / KV | `--ctx 131072 --kv q4` |
| prefill chunk | `--chunk 512` and `STRATA_DS_PF_TOKENS=512` |
| VRAM margin | `--vram-margin 1024` |
| reasoning effort | `--reasoning-effort high` (the pi adapter was trained/evaluated at the template default `high`) |
| sampling | model defaults `temp=1.0 top_k=0 top_p=1.0 min_p=0.0` (the GGUF carries these) |
| host KV / MTP | not used; Inkling 2 path has no host-KV or MTP draft support in this build |
| prompt cache | `/var/tmp/rustingstrata/inkling-q3_k_xl-prompt-cache` |
| alias / port | `inkling-q3_k_xl`, `0.0.0.0:8882` |

The log at startup showed 96 attention LoRA targets applied, 96 on the device; GPU 0 had 15,392 MiB free and a 13,802 MiB weight budget after the 1024 MiB margin.

## Model provenance

- `unsloth/Inkling-2-Mini-GGUF`: `Inkling-2-Mini-UD-Q3_K_XL.gguf` (last modified 2026-11-23)
- `harness-hub/Inkling-2-Mini-pi-adapted-GGUF`: `Inkling-2-Mini-pi-adapted-lora-F16.gguf` (last modified 2026-11-30)
- Vision projector file used locally: `mmproj-Inkling-2-Mini-Q8_0.gguf` (345,910,944 B)

## Sampling

Values were taken from the model GGUF / card defaults (temperature 1.0, top_p 1.0, top_k 0, min_p 0.0); Qwen4's top-k/top-p, penalties, DRY and `--force-sampling` flags were intentionally not carried over. The pi adapter card states the adapter was trained around `reasoning_effort=high`; the unit therefore sets `--reasoning-effort high`, and clients can still override it per request. No calibration profile was present for Inkling in the RustingStrata cache; the service passes its working flags explicitly.

The deployed unit is preserved in [units/rustingstrata-inkling.service](units/rustingstrata-inkling.service), with private host addresses trimmed and local paths normalized to `%h/strata`.
