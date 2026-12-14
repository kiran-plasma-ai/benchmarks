# Log

## 2026-12-14

- Created this v21 benchmark bundle after `mdrecall` found the earlier Ora 2.6bpw bundle (2026-12-10) and the IQ2_S bundle; this one records the `integration/v184-engine` build (upstream `ea248e2a` + 8 local engine commits) and the completed pelican agent task.
- Captured the host snapshot while the service was active: RX 6800 XT, RADV / Mesa 26.3.2-arch3.2, 31 GiB RAM.
- Ran the built-in `bench` with the served flags after stopping the service: pp 512 / 4096 / 20000, tg 128, reps 2, Vulkan, q4 KV, chunk 4096, MTP 1, short 129, VRAM margin 1024. Results in `bench/results/20261214-v21-standard-bench.*` and `03_results/2026-12-14-v21-benchmark.md`.
- Recorded the completed pelican SVG task from the omp session log: 7 task assistant turns, 47,461 output tokens, 187,123 task total tokens, 470.4 s task wall time; full session 47,503 assistant output tokens and 744.9 s through the recap event. Extracted JSON and prompt in `03_results/data/`.
- Included the generated SVG and a rendered PNG preview in `03_results/`.
- Accounted for the 11 service journal requests (49,460 output tokens): 8 assistant turns plus cut retry (1,035), composer-prediction (431), and recap (491).
- Open: no loop detector. The first pelican turn hit `finish=length` at 16,384 thinking-only tokens before the retry succeeded.
- Open: the pp 512 prefill has only two reps (min 664.4, max 897.3 tok/s); add more reps before publishing a tight pp 512 number.
- Open: no remote configured; this repo is prepared for later publication.
- Note for service operators: invoke the engine through a path whose basename is `rustingstrata` (for example a symlink `rustingstrata -> rustingstrata-v21`); `llm-visuals` rejects versioned basenames and attaches as generic `llm` without polling `/api/stats`.
