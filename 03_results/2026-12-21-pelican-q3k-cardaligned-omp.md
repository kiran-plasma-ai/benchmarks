# Pelican: Q3_K card-aligned, omp (2026-12-21)

First clean completion of the standard pelican SVG agent task on the Q3_K service. `omp` headless, full coding-assistant system prompt, `--max-time 10m` (not hit).

- Wall: 15:19:19 → 15:28:28 (9m09s), exit 0.
- 30 requests, 63,995 output tokens, weighted journal decode **122.1 tok/s**.
- MTP draft acceptance **76.9%** (36,054/46,859); expert hit rate 97.1–99.7%.
- Peak context: **87,372 tokens** — well past the 40–50K failure band, zero `finish=length`.
- Artifact: [pelican-bike.svg](pelican-bike.svg) / [pelican-bike.png](pelican-bike.png) — long two-part beak clear of the handlebars, equal-size wheels on one ground line, two-segment orange legs with feet on pedals.

## Turn table (from [summary](data/pelican-summary-20261221.json) and [journal](data/pelican-service-journal-20261221.log))

| Metric | Value |
|---|---:|
| finish reasons | 29× tool_calls, final stop |
| Output tokens | 63,995 |
| Decode time | 524.3 s |
| Weighted decode | 122.1 tok/s |

Residual model quirk: the run rewrote a 12,110-token draft twice early on, and the final message still contains Qwen4's characteristic "tool outputs were corrupted" self-doubt sentence — but this time it pushed through to a valid deliverable. The earlier runs (pre-fix, tuned pre-card) failed on truncation, self-deletion of the artifact, and mid-task quits respectively; see the [findings page](2026-12-21-qwen4-long-context-findings.md) for the full before/after table.

Service flags: [unit](../02_service/units/rustingstrata-qwen4-q3k.service). Client: `omp` headless with `replayReasoningContent: true`, `maxTokens: 32768` — both overridden/honored as described in the service reference.
