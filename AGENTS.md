# Benchmark repository rules

This branch records the tuned Inkling service: Inkling-2-Mini UD-Q3_K_XL + Pi LoRA on RustingStrata 1.8.7 v31 over Vulkan with force-sampled temp 0.6 / min-p 0.0, including the sampling-corruption isolation matrix and one completed omp pelican task. Keep every number traceable to a file here.

1. Change one variable at a time: binary, model, LoRA, KV mode, chunk, sampling, or service environment.
2. Never restart the service under a running benchmark.
3. Do not include hostnames, private IP addresses, access keys, or model prompts with user data.
4. A rate measured while another client is running is observational, not a benchmark.
5. Keep the service flags with the number. The unit is [rustingstrata-inkling.service](02_service/units/rustingstrata-inkling.service).
6. Do not claim a loop rate without a detector and a replayable corpus.
7. Update `log.md` and the relevant dated result when adding a new window or session.
8. Results carry the engine binary SHA (`a5c4457fc156ab1e640ea8959288e2a6bf02021d6696e6e3a7a5fd021ff24ae3`) and model file sizes (model 13,631,779,296 B; LoRA 26,752,000 B).
9. `--min-p` must stay 0.0 on this branch: min-p 0.1 at temp 0.6 is the demonstrated corruption trigger (see [tweaks](03_results/2026-12-21-inkling-v31-tweaks.md)).
10. `--force-sampling` must stay enabled: without it, client sampling overrides the unit profile.

The live machine is shared. Read `/api/stats` before starting load. Stop or restart only the service named in the result.
