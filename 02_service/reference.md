---
type: Reference
title: "Service: Qwen4-35B-A3B Ora 2.6bpw on RustingStrata Vulkan"
description: "The model files, engine binary, sampling profile, vision projector, and systemd flags behind the live numbers."
generated:
  by: "agent:omp"
  at: "2026-12-10T21:35:00+01:00"
sources:
  - id: unit
    resource: "units/rustingstrata-ora26.service"
    title: "measured service unit"
  - id: live
    resource: "../03_results/data/ora26-live-20261210.csv"
    title: "live request export"
---
# Service

## Model

Source: [oracomputing/Qwen4-35B-A3B-Ora-GGUF](https://huggingface.co/oracomputing/Qwen4-35B-A3B-Ora-GGUF)

| file | bytes |
|---|---:|
| `Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf` | 11,868,602,656 |
| `Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf` | 11,520,258,240 |
| `mmproj-Qwen4-35B-A3B-BF16.gguf` | 902,822,144 |

Both shards must stay together. The second shard carries `per_layer_token_embd.weight`. The engine loads it through the split-model path; do not pass it as `--ple`.

```sh
mkdir -p /var/tmp/qwen4-ora-2.6bpw
hf download oracomputing/Qwen4-35B-A3B-Ora-GGUF \
  Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf \
  mmproj-Qwen4-35B-A3B-BF16.gguf \
  --local-dir /var/tmp/qwen4-ora-2.6bpw
```

## Engine

| item | value |
|---|---|
| version | RustingStrata 1.8.2 |
| live binary SHA-256 | `ab2eb7dbde8802c12dece1d0038bc46772e37b3c2d5863f75e2c3eddad65e312` |
| backend | Vulkan, explicit |
| context | 131,072 |
| KV | q4 |
| chunk | 2048 |
| MTP | 4, built into the Ora GGUF |
| vision | `mmproj-Qwen4-35B-A3B-BF16.gguf` |
| prompt cache | per-model directory, 2 GiB cap, 4 entries |
| VRAM margin | 1024 MiB |
| alias | `qwen4-iq2s-rs` |

The measured binary was built from the local `integration/v181-branches` tree. The fork snapshot for that tree is [kiran-plasma-ai/RustingStrata](https://github.com/kiran-plasma-ai/RustingStrata). Rebuild with:

```sh
cargo build --release
```

## Sampling

The profile matches the Ora card's thinking-mode recommendation:

```text
temperature 1.0
top-k 20
top-p 0.95
min-p 0
presence penalty 0.0
repeat penalty 1.05, last 128 tokens
DRY 0.8 / 1.75 / 2
force sampling
reasoning effort high
```

The service applies these values to every request because `--force-sampling` is set. A client cannot override them.

## Service unit

Install [units/rustingstrata-ora26.service](units/rustingstrata-ora26.service). It expects:

```text
%h/src/RustingStrata/tools/logfilter-serve.sh
%h/src/RustingStrata/target/release/rustingstrata
/var/tmp/qwen4-ora-2.6bpw
/var/tmp/rustingstrata/qwen4-ora26-prompt-cache
```

```sh
systemctl --user link "$PWD/02_service/units/rustingstrata-ora26.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-ora26
```

The live service used unit `rustingstrata-iq2s`; the unit in this repo is the same flags under a clearer name.

## Why 1024 MiB margin

The smaller margin left 513 MiB free at startup with an earlier build. A 4K request then failed on a 22 MiB allocation. At 1024 MiB, all experts stay resident and the service has room for desktop VRAM spikes. A larger margin would push experts to CPU and cost more than it saves.

## Calibration

The live service had no Ora calibration file. The engine used defaults. Run calibration before treating these numbers as the model's ceiling:

```sh
rustingstrata calibrate --model /var/tmp/qwen4-ora-2.6bpw/Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf
```

The service must be stopped while calibration runs.
