---
type: Result
title: "Pelican SVG agent task: Inkling 2 Mini + pi LoRA on RustingStrata 1.8.4 v22 via jcode"
description: "One completed jcode pelican SVG task on the Inkling v22 service: tokens, wall time, journal accounting, image, and caveats."
generated:
  by: "agent:omp"
  at: "2026-12-14T14:50:00+01:00"
sources:
  - id: session
    resource: "data/pelican-session-20261214.json"
    title: "extracted jcode session turns and service journal"
  - id: prompt
    resource: "data/pelican-prompt.txt"
    title: "the 461-byte prompt file"
  - id: svg
    resource: "pelican-bicycle.svg"
    title: "generated SVG animation"
  - id: png
    resource: "pelican-bicycle.png"
    title: "rendered preview"
---
# Pelican SVG agent task: Inkling 2 Mini + pi LoRA on RustingStrata 1.8.4 v22 via jcode

## Result

The jcode pelican session (`session_nautilus_1797254986400_bbb39bdea0991243`, title `read ./prompt`) completed on the Inkling v22 service in one user prompt, using 17 assistant turns and 16 tool calls.

| item | value |
|---|---:|
| harness | jcode v1.7.0 (ffb2574f5), provider profile `local-inkling`, model `inkling-2-mini` |
| assistant turns | 17 (16 toolUse, 1 final stop) |
| tool calls | 16 (bash 8, read 4, todo 4); 1,829 ms tool execution |
| uncached input tokens | 27,625 |
| cache-read tokens | 345,645 |
| output tokens | **26,950** |
| total tokens | **400,220** |
| user prompt to final assistant | **820.7 s = 13m41s** |
| session create to final assistant | 822.6 s = 13m43s |
| service journal requests | 17 (matches the 17 assistant turns) |
| service journal completion tokens | 26,950 |
| service journal decode time | 755.7 s |
| decode rate during session | 29.1-43.5 tok/s |
| cold prefill at 14,379 prompt | 512.7 tok/s |
| final SVG | 7,035 B, 900x640, 7 animate + 6 animateTransform, 0 script/external refs |
| PNG preview | 45,667 B, 900x640 (rsvg-convert) |

The SVG is [pelican-bicycle.svg](pelican-bicycle.svg) and the static PNG is [pelican-bicycle.png](pelican-bicycle.png). The prompt is in [data/pelican-prompt.txt](data/pelican-prompt.txt); the extracted session and journal data are in [data/pelican-session-20261214.json](data/pelican-session-20261214.json).

## Harness and route

- jcode session `session_nautilus_1797254986400_bbb39bdea0991243`, created 13:29:46.400 UTC; user submitted `read ./prompt` at 13:29:48.248 UTC; final assistant at 13:43:28.976 UTC.
- Provider profile `local-inkling`, model `inkling-2-mini`, endpoint `http://127.0.0.1:8882/v1`. All 17 API calls hit the local endpoint; no external provider calls occurred in this session.
- jcode locked 25 tools; prompt prefix estimate 9,721 tokens (system 2,008, tools 7,713).
- Three `read` tool results returned images (`image_count=1`); the session log records no external vision-provider calls.
- jcode's transport log records `[openrouter] Dropped N orphaned tool output(s) during re-ordering` on multi-turn replays; there were no `Safety-injected ... missing tool output` lines.
- v22's unique Inkling2 tool-call IDs appear in the journal as `call_9_0` through `call_24_0` across the turn sequence.

## Per-turn usage

All 17 assistant turns belong to the pelican task. `input` is uncached input, `cache_read` is prompt-cache read tokens, and `output` is generated tokens.

| # | at (UTC) | stop | tools | input | cache read | output |
|---:|---|---|---|---:|---:|---:|
| 1 | 13:30:18 | toolUse | bash | 14,379 | 0 | 85 |
| 2 | 13:30:19 | toolUse | read | 163 | 14,379 | 42 |
| 3 | 13:30:25 | toolUse | bash | 169 | 14,584 | 220 |
| 4 | 13:37:28 | toolUse | bash | 201 | 14,753 | 15,661 |
| 5 | 13:37:46 | toolUse | todo | 4,857 | 14,954 | 217 |
| 6 | 13:37:52 | toolUse | todo | 522 | 19,811 | 184 |
| 7 | 13:37:57 | toolUse | bash | 341 | 20,333 | 124 |
| 8 | 13:37:59 | toolUse | bash | 191 | 20,674 | 61 |
| 9 | 13:38:01 | toolUse | read | 61 | 20,926 | 47 |
| 10 | 13:42:24 | toolUse | bash | 472 | 21,034 | 8,849 |
| 11 | 13:42:36 | toolUse | read | 4,637 | 21,506 | 46 |
| 12 | 13:42:55 | toolUse | bash | 474 | 26,189 | 534 |
| 13 | 13:42:59 | toolUse | read | 289 | 26,663 | 47 |
| 14 | 13:43:12 | toolUse | todo | 474 | 26,999 | 369 |
| 15 | 13:43:15 | toolUse | todo | 125 | 27,473 | 55 |
| 16 | 13:43:20 | toolUse | bash | 61 | 27,653 | 143 |
| 17 | 13:43:28 | stop | — | 209 | 27,714 | 266 |

Sum: 27,625 uncached input, 345,645 cache read, 26,950 output, 400,220 total.

## Journal accounting

The service journal (`rustingstrata-inkling.service`) records 17 finished requests in `14:30:18 .. 14:43:28` local (+01:00), totaling 26,950 completion tokens and 755.7 s of decode. They match the 17 assistant turns one-for-one; this jcode session made no title-fork or composer-prediction requests. Three earlier requests at `14:28:58-14:29:15` belong to the cleared predecessor jcode session `guppy` and are excluded; one of those hit `finish=length`.

`token_usage.request_elapsed_ms` sums to 818.179 s (provider wait including prefill, decode and HTTP overhead), close to the 820.728 s user-prompt-to-final wall time; the difference includes 1.829 s of tool execution and client overhead. The service journal decode time (755.7 s) is only generation time on the Inkling engine.

The first write-like bash command at 13:37:28 took 15,661 output tokens on the 14,954-token prompt (422.3 s decode at 37.1 tok/s); after rendering and image feedback, the model rewrote the SVG at 13:42:24 (8,849 output tokens, 261.4 s decode at 33.8 tok/s). The final assistant turn at 13:43:28 was a normal `stop`. No task turn hit `finish=length`.

## Caveats

- This is one observational jcode agent session, not a controlled benchmark; it includes tool execution time and three image reads.
- jcode's transport log records orphaned tool-output reordering warnings; there were no Safety-injected missing-output lines and all calls hit the local Inkling endpoint.
- The three predecessor `guppy` requests are excluded from the 17-request accounting; one of them hit `finish=length`.
- The journal decode time includes only generation time on the Inkling service; request wall time also includes prefill and tool execution.
- The session used the pi LoRA adapter (96 attention targets) and `--reasoning-effort high`; results without the adapter or at a different reasoning effort are not comparable.
- The prompt was supplied via the 461-byte `./prompt` file; the jcode user message was `read ./prompt`.
