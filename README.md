# Qwen4-35B-A3B ISTA GSQ-RCO Q3_K, RustingStrata 1.8.7 v31, card-aligned sampling

Controlled engine A/B, long-context failure analysis, model screening, and one completed omp pelican task on the RX 6800 XT.

## Headline numbers

- Engine v30→v187 (identical weights, controlled bench): prefill +15.1%/+2.1%/+2.3% on the three standard windows, decode +2.7%/+1.6%/+0.9%. No regressions.
- 45K-token exact recall: KV q4 = f16 = 5/5 under greedy; sampling profile is the variable that corrupts recall, not the engine.
- Pelican (omp, card-aligned): finished 9m09s, 63,995 output tokens, 122.1 tok/s weighted decode, 76.9% MTP acceptance, peak context 87,372, zero truncations. Artifact: [pelican-bike.svg](03_results/pelican-bike.svg).

![pelican render](03_results/pelican-bike.png)

## What this branch settles

The "models break at 40–50K tokens" issue on this service was **model/client configuration, not an engine filling bug**: 16K max-token truncation, a sampling profile mismatched to Qwen4's thinking-mode card (presence 1.5, client-controlled tail sampling), dropped reasoning history, and `reasoning_effort: low`. The fix set (card-aligned sampling enforced with `--force-sampling`, `--thinking-budget 8192`, omp `maxTokens 32768` + `replayReasoningContent`) took the same task from dying at 36,944 tokens to a clean finish at 87K context. Full analysis: [long-context findings](03_results/2026-12-21-qwen4-long-context-findings.md).

Rejected on evidence this day: ISTA Q4_K_S (slower, more CPU spill, no recall gain), Ora 2.6bpw for agent work (misreads exact strings), harness-hub Pi LoRA on Vulkan (−21% decode, no gain), blackadder engine (2.3–7× slower on identical weights).

## Reproduce

```sh
# Engine: fork main at cc91f064 (bin/v31), see RustingStrata repo
# Model + ngram + mmproj paths are in 02_service/reference.md
systemctl --user link "$PWD/02_service/units/rustingstrata-qwen4-q3k.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-qwen4-q3k
```

See [CONTEXT.md](CONTEXT.md) for the full service description and [index](index.md) for all result pages.
