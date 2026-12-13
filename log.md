# Log

## 2026-12-13

- MoE sub-stage profile on the gather build with `STRATA_PF_PROF=1`:
| stage | 32K | 70K |
|---|---:|---:|
| routed gate | 8.2% | 7.8% |
| routed up | 8.9% | 8.5% |
| routed down | **9.7%** | **9.4%** |
| shared gate/up | 2.3% | 2.2% |
| shared down | 0.9% | 0.9% |
| combine/hc | 2.1% | 2.0% |
| copy | 0.0% | 0.0% |
- The full MoE block is about one third of prefill. Down is the largest single expert GEMM; gate+up together are about 17%.
- Gate/up fusion would save one launch and gate-buffer traffic, not the GEMM arithmetic. The expected return is below the risk of a dual-weight shader.
- Tried a small-tile DP split for grouped MoE GEMM. `gemmi_dp` already handles all non-cooperative tiles; the extra dispatch duplicated work and regressed 4K/32K/70K. Reverted; no MoE code change retained.
- Built-in `bench` hot-path comparison:
| build | 4K prefill | 32K prefill | 70K prefill |
|---|---:|---:|---:|
| pre-gather | 1615.9 | 1147.5 | 815.9 |
| gather | 1632.6 | 1431.4 | 1368.1 |
| gather + device grouping | 1488.2 | 1436.9 | 1371.0 |
- Device MoE grouping regressed 4K by 8.8% and was flat at 32K/70K. It added a per-layer GPU dispatch and offset readback; the CPU grouping was cheaper. Reverted the grouping-only changes.
- Added a Vulkan QSA gather prefill kernel on `perf/prefill-speed`
  (head_dim 256, query group 8) and compared it with the mask/tile path
  on the same Ora configuration.
  - 32K server prefill: gather 1,390.6 tok/s, mask 1,099.4 tok/s on the
    profiled runs; clean prompt timing was 1,436.4 versus 1,135.4 tok/s.
  - 32K attention per chunk fell from 0.96-2.47 s to 0.74-0.82 s.
  - 70K clean prefill: gather 1,388.7 tok/s, mask 811.2 tok/s (+71%).
  - Post-gather profile: 32K MoE 32.1%, attention 24.4%, delta 17.9%,
    pre 10.5%, post 8.3%; 70K MoE 30.5%, attention 25.2%, delta 17.4%,
    pre 10.2%, post 8.1%, `qsa_sel` 4.8%.
  - Attention is flat at ~0.73-0.80 s a 4K chunk through 70K with
    gather. The next target is MoE routing/GEMM, then delta/pre/post.
  - 9K parity returned `READY` on both paths. At 32K both returned the
    requested `READY`; one path added a period, consistent with the
    documented f32-gather versus f16-tile rounding difference.
- Profiled prefill with `STRATA_PF_PROF=1` at 4K and 32K on the live
  Ora configuration. The profiler waits at every stage, so its absolute
  rates are not acceptance numbers.
  | depth | MoE | attention | delta | pre | post | qsa_sel |
  |---|---:|---:|---:|---:|---:|---:|
  | 4K | 40.8% | 11.6% | 19.9% | 13.0% | 9.3% | 1.1% |
  | 32K | 26.0% | 39.1% | 14.3% | 8.5% | 6.8% | 2.3% |
- At 32K, attention grew from 295 ms in the first 4K chunk to 2,458 ms
  in the last. MoE stayed near 0.9-1.0 s a chunk.
- Disabling host-KV staging (`STRATA_HA_NO_STAGE=1`) reduced 32K prefill
  to 1,036.4 tok/s, versus 1,120.1 with staging. Staging is still worth
  keeping, but its full-prefix copy is a target.
- Added the profile CSVs/JSONL/metadata under `bench/results/`.
- Branch `perf/prefill-speed` created for engine work; integration and
  production remain unchanged.
