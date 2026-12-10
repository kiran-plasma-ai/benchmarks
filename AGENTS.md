# Benchmark repository rules

This repo records one measured service. Keep every number traceable to a file here.

1. Change one variable at a time: binary, model, KV mode, context, MTP, or sampling.
2. Never restart the service under a running benchmark.
3. Do not include hostnames, private IP addresses, access keys, or model prompts with user data.
4. A rate measured while another client is running is not a benchmark. Mark live data as observational.
5. Keep the service flags with the number. Copy the unit into `02_service/units/` when flags change.
6. Do not claim a loop rate without a detector and a replayable corpus. Long tool-call responses are not classified here.
7. Update `03_results/data/summary-20261210.json`, the CSV, and `log.md` when adding a new window.
8. Use the engine binary SHA and model file sizes in every result title.

The live service is a shared machine. Read `/api/stats` and the `llm-visuals` database before starting load. Stop or restart only the service named in the result.
