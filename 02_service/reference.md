# Service

- Engine: RustingStrata 1.8.7, fork `main` at `cc91f064a687f7019577df4c28f43a9dde8277d1` (upstream `580833b7` v1.8.7 + local merge `d39ce0d8` + RADV `hd=64` `ldkv4` fix `ab15328a` + `.repobeagleignore`), binary `bin/v31/rustingstrata`, SHA-256 `a5c4457fc156ab1e640ea8959288e2a6bf02021d6696e6e3a7a5fd021ff24ae3`.
- Model: `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-Q3_K`, single file `Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf`, 16,614,736,160 B (the file set is complete; the release ships one shard under a two-shard name).
- Ngram/PLE table: `Qwen4-35B-A3B-ngram-Q8_0.gguf`, 21,760,487,616 B, SHA-256 `0d6fdae2bf06db3dc0275cc307f147b2b4f74d0c1406f22713a6ee45ce4e31ec`, via `--ple`.
- Vision: `mmproj-Qwen4-35B-A3B-BF16.gguf`, 902,822,144 B.
- Unit: [rustingstrata-qwen4-q3k.service](units/rustingstrata-qwen4-q3k.service) — Vulkan, ctx 131072, KV q4, MTP 3, chunk default 4096, host KV (`STRATA_KV_HOST=all`), adaptive MTP, prompt-cache 2048 MB/4 entries.
- Sampling (card-aligned Qwen4 thinking-mode profile, enforced service-side via `--force-sampling`): temp 1.0, top-k 20, top-p 0.95, min-p 0.0, presence 0.0, repeat 1.0, DRY floor 0.8 (unit default), `--thinking-budget 8192`, reasoning effort `high`.
- Client notes: `omp` provider sends temp 0.8 + DRY 0.8/1.75/2, all overridden by `--force-sampling`; `jcode` `qwen4-eval` sends temp 1.0/penalty 1.5, likewise overridden. `omp` was configured with `replayReasoningContent: true` and `maxTokens: 32768` on 2026-12-21 (was 16384) — the 16K ceiling caused `finish=length` truncation in all pre-fix agent runs.

## History on this branch

- 2026-12-16 service (`v29`): Ora 2.6bpw + Q8 engram, no force-sampling, presence 1.5, thinking-budget present → see `qwen4-ora26-v29-mtp4` branch.
- 2026-12-17: ISTA Q3_K service with temp 1.0/presence 1.5/reasoning high, no force-sampling → jcode pelican died on `finish=cut` at 36,944 output tokens (see `qwen4-q3k-pelican-20261217` in the working bench dir).
- 2026-12-21 (this branch): upstream merged to v1.8.7, card-aligned sampling, `--force-sampling`, `--thinking-budget 8192` restored.
