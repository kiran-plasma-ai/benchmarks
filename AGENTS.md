# Benchmark repository rules

This repo records one measured service: Qwen4-35B-A3B Ora 2.6bpw on RustingStrata 1.8.4 v22 over Vulkan with the MTP4/small-quant sampling profile, including one completed jcode pelican task. Keep every number traceable to a file here.

1. Change one variable at a time: binary, model, KV mode, context, MTP, sampling, or service environment.
2. Never restart the service under a running benchmark.
3. Do not include hostnames, private IP addresses, access keys, or model prompts with user data.
4. A rate measured while another client is running is observational, not a benchmark. Mark live data as observational.
5. Keep the service flags with the number. Copy the unit into `02_service/units/` when flags change.
6. Do not claim a loop rate without a detector and a replayable corpus. Long tool-call or thinking responses are not classified here.
7. Update `log.md` and the relevant dated result when adding a new window or session.
8. Use the engine binary SHA and model file sizes in every result title.
9. Keep the benchmark and session tables in their dated result pages; do not merge single-session results into the controlled benchmark table.
10. The v22 binary adds the Inkling2 unique tool-call ID fix over v21; Qwen4's code path is unchanged. Keep that distinction when comparing runs.
11. The MTP4/small-quant profile (`--mtp 4`, `--min-p 0.01`, `--presence-penalty 1.5`, `--repeat-penalty 1.0`, `--thinking-budget 8192`, no DRY) differs from the sibling v22 MTP1 bundle; label which tuning profile a result belongs to.

The live service is a shared machine. Read `/api/stats` and the `llm-visuals` database before starting load. Stop or restart only the service named in the result.
