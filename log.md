# Log

## 2026-12-14

- Created this MTP4-tuned v22 benchmark bundle from the sibling v22 bundle and the completed jcode pelican task `session_octopus_1797266560418_3091f69fcbb68c91`. It records `integration/v184-engine` at `82afbc15` (upstream `ea248e2a` + 9 local engine commits).
- Service tuning recorded in the unit: `--mtp 4`, `--min-p 0.01`, `--presence-penalty 1.5`, `--repeat-penalty 1.0`, `--thinking-budget 8192`, `--kv q4`, `--temp 1.0`; DRY and the old repeat penalty 1.05 guard removed, `--force-sampling` kept.
- Captured the host snapshot while the MTP4 service was active: RX 6800 XT, RADV / Mesa 26.3.2-arch3.2, 31 GiB RAM, 14,366,044,160 B VRAM used while serving.
- Ran the built-in `bench` with the served flags after stopping the service: pp 512 / 4096 / 20000, tg 128, reps 2, Vulkan, q4 KV, chunk 4096, MTP 4, short 129, VRAM margin 1024. Results in `bench/results/20261214-v22-mtp4-standard-bench.*` and `03_results/2026-12-14-v22-mtp4-benchmark.md`.
- Recorded the completed jcode v1.7.0 pelican SVG task: 8 assistant turns, 7 tool calls (bash 4, write 3), 31,283 output tokens, 32,537 uncached input, 114,847 cache read, 178,667 total tokens, 319.9 s task wall time.
- Included the generated standalone SVG (6,395 bytes, 6 `<animate>` + 5 `<animateTransform>`), the final HTML wrapper (6,919 bytes), and a rendered PNG preview (800x500) in `03_results/`.
- Accounted for all 8 service journal requests (31,283 output tokens, 283.45 s decode): one-to-one match with the 8 assistant turns, no retry/composer/recap calls. A preceding aborted launch's 0-token cut request is excluded.
- MTP4 improved bench decode over the sibling v22 MTP1 run: 268.6 / 255.4 / 247.5 vs 172.2 / 159.1 / 155.4 tok/s; prefill within ~0.5% at 4K/20K.
- Added the observational pelican rate and explained it against the controlled bench: 110.4 tok/s weighted journal decode (31,283 tokens / 283.45 s; per-request 92.2-208.7), 97.8 tok/s wall-clock (31,283 / 319.9 s), 49.4% aggregate MTP draft acceptance (20,749/41,967) versus 255.4 tok/s controlled bench at 4K with 100% MTP acceptance. See README, benchmark report, and pelican report.
- Open: pp 512 prefill has only two reps (min 707.9, max 903.9 tok/s); add more reps before publishing a tight pp 512 number.
- Open: no loop detector was installed. All turns stopped normally, including the final `stop` turn. Earlier attempts on the same model looped; one successful session does not establish loop rate.
- Open: no remote configured; this repo is prepared for later publication.
- Note for service operators: invoke the engine through a path whose basename is `rustingstrata` (for example a symlink `rustingstrata -> rustingstrata-v22`); `llm-visuals` rejects versioned basenames and attaches as generic `llm` without polling `/api/stats`.
