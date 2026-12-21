# Log

## 2026-12-21 — branch created

- Imported from the working bench dir: v30↔v187 controlled A/B (bench/results JSON+logs), the card-aligned omp pelican session (summary, journal, SVG/PNG), and screening summaries (Q4_K_S, Ora card-aligned, Pi LoRA, tuned pre-card).
- Wrote: engine A/B page, 45K recall A/B page, model screening page, long-context findings page, pelican page; service reference with the card-aligned unit; host snapshot.
- Open work: re-run the controlled `rustingstrata bench` on the card-aligned unit (the numbers here come from default-serving binary runs); a LoRA-merged Q3_K build could test the Pi adapter without the Vulkan F32 penalty.
