# Inkling-2-Mini UD-Q3_K_XL + Pi LoRA, RustingStrata 1.8.7 v31, tuned sampling

Sampling-corruption finding and one clean omp pelican task on the RX 6800 XT.

## Headline

- Root cause of Inkling's "garbled output" incidents: tail sampling (`--min-p 0.1` at temp 0.6, or temp 0.8 via client override) admitting out-of-distribution tokens in long generations. Fixed with min-p 0.0 + temp 0.6 + `--force-sampling`.
- Pelican (omp, tuned): finished, 17,554 output tokens, 48.8 tok/s weighted decode, clean 7,441 B animated SVG.
- LoRA applies on-device (96 attention targets); no MTP head exists for this model.

![pelican render](03_results/pelican-bike.png)

## Reproduce

```sh
systemctl --user link "$PWD/02_service/units/rustingstrata-inkling.service"
systemctl --user daemon-reload
systemctl --user start rustingstrata-inkling
```

Model and LoRA files: see [CONTEXT.md](CONTEXT.md). Result pages: [index](index.md).
