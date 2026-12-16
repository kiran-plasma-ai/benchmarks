# Benchmark repository rules

This branch records the v29 measured service: Qwen4-35B-A3B Ora 2.6bpw + Q8_0 engram on RustingStrata 1.8.5 (`integration/v185-patches`) over Vulkan with MTP4 and full expert residency, including one completed jcode pelican task. Keep every number traceable to a file here.

1. Change one variable at a time: binary, model, engram table, KV mode, context, MTP, sampling, or service environment.
2. Never restart the service under a running benchmark.
3. Do not include hostnames, private IP addresses, access keys, or model prompts with user data.
4. A rate measured while another client is running is observational, not a benchmark. Mark live data as observational.
5. Keep the service flags with the number. Copy the unit into `02_service/units/` when flags change.
6. Do not claim a loop rate without a detector and a replayable corpus. Long tool-call or thinking responses are not classified here.
7. Update `log.md` and the relevant dated result when adding a new window or session.
8. Use the engine binary SHA and model/engram file sizes and hashes in every result title.
9. Keep the benchmark and session tables in their dated result pages; do not merge single-session results into the controlled benchmark table.
10. The v29 build is upstream RustingStrata `16f54463` (`v1.8.5`) plus 26 local commits on `integration/v185-patches` at `ba920fca`; it includes Inkling/Qwen4 engine patches, v23–v28 engine work (pool, GPU top-k, fused decode, tiled attention/Q4_K warp GEMV), prompt-cache streaming, f16 dot GEMM, warm-up, cvec, and Inkling2 live stats. Qwen4's path is the main `gpu_model` Vulkan path.
11. The v29 service uses Q8 engram via `--ple`, all 10,496 experts resident, `--force-sampling` removed, and `--thinking-budget` removed. jcode `qwen4-eval` `extra_body` sampling applies to agent traffic; label the effective sampling profile when recording results.

The live service is a shared machine. Read `/api/stats` and the `llm-visuals` database before starting load. Stop or restart only the service named in the result.
