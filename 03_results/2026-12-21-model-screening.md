# Model screening (2026-12-21)

Alternatives to the ISTA Q3_K service profile, tested on v31 with the same pelican agent task (`omp` headless, card-aligned service sampling unless noted) and rejected. Summaries in [data/](data/). All runs observational unless stated.

## ISTA GSQ-RCO Q4_K_S — rejected

Single file 20.9 GB (downloaded to `/var/tmp/qwen4-q4ks`, deleted after the test). Extra 4.3 GB of weights pushed ~2,300 experts out of VRAM onto the CPU pool (6,941/10,496 GPU-resident vs 9,230 on Q3_K).

| Metric @ 52K ctx | Q3_K | Q4_K_S |
|---|---:|---:|
| Prefill | 1,546 tok/s | 943–1,259 tok/s |
| Decode | 141–152 tok/s | 80–94 tok/s |
| Expert hit rate | 99.8–99.9% | 96.1–98.5% |
| 45K exact recall (greedy) | 5/5 | 5/5 |

No quality payoff (extra bits go to dense/shared projections, routed experts stay low-bit); strictly slower. Deleted.

## Ora 2.6bpw (with Q8 ngram + MTP4) — rejected for agent work

`rustingstrata-iq2s.service` moved to v31 and card-aligned sampling. Head-to-head pelican (`omp`):

| Metric | Q3_K (card-aligned) | Ora (card-aligned) |
|---|---:|---:|
| Completion | finished 9m14s | **deadline, no SVG** |
| 45K exact recall (greedy) | 5/5 | **0/5** — misreads exact strings from its own context (`gitee.com`, wrong email domains) |
| Behavior | — | distrusts correct tool outputs ("corrupted/garbled"), loops on probes |

Decode rate is fine (~118 tok/s weighted, slightly above Q3_K's 110) but the 2.6bpw weights corrupt exact-string handling — the same symptom class as the earlier Qwen4 misreading incidents. Unit kept for non-agent use; not the agent profile.

## harness-hub Pi LoRA on Qwen4 — rejected (Vulkan cost, no gain)

`Qwen4-35B-A3B-pi-adapted-lora-F16.gguf`, 13.8 MB (kept at `~/models/qwen4/`). Attention-only (10 QSA layers × q/k/v/output), no expert tensors, so no token-by-token prefill fallback — but the adapter is held as F32 (1,040 MB host RAM) and applied partly on CPU.

| Metric | Q3_K base | Q3_K + Pi LoRA |
|---|---:|---:|
| Uncached prefill | ~1,200–1,500 tok/s | ~230 tok/s |
| Decode | ~122 tok/s (service) | 96.4 tok/s (−21%) |
| GPU experts | 8,750 | 8,675 |
| Pelican (omp) | finished, valid SVG | deadline, malformed XML (`<g>` mismatch) |

No completion or quality gain to offset the speed loss. `--lora` removed from the unit on 2026-12-21.

## blackadder (darkfibr/blackadder v2.3) — not a replacement

Bare-metal C++17+Vulkan engine, built cleanly (5.1 MB binary). Cannot read ISTA GSQ-RCO files (unsupported GGML type 42 = Q2_0 expert gates). Head-to-head on identical Unsloth UD-Q3_K_XL weights (28 GB, deleted after the test): prefill 208.5 vs our 1,526.5 tok/s (7.3×); decode 17.8–27.8 vs 63.6–71.8 tok/s. README claims (74.5–95.3 tok/s) did not reproduce on this GPU/quant. Interesting features (native MTP, multimodal, Nemotron Mamba-2); worth watching, not adopting.