- Benchmarked huihui abliterated ISTA IQ3_XXS with the RustingStrata
  Qwen4 Ora PLE shard. The shard-2 hash is
  `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`.
- Cold prefill, one run per row:
  | target | abliterated | Ora |
  |---|---:|---:|
  | 4K | 1439.1 | 1351.0 |
  | 32K | 1187.0 | 1127.6 |
  | 70K | 837.3 | 809.9 |
- 64-token decode with the same prompt:
  | target | abliterated | Ora |
  |---|---:|---:|
  | 4K | 91.6 | 110.7 |
  | 32K | 111.1 | 114.3 |
- Abliterated loaded 8,303 of 10,496 experts on GPU and left 2,193 on
  CPU. VRAM was 16.1-16.2 GB. Ora uses all experts and about 14.4 GB.
- Tight-VRAM abliterated run at `--vram-margin 256` loaded 10,143 of
  10,496 experts and used 16.83 GB. Prefill regressed to 1099.8 / 963.8 /
  720.9 tok/s at 4K / 32K / 70K, versus 1439.1 / 1187.0 / 837.3 at the
  1024 MB margin. Decode was unchanged: 90.3 / 114.3 tok/s.
- Conclusion: do not trade prefill workspace for the last experts. Keep
  the 1024 MB margin.
- Kept Ora live. The abliterated model is available but not deployed.
- Cleanup: kept one RustingStrata unit (`rustingstrata-iq2s`), one
  llama.cpp unit (`llama-server-inkling`), the Ora model, the Inkling
  reference, and the abliterated model. Other models and unit files were
  archived/removed.
- Inkling: the local GGUF hash matches the current unsloth file; no new
  Inkling GGUF update.

## 2026-12-12

- Added `bench/prefill.py`, which runs controlled OpenAI-compatible prefill
  measurements and writes CSV, JSONL, and metadata per run.
- Added `bench/README.md` with the cold-prefix, ABBA, parity, and acceptance
  rules.
- Stored a smoke run as `bench/results/20261212-script-smoke.*`. It verifies
  the runner and is not a configuration comparison: one 1,093-token cold
  prompt at 515.1 tok/s prefill.
- Ran calibration with the same 128K q4/host-KV service settings. Best
  profile: chunk 4096, mtp 1, short 129. The bounded calibration matrix only
  went to 2048 prompt tokens, so its chunk comparison did not cover long
  prompts.
- Ran an ABBA chunk test on cold 4K/32K/70K prompts with MTP4 and host KV:
  | target | chunk 2048 median | chunk 4096 median | gain |
  |---|---:|---:|---:|
  | 4K | 1296.4 | 1351.0 | +4.22% |
  | 32K | 1102.0 | 1127.6 | +2.32% |
  | 70K | 791.1 | 809.9 | +2.38% |
- Kept chunk 2048 in production: the long-prompt gain is below the 5%
  acceptance threshold, while chunk 4096 consumes the larger prefill buffer.
- Stored the raw ABBA CSVs/JSONL/metadata, summary, calibration report, and
  calibration profile under `bench/results/`.

## 2026-12-10

- Created this benchmark repo because `mdrecall` found no existing Ora 2.6 benchmark. The closest existing repo covers IQ2_S.
- Captured hardware while the service was live: RX 6800 XT, RADV/Mesa 26.3.1, 31 GiB RAM.
- Exported 1,474 requests for service PID 1823225 from `llm-visuals`.
- Recorded 97.1% prefix-cache reuse, 143.5 tok/s decode median, 329.9 tok/s prefill median, and 785.2 tok/s cold prefill.
- Recorded 75.5% median MTP acceptance.
- Ran readiness checks: Python gcd, exact JSON, image OCR.
- Open: no Ora calibration file. The service used defaults.
- Open: no loop detector. The 16,401-token tool-call response is unclassified.
- Open: compare calibrated cold prefill against this baseline.
