# Qwen4-35B-A3B long-context failure analysis (2026-12-21)

Symptom under investigation: agent sessions on the Qwen4 Q3_K service "start having problems around 40–50K tokens" — loops, misread tool outputs, corrupted-looking strings, tasks that never finish.

## Root causes identified (all model/client-side; the engine was exonerated)

1. **`finish=length` truncation at 16K max tokens.** Every pre-fix agent run hit turns cut at 16,384 tokens (omp `maxTokens: 16384`). Qwen4's thinking-mode at effort `high` wants 10–40K tokens per hard turn; a truncated thinking block leaves the model mid-plan, and the next turn re-attempts from scratch — observed as "loops". Matches upstream reports (QwenLM/Qwen4#34, #336: identical tool calls repeated 3–19×, `finish=stop`, 49K–240K context).
2. **Sampling profile mismatched to the model card.** The v29-style service (presence 1.5, min-p 0.01, temp 1.0, client-controlled) corrupts exact-string recall (see [45K A/B](2026-12-21-45k-recall-ab.md)) and admits near-garbage tail tokens at temp ≥ 0.8 on 3-bit quants.
3. **`reasoning_effort: low` is actively harmful** for long-context recall (4/5 fields, `upstream: null`); `none`/greedy and `high` both recall 5/5.
4. **Dropped reasoning history.** Qwen4 defaults to `preserve_thinking: true`; `omp` had `replayReasoningContent: false`, so each turn re-derived context the previous turn had already thought through — compounding token bloat.
5. **Amplification, not origin:** once a mistake enters a long multi-turn history, later turns treat it as ground truth. Restart/compact before ~40K tokens matters more than any engine knob.

## Fix set applied 2026-12-21 (all verified in the pelican re-test)

| Fix | Where | Effect |
|---|---|---|
| `maxTokens: 16384 → 32768` | `omp` models.yml | zero `finish=length` in the re-test (was 2/run) |
| `replayReasoningContent: true` | `omp` models.yml | thinking history preserved (engine renders it via `split_think`; prompt-cache-stable) |
| Card-aligned sampling + `--force-sampling` | service unit | clients can no longer reintroduce bad profiles |
| `--thinking-budget 8192` | service unit | thinking turns close cleanly |
| presence 1.5 → 0.0, min-p 0.01 → 0.0, repeat 1.0 | service unit | exact-ID recall restored |

## Before / after (omp pelican, same task, same machine)

| Run | Sampling | Result |
|---|---|---|
| 2026-12-17 (v29-era service, jcode) | client-controlled, 16K cap | died `finish=cut` at 36,944 output tokens |
| 2026-12-21 pre-fix (omp) | client-controlled, 16K cap | quit mid-task after declaring its own SVG malformed |
| 2026-12-21 tuned pre-card (omp) | force-sampling, budget 8192, DRY 0.8 | finished 9m35s but deleted its own SVG before the final message |
| 2026-12-21 card-aligned (omp) | this branch's profile | **finished 9m09s, valid SVG, best Q3_K render, 0 truncations** ([report](2026-12-21-pelican-q3k-cardaligned-omp.md)) |

## Engine checks that came back clean

KV q4 == f16 at 45K (greedy); prompt-cache save/restore exact; SSE streaming == non-streaming; LoRA application exact (corruption seen with LoRA on traced to sampling, not the adapter); RoPE uses double-double argument reduction (no `sin(50K)` precision cliff); QSA pooled-KV tables sized and verified.

## Remaining known issues (not fixed here)

- Qwen4's self-doubt hallucination ("this session's tool outputs were corrupted") still appears in prose even in the successful run — model behavior, harmless when it pushes through.
- Upstream `serve::progress_tests::failed_prefill_keeps_the_count_it_really_read` fails only under parallel test execution (global counter race); passes with `--test-threads=1`.
- `cargo test` under the systemd cargo wrapper silently dropped `STRATA_*` env (whitelist) — fixed in the wrapper 2026-12-21.
