---
type: Reference
title: "Context: Inkling 2 Mini Q3_K_XL + pi LoRA v21 benchmark bundle"
description: "What was measured on RustingStrata 1.8.4 v21, which model and adapter, and how to reproduce."
generated:
  by: "agent:omp"
  at: "2026-12-14T14:12:00+01:00"
---
# Context

## Question

What does the v21 RustingStrata integration build deliver on the Inkling 2 Mini Q3_K_XL + pi LoRA service on a 16 GB RX 6800 XT, and can the service complete a real SVG agent task end to end?

## Answer

Yes for both measurements. The standard `bench` reaches 593 tok/s prefill at 4K and 517 tok/s at 20K, with 62 / 55 / 41.5 tok/s decode at 512 / 4K / 20K (q4 KV, 128K context, chunk 512, all 9,216 / 9,216 expert placements resident). A real pelican SVG task completed in 17m44s (1,064.2 s from prompt to final assistant) with 29,291 output tokens and 468,687 total tokens across 17 assistant turns; the output is [pelican-bicycle.svg](03_results/pelican-bicycle.svg) and a rendered [PNG preview](03_results/pelican-bicycle.png).

The run is not loop-certified. The task completed without a task `finish=length`, though a title-fork request outside the assistant turns hit `finish=length` at 552 tokens.

## Model

- `unsloth/Inkling-2-Mini-GGUF`: `Inkling-2-Mini-UD-Q3_K_XL.gguf`, 13,631,779,296 B
- `harness-hub/Inkling-2-Mini-pi-adapted-GGUF`: `Inkling-2-Mini-pi-adapted-lora-F16.gguf`, 26,752,000 B
- projector: `mmproj-Inkling-2-Mini-Q8_0.gguf`, 345,910,944 B
- architecture `inkling2_loop`: 24 blocks, loop count 3 over layers 6-17, 128 experts with 8 used, sliding window 1024, context 1,048,576

## Service

- RustingStrata 1.8.4, `integration/v184-engine` at `f53261e4` (upstream `ea248e2a` + local engine patches)
- binary SHA-256 `2e67fc2f6a595452f9e3934231e4b4cb904bf53dd7e573bed8d310ee0f449250`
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

For the standard benchmark, stop the service and run `rustingstrata bench` with the command in [the benchmark result](03_results/2026-12-14-v21-benchmark.md), using a binary invoked through a path whose basename is `rustingstrata`.

## Evidence

- [Pelican report](03_results/2026-12-14-pelican-v21.md)
- [Pelican session and journal JSON](03_results/data/pelican-session-20261214.json)
- [Pelican SVG](03_results/pelican-bicycle.svg) and [PNG](03_results/pelican-bicycle.png)
- [Benchmark report](03_results/2026-12-14-v21-benchmark.md)
- [Benchmark JSON](bench/results/20261214-v21-standard-bench.json)
- [Host snapshot](01_hardware/output/host-20261214.json)
- [Service flags](02_service/reference.md)
