---
type: Index
title: "Qwen4 ISTA Q3_K v31 card-aligned benchmark bundle index"
description: "Entry points for the RX 6800 XT Qwen4-35B-A3B GSQ-RCO Q3_K RustingStrata 1.8.7 v31 card-aligned benchmark bundle."
generated:
  by: "agent:omp"
  at: "2026-12-21T18:45:00+01:00"
---
# Index

| page | purpose |
|---|---|
| [README](README.md) | summary, results, reproduce, caveats |
| [Context](CONTEXT.md) | model, service, reproduce commands |
| [Hardware](01_hardware/reference.md) | GPU, VRAM, host |
| [Service](02_service/reference.md) | files, binary, sampling, unit |
| [Engine A/B v30→v187](03_results/2026-12-21-v30-vs-v187-engine-bench.md) | controlled bench, only the binary changed |
| [45K recall A/B](03_results/2026-12-21-45k-recall-ab.md) | KV q4 vs f16 × sampling matrix |
| [Model screening](03_results/2026-12-21-model-screening.md) | Q4_K_S, Ora, Pi LoRA, blackadder rejections |
| [Long-context findings](03_results/2026-12-21-qwen4-long-context-findings.md) | the 40–50K problem: root causes and fix set |
| [Pelican result](03_results/2026-12-21-pelican-q3k-cardaligned-omp.md) | omp session tokens, wall time, MTP |
| [Pelican SVG](03_results/pelican-bike.svg) | animated generated artifact |
| [Pelican PNG](03_results/pelican-bike.png) | static preview |
| [Bench JSON](bench/results/20261221-v30-vs-v187-new.json) | strata.bench.v1 raw result (v187) |
| [Host JSON](01_hardware/output/host-20261221.json) | raw hardware capture |
| [Log](log.md) | changes and open work |
| [llms.txt](llms.txt) | one-file install and numbers |
