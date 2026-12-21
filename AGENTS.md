# Benchmark repository rules

This branch records the v31 card-aligned service: Qwen4-35B-A3B ISTA GSQ-RCO Q3_K + Q8 ngram on RustingStrata 1.8.7 (`main` = upstream v1.8.7 + local patches) over Vulkan with MTP3 and card-aligned sampling, including the engine v30→v187 A/B, a 45K-token recall A/B, model screening, long-context findings, and one completed omp pelican task. Keep every number traceable to a file here.

1. Change one variable at a time: binary, model, ngram table, KV mode, context, MTP, sampling, or service environment.
2. Never restart the service under a running benchmark.
3. Do not include hostnames, private IP addresses, access keys, or model prompts with user data.
4. A rate measured while another client is running is observational, not a benchmark. Mark live data as observational.
5. Keep the service flags with the number. The unit is [rustingstrata-qwen4-q3k.service](02_service/units/rustingstrata-qwen4-q3k.service).
6. Do not claim a loop rate without a detector and a replayable corpus. Repeated identical tool calls observed in session transcripts are recorded as qualitative loop findings, not rates.
7. Update `log.md` and the relevant dated result when adding a new window or session.
8. Results carry the engine binary SHA and model/ngram file sizes. v31 binary SHA-256 `a5c4457fc156ab1e640ea8959288e2a6bf02021d6696e6e3a7a5fd021ff24ae3`; model 16,614,736,160 B; ngram Q8 table 21,760,487,616 B (same table as the v29 Ora bundle).
9. Keep the benchmark and session tables in their dated result pages; do not merge single-session results into the controlled benchmark table.
10. The v31 build is fork `main` at `cc91f064` = upstream RustingStrata `580833b7` (v1.8.7) + local merge + RADV `hd=64` (`ldkv4`) tiled-attention fix (`ab15328a`) + `.repobeagleignore`. Qwen4 runs the main `gpu_model` Vulkan path; MTP draft head is loaded from the GGUF (`--mtp 3`).
11. Sampling on this branch is the card-aligned Qwen4 thinking-mode profile enforced service-side: `--force-sampling --temp 1.0 --top-k 20 --top-p 0.95 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0`, `--thinking-budget 8192`, DRY floor 0.8 (unit default), effort `high` via `STRATA_REASONING_EFFORT` default. Client `extra_body` sampling cannot override it.

The live machine is shared. Read `/api/stats` before starting load. Stop or restart only the service named in the result.
