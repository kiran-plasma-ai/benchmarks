# Log

## 2026-12-14

- Created this Inkling 2 Mini Q3_K_XL + pi LoRA v21 benchmark bundle after `mdrecall`/memory noted the existing Qwen4 v21 bundle; this one records the same `integration/v184-engine` build plus Inkling2 LoRA support (`f53261e4`).
- Captured the host snapshot while the Inkling service was active: RX 6800 XT, RADV / Mesa 26.3.2-arch3.2, 31 GiB RAM, 13.84 GiB / 15.98 GiB VRAM used.
- Ran the built-in `bench` with the served model, LoRA adapter, projector and flags after stopping the service: pp 512 / 4096 / 20000, tg 128, reps 2, Vulkan, q4 KV, chunk 512, VRAM margin 1024. Results in `bench/results/20261214-v21-standard-bench.*` and `03_results/2026-12-14-v21-benchmark.md`.
- Recorded the completed pelican SVG task from the omp session log `01a27498-dbbb-73f6-a44b-85742f437f82`: 17 assistant turns, 29,291 output tokens, 468,687 total tokens, 1,064.2 s prompt-to-final-assistant wall time. Extracted JSON and prompt in `03_results/data/`.
- Included the generated SVG (6,129 B) and a rendered PNG preview (35,149 B) in `03_results/`.
- Accounted for the 19 service journal requests (29,922 output tokens): 17 assistant turns plus title-fork (552, finish=length) and composer-prediction (79). Four image-question calls went to kimi-code/k3 externally, not Inkling.
- Open: no loop detector. One title-fork request hit `finish=length`; no task assistant turn did.
- Open: the JSON `chunk` field is hardcoded to 1 by the Inkling2 bench path; the effective chunk is 512 via `STRATA_DS_PF_TOKENS=512`.
- Open: no Inkling calibration profile is present in `~/.cache/rusting_strata`; service flags are explicit in the unit.
- Open: no remote configured; this repo is prepared for later publication.
- Note for service operators: invoke the engine through a path whose basename is `rustingstrata` (for example a symlink `rustingstrata -> rustingstrata-v21`); `llm-visuals` rejects versioned basenames and attaches as generic `llm` without polling `/api/stats`.
- Note on sampling: Inkling 2 uses GGUF defaults (temp 1.0, top_k 0, top_p 1.0, min_p 0.0); do not carry over Qwen4's top-k/top-p/penalties/DRY/force-sampling flags. The pi LoRA adapter was trained/evaluated at reasoning effort high.
