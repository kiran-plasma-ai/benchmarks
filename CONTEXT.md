---
type: Reference
title: "Context: Ora 2.6bpw benchmark bundle"
description: "What was measured, which engine and model, and how to reproduce the service."
generated:
  by: "agent:omp"
  at: "2026-12-10T21:35:00+01:00"
---
# Context

## Question

Can a Qwen4 MoE with vision fit a 16 GB RX 6800 XT? Can one service handle real coding-agent traffic at useful prefill and decode rates?

## Answer

Yes, with a 2.6bpw Ora quantization and RustingStrata Vulkan. The service keeps all 10,496 experts on the GPU at 128K context and uses about 16.0 GB of VRAM. Live decode median is 143.5 tok/s. Cold prefill is 785 tok/s.

The tradeoff is real: cold prefill is slower than the previous IQ2 service, and the run is not calibrated. Loops are not certified either. One 16.4K-token tool-call response exists in the data, and no loop detector was installed.

## Model

- `oracomputing/Qwen4-35B-A3B-Ora-GGUF`
- Ora 2.6bpw, two shards, 23,388,860,896 B
- `mmproj-Qwen4-35B-A3B-BF16.gguf`, 902,822,144 B
- `qwen4exp` architecture

## Service

- RustingStrata 1.8.2
- binary SHA-256 `ab2eb7dbde8802c12dece1d0038bc46772e37b3c2d5863f75e2c3eddad65e312`
- Vulkan / RADV / Mesa 26.3.1
- 128K context, KV q4, MTP 4
- sampling: temp 1.0, top-k 20, top-p 0.95, min-p 0, presence 0.0
- unit: [rustingstrata-ora26.service](02_service/units/rustingstrata-ora26.service)

## Reproduce

```sh
hf download oracomputing/Qwen4-35B-A3B-Ora-GGUF \
  Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf \
  Qwen4-35B-A3B-Ora-2.6bpw-00002-of-00002.gguf \
  mmproj-Qwen4-35B-A3B-BF16.gguf \
  --local-dir /var/tmp/qwen4-ora-2.6bpw

cargo build --release
systemctl --user link "$PWD/02_service/units/rustingstrata-ora26.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-ora26
```

Adjust `%h/src/RustingStrata` and the `/var/tmp` paths to your machine.

## Evidence

- [Live report](03_results/2026-12-10-live-ora26.md)
- [Requests CSV](03_results/data/ora26-live-20261210.csv)
- [Summary JSON](03_results/data/summary-20261210.json)
- [Host snapshot](01_hardware/output/host-20261210.json)
- [Service flags](02_service/reference.md)
