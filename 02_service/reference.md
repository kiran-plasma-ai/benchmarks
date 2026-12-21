# Service

- Engine: RustingStrata 1.8.7 v31 (same binary as the Qwen4 v31 bundle, SHA-256 `a5c4457fc156ab1e640ea8959288e2a6bf02021d6696e6e3a7a5fd021ff24ae3`), including the RADV `hd=64` (`ldkv4`) tiled-attention fix that Inkling's `hd=64` attention requires.
- Model: `Inkling-2-Mini-UD-Q3_K_XL.gguf`, 13,631,779,296 B; mmproj `mmproj-Inkling-2-Mini-Q8_0.gguf`; LoRA `Inkling-2-Mini-pi-adapted-lora-F16.gguf`, 26,752,000 B (96 attention targets, applied on-device — no token-by-token prefill fallback).
- Unit: [rustingstrata-inkling.service](units/rustingstrata-inkling.service) — Vulkan, ctx 131072, KV q4, `--chunk 1024`, `--force-sampling`, temp 0.6, top-k 32, repeat-penalty 1.0/last-n 128, reasoning effort `high`, isolated prompt-cache (`/var/tmp/rustingstrata/inkling-q3_k_xl-pi-prompt-cache`).

## Why these flags (2026-12-21 tuning session)

- `--force-sampling` is **required**: without it, client `extra_body` (omp temp 0.8 + DRY) overrides the unit, and tail sampling at temp 0.8 on this quant admits out-of-distribution tokens in long generations — observed as corrupted tool-call strings (fullwidth `＝`, Cyrillic `а`, broken XML attributes) and stub SVGs.
- `--min-p` must stay 0.0: unit sampling `--min-p 0.1` at temp 0.6 produced the same corruption in a controlled probe; `--min-p 0.0` is clean at temp 0.6 (verified 120/120 exact tokens, greedy-forced long output, ~47K context, streamed and non-streamed).
- `--chunk 1024`: smaller prefill chunk for the Inkling tiled path.
- Pi LoRA: applied natively on GPU for the Inkling architecture; decode unchanged (~60–63 tok/s service probe) unlike the Qwen4 Vulkan LoRA path.
- No MTP head exists for Inkling-2-Mini (no GGUF/MLX draft released as of 2026-12-21); decode is plain autoregressive.

## Baseline (pre-tweak, 2026-12-21)

Unit defaults (temp 0.8-ish effective via client, no force-sampling, chunk 2048): service probe ~65 tok/s decode at 2.2K context, ~685 tok/s prefill. Two omp pelican attempts produced corrupted/stub SVGs (314 B and 393 B with broken markup) before the fix set.
