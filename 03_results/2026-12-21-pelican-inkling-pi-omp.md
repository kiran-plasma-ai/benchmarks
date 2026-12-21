# Pelican: Inkling-2-Mini + Pi LoRA, tuned profile, omp (2026-12-21)

Clean completion of the standard pelican SVG task on the tuned Inkling service (run c of the day, after the sampling fix). `omp` headless, full coding-assistant system prompt.

- 8 requests, 17,554 output tokens, weighted journal decode **48.8 tok/s**, peak context 28,817.
- finish reasons: 7× tool_calls + final stop; no truncation, no deadline.
- Artifact: [pelican-bike.svg](pelican-bike.svg) (7,441 B) / [pelican-bike.png](pelican-bike.png) — white pelican with two-part beak on a red framed bicycle, equal-size wheels on one ground line, road with dashes and sun; pure SMIL animation, no JS.
- The model verified its own output programmatically (geometry assertions) before finishing — no "garbled outputs" distrust in this run.

Summary: [data/pelican-summary-20261221.json](data/pelican-summary-20261221.json); journal and omp stdout alongside. Earlier same-day attempts under bad sampling profiles produced corrupted stubs — see the [tweaks page](2026-12-21-inkling-v31-tweaks.md).

For comparison: Qwen4 Q3_K v31 card-aligned does the same task at 122.1 tok/s weighted decode (9m09s, 63,995 tokens); Inkling is the quality-reliable-but-slower option (~2.5× fewer tokens, ~2.5× slower rate, cleaner geometry on this task family).
