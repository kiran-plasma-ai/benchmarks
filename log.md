# Log

## 2026-12-14

- Created this v22 Inkling benchmark bundle after the v21 Inkling bundle; this one records `integration/v184-engine` at `82afbc15` (upstream `ea248e2a` + local engine patches, including the Inkling2 unique tool-call ID fix) and the completed jcode pelican task.
- Captured the host snapshot after the v22 service restart: RX 6800 XT, RADV / Mesa 26.3.2-arch3.2, 31 GiB RAM, 14,706,847,744 / 17,163,091,968 B VRAM used while serving.
- Ran the built-in `bench` with the served model, LoRA adapter, projector and flags after stopping the service: pp 512 / 4096 / 20000, tg 128, reps 2, Vulkan, q4 KV, chunk 512, VRAM margin 1024. Results in `bench/results/20261214-v22-standard-bench.*` and `03_results/2026-12-14-v22-benchmark.md`. Service restarted active at 14:47:40.
- Recorded the completed jcode pelican SVG task from session `session_nautilus_1797254986400_bbb39bdea0991243` (title `read ./prompt`): 17 assistant turns, 16 tool calls, 26,950 output tokens, 27,625 uncached input, 345,645 cache-read, 400,220 total tokens; 13m41s task wall time (820.7 s user prompt to final assistant). Extracted JSON and prompt in `03_results/data/`.
- Included the generated SVG (7,035 B, 900x640, 7 animate + 6 animateTransform, XML valid) and a rendered PNG preview (45,667 B, 900x640) in `03_results/`.
- Accounted for the 17 service journal requests (26,950 output tokens, 755.7 s decode): one-for-one with the 17 assistant turns; no title-fork or composer-prediction requests. Three earlier requests from the cleared predecessor session `guppy` (14:28:58-14:29:15, one `finish=length`) are excluded.
- v22 unique tool-call IDs appear as `call_9_0` ... `call_24_0`; no `Safety-injected missing tool output` lines occurred in the session. jcode still logs `[openrouter] Dropped N orphaned tool output(s) during re-ordering`; noted as a harness-side caveat.
- Open: no loop detector. The task completed without `finish=length`; the predecessor guppy attempt did hit `finish=length`.
- Open: three `read` tool results returned images (`image_count=1`); all 17 API calls went to the local Inkling endpoint, no external provider calls.
- Open: the JSON `chunk` field is hardcoded to 1 by the Inkling2 bench path; the effective chunk is 512 via `STRATA_DS_PF_TOKENS=512`.
- Open: no Inkling calibration profile is present in `~/.cache/rusting_strata`; service flags are explicit in the unit.
- Open: no remote configured; this repo is prepared for later publication.
- Note for service operators: invoke the engine through a path whose basename is `rustingstrata` (for example a symlink `rustingstrata -> rustingstrata-v22`); `llm-visuals` rejects versioned basenames and attaches as generic `llm` without polling `/api/stats`.
- Note on sampling: Inkling 2 uses GGUF defaults (temp 1.0, top_k 0, top_p 1.0, min_p 0.0); do not carry over Qwen4's top-k/top-p/penalties/DRY/force-sampling flags. The pi LoRA adapter was trained/evaluated at reasoning effort high.
