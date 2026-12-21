# Inkling-2-Mini v31 tuning and corruption finding (2026-12-21)

## Symptom

Inkling sessions (notably `github-manager`) produced corrupted-looking long outputs: tool-call arguments with fullwidth `＝`, Cyrillic `а`, broken XML (`<g>` mismatches, `width="900u"`), and tiny stub SVGs after very long generation turns.

## Isolation matrix (controlled probes on v31, Pi LoRA loaded)

| Probe | Settings | Result |
|---|---|---|
| Forced long structured output | temp 0.6, min-p 0.0, LoRA on | **clean** (120/120 exact) |
| Same, streamed (SSE) | temp 0.6, min-p 0.0 | **clean** — streaming exonerated |
| Same at 47K padded context | temp 0.6, min-p 0.0, LoRA on | **clean** — context length exonerated at this profile |
| Same, unit sampling with `--min-p 0.1` | temp 0.6 | **corrupted** — min-p tail admits OOD tokens |
| Same, omp profile | temp 0.8, DRY 0.8/1.75/2 | **corrupted** (fullwidth `＝`, output collapsed to 294 chars) — DRY not the cause; temp 0.8 tail is |
| Pelican run b | min-p 0.1 unit profile | stub 314 B SVG, broken markup |
| Pelican run c (final) | temp 0.6, min-p 0.0, repeat 1.0/128, force-sampling | **clean 7,441 B SVG**, finished |

**Conclusion:** the corruption mechanism is tail sampling on the 3-bit Inkling quant — `--min-p 0.1` at temp 0.6 or temp 0.8 with/without DRY admits out-of-distribution tokens during long low-entropy stretches (long code/SVG generations). The engine's sampler is deterministic given the logits; the tokens themselves are tail admits. Fix: min-p 0.0 + temp 0.6 + `--force-sampling` so clients cannot reintroduce the bad profile.

Note: DRY/repeat penalties are also disabled inside `<tool_call>` spans in this engine build (`src/ops.rs`), so a repeating heredoc inside one tool call is not penalized — another reason to keep sampling tight rather than relying on penalties.

## Final service profile

See [service reference](../02_service/reference.md). Decode unchanged by the LoRA (~60–63 tok/s service probe, plain autoregressive — no MTP head exists for this model).
