# v30 → v187 engine A/B (2026-12-21)

Controlled `rustingstrata bench` on the same ISTA Q3_K weights, same host, back to back. Only the binary changed: `bin/v30` (upstream v1.8.5 `2dea668d` + local patches) vs `bin/v31` (v187: upstream v1.8.7 `580833b7` + local merge + RADV `ldkv4` fix).

Binary SHA-256 (v31): `a5c4457fc156ab1e640ea8959288e2a6bf02021d6696e6e3a7a5fd021ff24ae3`. Model 16,614,736,160 B; ngram Q8 table 21,760,487,616 B.

| Window (tokens) | v30 prefill mean | v187 prefill mean | v30 decode mean | v187 decode mean |
|---|---:|---:|---:|---:|
| 1 (short prompt) | 610.7 | **703.1** (+15.1%) | 232.0 | **238.2** (+2.7%) |
| 2 (4K) | 1532.9 | **1565.3** (+2.1%) | 225.4 | **229.0** (+1.6%) |
| 3 (20K) | 1434.2 | **1467.5** (+2.3%) | 204.5 | **206.3** (+0.9%) |

Raw JSON: [old](bench/results/20261221-v30-vs-v187-old.json) / [new](bench/results/20261221-v30-vs-v187-new.json) (strata.bench.v1), logs alongside.

**Verdict:** the v1.8.7 merge is a small uniform win; no regression on any window. All 10,496 experts resident in both runs.
