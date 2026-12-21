---
type: Reference
title: "Context: Inkling-2-Mini v31 Pi LoRA tuned bundle"
description: "What was measured on RustingStrata 1.8.7 v31 with Inkling-2-Mini UD-Q3_K_XL + Pi LoRA on a 16 GB RX 6800 XT, the sampling-corruption finding, and how to reproduce."
generated:
  by: "agent:omp"
  at: "2026-12-21T18:50:00+01:00"
---
# Context

## Question

What caused Inkling's corrupted long outputs (garbled tool-call strings, broken SVG markup), and does the tuned service complete the standard pelican task cleanly?

## Answer

Tail sampling, not the engine and not the LoRA: `--min-p 0.1` at temp 0.6 or temp 0.8 (client override, no force-sampling) admits out-of-distribution tokens in long low-entropy generations. Controlled probes exonerated streaming, context length (47K), and the LoRA itself. With min-p 0.0 + temp 0.6 + `--force-sampling` + `--chunk 1024`, the pelican task completes cleanly: 17,554 output tokens, 48.8 tok/s weighted decode, valid 7,441 B SVG.

## Model

- `Inkling-2-Mini-UD-Q3_K_XL.gguf`, 13,631,779,296 B (Thinking Machines base + Unsloth UD quant)
- LoRA: `Inkling-2-Mini-pi-adapted-lora-F16.gguf`, 26,752,000 B — 96 attention targets, on-device application
- mmproj: `mmproj-Inkling-2-Mini-Q8_0.gguf`
- No MTP draft head released for Inkling-2-Mini as of 2026-12-21 (GGUF or MLX)

## Service

- RustingStrata 1.8.7 v31, binary SHA-256 `a5c4457fc156ab1e640ea8959288e2a6bf02021d6696e6e3a7a5fd021ff24ae3` (same as qwen4-q3k-v31-cardaligned bundle), incl. RADV `hd=64` `ldkv4` fix
- Vulkan / RADV / Mesa 26.3.2, kernel 7.3.9; ctx 131072, KV q4, chunk 1024
- Sampling (force-sampled): temp 0.6, top-k 32, repeat-penalty 1.0/last-n 128, min-p 0.0, effort `high`
- unit: [rustingstrata-inkling.service](02_service/units/rustingstrata-inkling.service)

## Evidence

- [Tweaks & corruption finding](03_results/2026-12-21-inkling-v31-tweaks.md)
- [Pelican report](03_results/2026-12-21-pelican-inkling-pi-omp.md) + [summary](03_results/data/pelican-summary-20261221.json)
- [Pelican SVG](03_results/pelican-bike.svg) / [PNG](03_results/pelican-bike.png)
