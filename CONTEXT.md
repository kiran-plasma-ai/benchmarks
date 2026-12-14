---
type: Reference
title: "Context: Inkling 2 Mini Q3_K_XL + pi LoRA v22 benchmark bundle"
description: "What was measured on RustingStrata 1.8.4 v22 with jcode, which model and adapter, and how to reproduce."
generated:
  by: "agent:omp"
  at: "2026-12-14T14:50:00+01:00"
---
# Context

## Question

What does the v22 RustingStrata integration build deliver on the Inkling 2 Mini Q3_K_XL + pi LoRA service on a 16 GB RX 6800 XT, and can the service complete a real SVG agent task end to end through jcode?

## Answer

Yes for both measurements. The standard `bench` reaches 595.6 tok/s prefill at 4K and 516.8 tok/s at 20K, with 62.4 / 55.1 / 41.2 tok/s decode at 512 / 4K / 20K (q4 KV, 128K context, chunk 512, all 9,216 / 9,216 expert placements resident). A real pelican SVG task through jcode v1.7.0 completed in 13m41s (820.7 s from user prompt submission to final assistant) with 26,950 output tokens and 400,220 total tokens across 17 assistant turns and 16 tool calls; the output is [pelican-bicycle.svg](03_results/pelican-bicycle.svg) and a rendered [PNG preview](03_results/pelican-bicycle.png).

v22 adds `82afbc15 fix(inkling2): use unique tool-call ids per serve request` over v21, which prevents duplicate `call_0` ids across turns when a client replays history. The run is not loop-certified. The task completed without a task `finish=length`.

## Model

- `unsloth/Inkling-2-Mini-GGUF`: `Inkling-2-Mini-UD-Q3_K_XL.gguf`, 13,631,779,296 B
- `harness-hub/Inkling-2-Mini-pi-adapted-GGUF`: `Inkling-2-Mini-pi-adapted-lora-F16.gguf`, 26,752,000 B
- projector: `mmproj-Inkling-2-Mini-Q8_0.gguf`, 345,910,944 B
- architecture `inkling2_loop`: 24 blocks, loop count 3 over layers 6-17, 128 experts with 8 used, sliding window 1024, context 1,048,576

## Service

- RustingStrata 1.8.4, `integration/v184-engine` at `82afbc15` (upstream `ea248e2a` + local engine patches)
- binary SHA-256 `386cd2a63d1b39d90703bf5961d00dd9370ae13a5e0d6e69d3bda3656f5b7a8e`
- Vulkan / RADV / Mesa 26.3.2-arch3.2
- 128K context, KV q4, prefill chunk 512 (`STRATA_DS_PF_TOKENS=512`), VRAM margin 1024 MiB
- sampling: GGUF defaults temp 1.0, top_k 0, top_p 1.0, min_p 0.0
- reasoning effort high (pi adapter trained/evaluated at default high)
- no calibration profile present; flags explicit in [rustingstrata-inkling.service](02_service/units/rustingstrata-inkling.service)

## Reproduce

```sh
hf download unsloth/Inkling-2-Mini-GGUF Inkling-2-Mini-UD-Q3_K_XL.gguf \
  --local-dir $HOME/models/inkling2
hf download harness-hub/Inkling-2-Mini-pi-adapted-GGUF Inkling-2-Mini-pi-adapted-lora-F16.gguf \
  --local-dir $HOME/models/inkling2
# place the Inkling 2 vision projector at $HOME/models/inkling2/mmproj-Inkling-2-Mini-Q8_0.gguf
cargo build --release
systemctl --user link "$PWD/02_service/units/rustingstrata-inkling.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-inkling
```

For the standard benchmark, stop the service and run `rustingstrata bench` with the command in [the benchmark result](03_results/2026-12-14-v22-benchmark.md), using a binary invoked through a path whose basename is `rustingstrata`.

For the jcode run, use the `local-inkling` provider profile / `inkling-2-mini` model:

```sh
jcode run --no-update --quiet -C $HOME/pelican \
  -p openai-compatible --provider-profile local-inkling -m inkling-2-mini \
  "read ./prompt"
```

## Evidence

- [Pelican report](03_results/2026-12-14-pelican-v22-jcode.md)
- [Pelican session and journal JSON](03_results/data/pelican-session-20261214.json)
- [Pelican SVG](03_results/pelican-bicycle.svg) and [PNG](03_results/pelican-bicycle.png)
- [Benchmark report](03_results/2026-12-14-v22-benchmark.md)
- [Benchmark JSON](bench/results/20261214-v22-standard-bench.json)
- [Host snapshot](01_hardware/output/host-20261214.json)
- [Service flags](02_service/reference.md)
