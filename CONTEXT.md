---
type: Reference
title: "Context: Qwen4 ISTA Q3_K v31 card-aligned benchmark bundle"
description: "What was measured on RustingStrata 1.8.7 v31 with the Qwen4 ISTA GSQ-RCO Q3_K card-aligned profile on a 16 GB RX 6800 XT, which model and service flags, and how to reproduce."
generated:
  by: "agent:omp"
  at: "2026-12-21T18:45:00+01:00"
---
# Context

## Question

Does the upstream v1.8.7 merge beat v1.8.5 on this host, is the 40–50K-token agent failure an engine bug, which model/adapter alternatives beat ISTA Q3_K, and can the Q3_K service complete the standard pelican SVG agent task end to end under omp?

## Answer

Yes to the merge (small uniform win), no engine bug (sampling/client configuration, detailed in the findings page), no better alternative found (Q4_K_S, Ora, Pi LoRA, blackadder all rejected on evidence), and yes to the pelican task: 9m09s, 63,995 output tokens, 122.1 tok/s weighted decode, 76.9% MTP acceptance, zero truncations, valid animated SVG.

## Model

- `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF`
- Q3_K, single file `Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf`, 16,614,736,160 B (complete set under a two-shard name)
- Q8 ngram/PLE table: `Qwen4-35B-A3B-ngram-Q8_0.gguf`, 21,760,487,616 B, SHA-256 `0d6fdae2bf06db3dc0275cc307f147b2b4f74d0c1406f22713a6ee45ce4e31ec`, via `--ple`
- `mmproj-Qwen4-35B-A3B-BF16.gguf`, 902,822,144 B
- `qwen4exp` architecture, MTP draft head in-GGUF (`--mtp 3`)

## Service

- RustingStrata 1.8.7, fork `main` at `cc91f064a687f7019577df4c28f43a9dde8277d1` (upstream `580833b7` + merge `d39ce0d8` + RADV `ldkv4` fix `ab15328a`), binary SHA-256 `a5c4457fc156ab1e640ea8959288e2a6bf02021d6696e6e3a7a5fd021ff24ae3`
- Vulkan / RADV / Mesa 26.3.2, kernel 7.3.9
- 128K context, KV q4, chunk 4096 (default), MTP 3, host KV (`STRATA_KV_HOST=all`), adaptive MTP, prompt-cache 2048 MB/4 entries
- sampling (card-aligned, service-enforced): temp 1.0, top-k 20, top-p 0.95, min-p 0.0, presence 0.0, repeat 1.0, DRY floor 0.8, `--thinking-budget 8192`, effort `high`; `--force-sampling` so client `extra_body` cannot override
- unit: [rustingstrata-qwen4-q3k.service](02_service/units/rustingstrata-qwen4-q3k.service)

## Reproduce

```sh
hf download ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF \
  Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf --local-dir /var/tmp/qwen4-q3k
# ngram table and mmproj: see 02_service/reference.md

systemctl --user link "$PWD/02_service/units/rustingstrata-qwen4-q3k.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-qwen4-q3k
```

Agent task: standard pelican SVG prompt via `omp` headless (`--auto-approve --max-time 10m`), full coding-assistant system prompt, provider `local` on `127.0.0.1:8882`.

## Evidence

- [Engine A/B](03_results/2026-12-21-v30-vs-v187-engine-bench.md) + [JSON](bench/results/20261221-v30-vs-v187-new.json)
- [45K recall A/B](03_results/2026-12-21-45k-recall-ab.md)
- [Model screening](03_results/2026-12-21-model-screening.md)
- [Long-context findings](03_results/2026-12-21-qwen4-long-context-findings.md)
- [Pelican report](03_results/2026-12-21-pelican-q3k-cardaligned-omp.md), [summary](03_results/data/pelican-summary-20261221.json), [journal](03_results/data/pelican-service-journal-20261221.log)
- [Pelican SVG](03_results/pelican-bike.svg) / [PNG](03_results/pelican-bike.png)
- [Host snapshot](01_hardware/output/host-20261221.json)
