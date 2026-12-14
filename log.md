# Log

## 2026-12-14

- Created this v22 benchmark bundle from the v21 bundle and the completed jcode pelican task. It records `integration/v184-engine` at `82afbc15` (upstream `ea248e2a` + 9 local engine commits; v22 adds the Inkling2 unique tool-call ID fix).
- Captured the host snapshot while the service was active: RX 6800 XT, RADV / Mesa 26.3.2-arch3.2, 31 GiB RAM.
- Ran the built-in `bench` with the served flags after stopping the service: pp 512 / 4096 / 20000, tg 128, reps 2, Vulkan, q4 KV, chunk 4096, MTP 1, short 129, VRAM margin 1024. Results in `bench/results/20261214-v22-standard-bench.*` and `03_results/2026-12-14-v22-benchmark.md`.
- Recorded the completed jcode v1.7.0 pelican SVG task (`session_hatchling_1797256203400_bebd364b22f1424f`): 9 assistant turns, 9 tool calls (4 read, 5 bash), 23,841 output tokens, 25,108 uncached input, 138,552 cache read, 187,501 total tokens, 312.9 s task wall time. Extracted JSON and prompt in `03_results/data/`.
- Included the generated SVG (5,503 bytes, 6 `<animateTransform>` elements) and a rendered PNG preview (800x569) in `03_results/`.
- Accounted for all 9 service journal requests (23,841 output tokens, 282.46 s decode): exact one-to-one match with the 9 assistant turns, no retry/composer/recap calls.
- Open: pp 512 prefill has only two reps (min 497.4, max 900.3 tok/s); add more reps before publishing a tight pp 512 number.
- Open: no loop detector was installed. All turns stopped normally, including the final `stop` turn.
- Open: no remote configured; this repo is prepared for later publication.
- Note for service operators: invoke the engine through a path whose basename is `rustingstrata` (for example a symlink `rustingstrata -> rustingstrata-v22`); `llm-visuals` rejects versioned basenames and attaches as generic `llm` without polling `/api/stats`.
