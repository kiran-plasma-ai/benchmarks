# Running Qwen4-35B-A3B and Inkling-2-Mini on RustingStrata

How to run both models well on a single RX 6800 XT (16 GB, RADV/Navi 21) + Ryzen 5 5600X (6 cores),
with the sampling settings, service definitions, and measured observations that back them.

> **Verified:** 2026-12-22, on RustingStrata **v1.8.8** (`bin/v32`, fork `main` = `83ee4b3f`).
> Re-validated on v1.8.8 (merge of upstream e59dbd14): pelican agent task finished cleanly at 63K
> context, valid 7,672 B SMIL SVG, 0 `finish=length` truncations, 69% MTP acceptance, ~110 tok/s
> decode. Kernel suite 54/54 incl. hd=64 Inkling. v1.8.8 changed Qwen4 GPU paths (dense
> hyper-connections, RoPE interleave, PLE tiling) and the Vulkan SPIR-V toolchain — the sampling
> guidance below held across the bump. Re-validate after any further engine bump; hardware-specific
> figures (expert residency, tok/s) are for the RX 6800 XT + 5600X and will differ on other cards.

**Paths.** Units below use `%h` (the service-user home, expanded by systemd) and `/var/tmp/...` for models — adjust both to
your layout. The engine binary is `%h/strata/bin/v32/rustingstrata` (v1.8.8).

**The one patch that matters for this GPU:** the RADV `hd=64` fix (`pr/ldkv4-hd64`). Without it,
Inkling (`hd=64`) attention reads corrupted KV on `--kv f16` and degrades on quantized KV.

---

## 1. TL;DR — what actually matters

| Knob | Qwen4-35B-A3B | Inkling-2-Mini | Why |
|---|---|---|---|
| Sampling | Card thinking-mode: temp 1.0 / top_p 0.95 / top_k 20 / min_p 0 / presence 0 | **model GGUF defaults** + `--temp 0.6 --top-k 32 --repeat-penalty 1.05` | **The dominant failure variable.** Bad sampling corrupts long generations. Qwen4 and Inkling want *different* profiles — do not carry Qwen4's profile onto Inkling. |
| `--force-sampling` | yes | yes | Otherwise clients (omp/jcode) override with hostile temps. |
| `--thinking-budget 8192` | yes | n/a (Inkling unit doesn't set it) | Prevents unbounded `<think>` blocks that run to `finish=length` on Qwen4. |
| DRY loop guard | `--dry-multiplier 0.8 --dry-base 1.75 --dry-allowed-length 2` | **none** (unit comment: don't carry Qwen4's DRY onto Inkling) | Qwen4 anti-loop; the Inkling profile uses repeat-penalty instead. |
| `--min-p` | **0.0** | 0.0 (GGUF default; unit doesn't override) | `min-p 0.1` + temp 0.6 corrupts long structured output (measured on Inkling). Keep at 0. |
| `--preserve-thinking` | true (default) | true | **Both replay=on and replay=off finished cleanly** on the pelican task — not the deciding factor. |
| MTP / draft | `--mtp 3` (+Q8 PLE ngram) | none (no MTP head in file) | Qwen4 MTP3 gives ~70–90% draft acceptance. Inkling can't use MTP. |
| KV | `--kv q4` + `STRATA_KV_HOST=all` | `--kv q4` | Frees VRAM for expert residency; q4 == f16 for recall (measured, Qwen4). |
| LoRA | **none** (Pi LoRA costs −21% decode on Vulkan) | Pi LoRA, native GPU path | Qwen4 Pi LoRA not worth it here; Inkling's is free. |
| `--repeat-penalty` | 1.0 (penalty off) | **1.05 / `--penalty-last-n 128`** | Mild repeat penalty is a safe anti-loop add (measured: doesn't corrupt JSON). |

**The single most important finding:** the "models break at 40–50K" symptom is a **Qwen4 model
behavior amplified by client sampling**, not engine state. Once sampling is card-aligned and
thinking is budgeted, Qwen4 runs cleanly to 65K+ context. KV precision (q4 vs f16), LoRA,
streaming, and context length were each tested and exonerated.

---

## 2. Service definitions

### 2.1 Qwen4-35B-A3B (`rustingstrata-qwen4-q3k.service`)

Model: ISTA-DASLab `GSQ-RCO Q3_K` (16.6 GB) + Q8 PLE ngram table + BF16 mmproj.

```ini
[Unit]
Description=RustingStrata (Qwen4-35B-A3B GSQ-RCO Q3_K + Q8 ngram + host KV + MTP3, Vulkan, 128K, v31)
After=network.target
Conflicts=rustingstrata-iq2s.service rustingstrata-inkling.service rustingstrata-qwen4-cyber.service rustingstrata-qwen4-ista.service rustingstrata-ui-mate.service rustingstrata-uncensored.service llama-server-qwen4.service

[Service]
Type=simple
Environment=STRATA_MTP_ADAPT=1
Environment=STRATA_KV_HOST=all
Environment=STRATA_NO_UPDATE_CHECK=1
Environment=STRATA_VK_PRIORITY=low
Environment=STRATA_PROMPT_CACHE_MAX_MB=2048
Environment=STRATA_PROMPT_CACHE_MAX_ENTRIES=4
Environment=STRATA_PROMPT_CACHE_MBPS=64
LogFilterPatterns=~^\[[0-9:]+\] decode:
ExecStart=%h/strata/tools/logfilter-serve.sh %h/strata/bin/v31/rustingstrata serve \
    --model /var/tmp/qwen4-q3k/Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf \
    --ple /var/tmp/qwen4-q3k/ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf \
    --mmproj /var/tmp/qwen4-ora-2.6bpw/mmproj-Qwen4-35B-A3B-BF16.gguf \
    --gpu --backend vulkan \
    --ctx 131072 \
    --kv q4 \
    --mtp 3 \
    --temp 1.0 --top-k 20 --top-p 0.95 --min-p 0.0 \
    --presence-penalty 0.0 --repeat-penalty 1.0 \
    --force-sampling \
    --thinking-budget 8192 \
    --dry-multiplier 0.8 --dry-base 1.75 --dry-allowed-length 2 \
    --penalty-last-n 128 \
    --reasoning-effort high \
    --prompt-cache /var/tmp/rustingstrata/qwen4-q3k-prompt-cache \
    --vram-margin 1024 \
    --alias qwen4-q3k-rs \
    --allowed-hosts host.docker.internal,172.17.0.1,%h \
    --addr 0.0.0.0:8882
Slice=ai.slice
OOMScoreAdjust=500
LimitMEMLOCK=infinity
LimitNOFILE=65536
Restart=on-failure
RestartSec=10
TimeoutStopSec=30

[Install]
WantedBy=default.target
```

**Verified on load (Q3_K):** 8,745–8,967 / 10,496 experts resident on GPU; ~98.8% prompt expert hit
rate; MTP draft acceptance 74–90%; decode 110–166 tok/s (context-dependent); card-aligned sampling
`repeat=1/64 dry=0.8/1.75/2` in effect.

### 2.2 Inkling-2-Mini (`rustingstrata-inkling.service`)

Model: `Inkling-2-Mini UD-Q3_K_XL` + Pi LoRA adapter + Q8_0 mmproj.

> **Do not carry Qwen4's sampling onto Inkling.** Inkling uses its own profile (model GGUF defaults
> + temp 0.6 / top_k 32 / repeat-penalty 1.05). The unit comment explicitly warns against porting
> Qwen4's top_k 20 / top_p 0.95 / DRY / penalties across.

```ini
[Unit]
Description=RustingStrata (Inkling-2-Mini-UD-Q3_K_XL base, Vulkan tiled attn + Q4_K warp GEMV, v31 + RADV ldkv4 hd=64 fix)
After=network.target
Conflicts=rustingstrata-iq2s.service rustingstrata-qwen4-q3k.service rustingstrata-ui-mate.service rustingstrata-qwen4-cyber.service rustingstrata-qwen4-ista.service llama-server-inkling.service

[Service]
Type=simple
# Inkling 2 sizes its expert slabs after the prefill-chunk scratch: 2048 rows cost ~1.1 GiB of VRAM
# and left only 13 expert-cache slots (36 tok/s decode at 20K). 512 rows keeps 22-23 of 24 layers'
# experts in VRAM: decode 49.5 -> 61.9 tok/s at 512 and 36.3 -> 41.7 at 20K. The engine clamps the
# chunk to this value.
Environment=STRATA_DS_PF_TOKENS=512
Environment=STRATA_NO_UPDATE_CHECK=1
Environment=STRATA_VK_PRIORITY=low
Environment=STRATA_PROMPT_CACHE_MAX_MB=2048
Environment=STRATA_PROMPT_CACHE_MAX_ENTRIES=4
Environment=STRATA_PROMPT_CACHE_MBPS=64
LogFilterPatterns=~^\[[0-9:]+\] decode:
# Sampling: model GGUF defaults (temp 1.0, top_p 1.0, top_k 0, min_p 0.0) + temp 0.6 / top_k 32 /
# repeat-penalty 1.05. No Qwen4 DRY / top_p 0.95. top_k 32 is bit-exact with v24's GPU topk_rows(32)
# sampler (256 B readback instead of ~800 KB per token).
ExecStart=%h/strata/tools/logfilter-serve.sh %h/strata/bin/v31/rustingstrata serve \
    --model %h/models/inkling2/Inkling-2-Mini-UD-Q3_K_XL.gguf \
    --mmproj %h/models/inkling2/mmproj-Inkling-2-Mini-Q8_0.gguf \
    --lora %h/models/inkling2/Inkling-2-Mini-pi-adapted-lora-F16.gguf \
    --gpu --backend vulkan \
    --ctx 131072 \
    --kv q4 \
    --chunk 1024 \
    --temp 0.6 \
    --top-k 32 \
    --repeat-penalty 1.05 \
    --penalty-last-n 128 \
    --force-sampling \
    --reasoning-effort high \
    --prompt-cache /var/tmp/rustingstrata/inkling-q3_k_xl-pi-prompt-cache \
    --vram-margin 640 \
    --alias inkling-q3_k_xl \
    --allowed-hosts host.docker.internal,172.17.0.1,%h \
    --addr 0.0.0.0:8882
Slice=ai.slice
OOMScoreAdjust=500
LimitMEMLOCK=infinity
LimitNOFILE=65536
Restart=on-failure
RestartSec=10
TimeoutStopSec=30

[Install]
WantedBy=default.target
```

**Verified on load (Inkling):** Pi LoRA applied to 96 attention targets **on-device** (native GPU
path — no F32/CPU fallback, no speed penalty). No MTP head in the file, so no `--mtp`.

---

## 3. Observations (measured, this engine + GPU)

### 3.1 Qwen4 long-context — root cause of "breaks at 40–50K"

The failures loop/truncate **only** when client sampling is hostile. Fixed by card-aligned sampling
+ `--thinking-budget`. Evidence:

- **45K exact-recall A/B:** greedy and `reasoning_effort high` scored 5/5 exact field matches
  (including a 9-digit ID and email) at 45,017 tokens. `reasoning_effort low` scored 2/5 and
  4/5 — low effort actively corrupts recall. **KV q4 == f16** for recall.
- **Pelican agent task:** with card-aligned sampling + omp, Qwen4 finishes cleanly at **65K context**
  producing a valid, well-formed SMIL SVG — vs quitting/deadline/malformed under bad sampling.

### 3.2 Follow-up tests (grammar / replay / XML / repeat-penalty)

| Test | Question | Result |
|---|---|---|
| **Empty-string XML arg** | Does `new_string: ""` break the tool parser (bot claim)? | **No.** Model emitted `new_string: ""` → parser produced **valid JSON**. Claim not reproduced on v1.8.7. |
| **repeat_penalty 1.05** | Does a mild repeat penalty corrupt structured output? | **No.** Both base (rep 1.0) and rep 1.05 produced valid 30-element JSON arrays. Penalty is a safe anti-loop add. |
| **replay=on vs replay=off** | Does `preserve_thinking` cause loops at 40K+? | **Both finished cleanly.** replay=on: 6m24s, 5,972 B SVG, best render. replay=off: 9m01s, 4,861 B SVG, clean render. **Not the deciding factor.** |
| **Grammar on/off** | Does the GBNF tool grammar cause identical-call lock-up? | **Not cleanly isolatable** — the engine applies tool grammar automatically when tools are present (no serve flag to disable it). The observed exact-repeat loop signature is *consistent with* grammar lock-up, but a controlled on/off A/B isn't possible without a code change. Open question. |

**Net:** three of four follow-up hypotheses were testable and **cleared**; only grammar-lockup
remains unproven (needs a code toggle to isolate).

### 3.3 Model screening (what NOT to use)

Evidence for each row lives in a benchmark branch (see the index `README.md` in this repo).

| Model / config | Verdict | Evidence |
|---|---|---|
| **ISTA GSQ-RCO Q3_K** (16.6 GB) | **Keep — primary.** | Fastest (155–166 tok/s @ 70K), 8,967 experts resident, exact recall. |
| ISTA GSQ-RCO Q4_K_S (20.9 GB) | **Rejected.** | Extra 4.3 GB spills ~2,300 experts to CPU; decode −24–43%, prefill −25–39%. No recall gain over Q3_K. |
| Ora 2.6bpw (2.6-bit, 43 GB) | **Rejected for agents.** | Misreads clean strings at low quant (string-garbling loops). |
| Qwen4 Pi LoRA (harness-hub, 13.8 MB) | **Rejected.** | −21% decode on Vulkan (F32 attention adapter on CPU). No quality/completion gain. |
| blackadder (darkfibr) C++ engine | **Rejected.** | 2.3–7× slower than v31 on identical weights. |
| `min-p 0.1` at temp 0.6 (Inkling) | **Rejected.** | Corrupts long structured output (non-ASCII, broken attrs). Keep `--min-p 0.0`. |

### 3.4 Inkling-specific

- Inkling's tiled attention is `hd=64` → **requires the `ldkv4` RADV fix** (PR #569). Without it,
  `--kv f16` reads corrupted KV.
- No MTP head in the file → no speculative decoding; decode ~48–63 tok/s (slower than Qwen4).
- Pi LoRA is effectively free on Inkling (native GPU path); enabled.
- Sampling is **not** Qwen4's profile — see §1 and §2.2. In particular, `--min-p` stays at the GGUF
  default 0.0; a manual `min-p 0.1` at temp 0.6 was measured to corrupt long output.

---

## 4. Operational notes

- **One model at a time** on the 16 GB card. Two resident copies exhaust VRAM (model + KV + scratch
  leave < 512 MB). Use `Conflicts=` in the units so switching stops the other service.
- **`--force-sampling` is essential** for both — otherwise omp/jcode inject `temp 0.8` (omp) or
  `temp 1.0/penalty 1.5` (jcode), which are the hostile settings.
- **Caveat:** engine-side `STRATA_MODEL`/`STRATA_PLE` env vars did **not** bind for `serve` in
  testing; pass `--model`/`--ple` explicitly (as the units do).
- **omp client config** (`~/.omp/agent/models.yml`): `replayReasoningContent: true`, `maxTokens: 32768`,
  `extraBody` sampling aligned to the card (temp 1.0 / top_p 0.95 / top_k 20 / min_p 0 / presence 0 /
  repeat 1.0 / dry 0.8·1.75·2). **jcode** `qwen4-eval` profile uses presence 1.5 + DRY — works, but
  presence 1.5 was measured to corrupt exact-ID recall at 45K; prefer presence 0.
- **Ports:** `:8882` is the shared LLM port; only one service should bind it at a time (the
  `Conflicts=` rules enforce this). Start whichever model you need.

### Symptom → fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Looping / repeated identical tool calls | Hostile client sampling overriding flags | Add `--force-sampling`; card-align temp/top_p/top_k |
| `finish=length` mid-reasoning | Unbounded `<think>` | `--thinking-budget 8192` (Qwen4) |
| Corrupted long structured output / non-ASCII | `min-p > 0` at temp < 1 | `--min-p 0.0` |
| Garbled exact strings / IDs at long ctx | `presence_penalty 1.5` or `reasoning_effort low` | presence 0; effort high |
| Slow decode, high CPU expert misses | Model too big for VRAM (more experts spilled) | Prefer a smaller quant (Q3_K over Q4_K_S) |

---

## 5. Reproduce the pelican A/B

```bash
# Start the service (Qwen4 example)
systemctl --user start rustingstrata-qwen4-q3k.service

# Run the agent task (omp)
mkdir -p ~/pelican && cd ~/pelican
cat > prompt <<'EOF'
Create a seamlessly looping 2D SVG animation of a white pelican with a long orange-yellow beak
riding a red bicycle on a flat road. Ensure both wheels are equal size, touch the same ground line,
and spin forward around their hubs. Connect the pelican's orange feet to moving pedals, keep its
beak clear of the handlebars, and add a subtle pedaling bob to its body. Use pure SVG <animate> or
<animateTransform> tags with no external JavaScript or SVG libraries.
EOF
omp run -p qwen4/qwen4-35b-a3b --auto-approve --max-time 12m "$(cat prompt)"

# Render / validate the result
rsvg-convert -w 780 -h 780 pelican-bicycle.svg -o out.png
python3 -c "import xml.dom.minidom; xml.dom.minidom.parse('pelican-bicycle.svg'); print('valid')"
```

---

## 6. Head-to-head: Qwen4 vs Inkling on v1.8.8 (`v32`) — verified 2026-12-22

Last verified: 2026-12-22, engine `v32` (upstream `v1.8.8` + all 6 local patches). Both candidates ran **sequentially on the same port (8882)** (16 GB VRAM allows only one model at a time), launched with the **exact `ExecStart` flags and `STRATA_*` env from their systemd units**, isolated prompt caches, and a verified local `omp` session (isolated `PI_CODING_AGENT_DIR`, `maxRetries: 0`, no fallback chains; session JSONL checked `resolvedModelIsFallback` absent and model id == local alias).

### Identical-workload results

| Metric | **Qwen4 Q3_K** (card-aligned + MTP3) | **Inkling-2-Mini UD-Q3_K_XL + Pi LoRA** |
|---|---:|---:|
| Micro: decode at ~16–20K prompt tokens | **110.3 tok/s** (512 out, 20,635 prompt) | **52.5 tok/s** (512 out, 16,421 prompt) |
| Micro: prefill | **1,612 tok/s** | **529 tok/s** |
| Micro: expert hit rate / MTP | 99.2% / 72.4% | n/a (no MTP on Inkling) |
| Pelican wall time | **75 s** (exit 0, `finish=stop`) | **374 s** (exit 0, `finish=stop`) |
| Verified server turns | 10 (all `bench-qwen4`) | 18 (all `bench-inkling`) |
| Total generated tokens | **7,308** | **15,722** (~2.2×) |
| Pelican decode speed (mean / median) | **133.2 / 138.4 tok/s** | **54.8 / 49.8 tok/s** |
| Pelican expert hit / MTP | 99.09% / 73.9% last | n/a |
| `finish=length` truncations | **0** (8 stop, 2 tool_calls) | **0** (8 stop, 10 tool_calls) |
| SVG validity (XML + `2000/svg` namespace) | **Valid**, 6,353 B | **Valid**, 7,902 B |
| SMIL animation tags | 5 (`rotate`, `translate`, `stroke-dashoffset`) | 11 (`rotate`, `translate`, `d` morph) |
| Visual anatomy (`pelican-v32-*.png`) | Wheels equal on ground; beak clear of bars; **feet detached from crank** (dangle below) | Wheels equal on ground; beak clear; **stiff V-strut legs**, stray dark mark at top-left |

### Observations
- **Qwen4's card-aligned config is 2.5× faster end-to-end on the agent task and ~2.1× faster on decode** than Inkling+Pi LoRA on this 16 GB card — and finished in **75 seconds** with half the tokens. Why so much faster than the earlier 6–9 min runs: this run used `omp` `--print` with a clean isolated config and no fallback retries, and Qwen4 wrote one SVG in one pass instead of multi-turn rewriting.
- **Inkling's Pi LoRA still thinks/writes ~2.2× more tokens** on the task; its decode is memory-bound (~50–55 tok/s) on the 16 GB card. Quality of the final drawing is comparable (neither got feet-on-pedals geometrically perfect in one pass).
- **Instrumentation notes (important when reproducing):**
  - Inkling's `done:` log lines omit `expert hit rate` (unlike Qwen4's); parse `(?:expert hit rate ([\d.]+)%)?` as optional.
  - Do not run via detached `nohup` from short-deadline tool shells — killing the launching job's cgroup kills the server mid-run. Run in a foreground command with a long timeout.
  - Never rely on `omp`'s default `models.yml` for local A/Bs: a wrong port or missing provider silently falls back to remote `modelRoles.default`. Always use an isolated `PI_CODING_AGENT_DIR` and assert `model` in the server's `done:` lines matches your alias.
  - The Qwen4 unit's `--mmproj` path pointed into an archived Ora folder; harmless for text-only runs (not loaded unless vision is requested), remove `--mmproj` if that directory is deleted and vision isn't needed.

### Reproduce
Run **foreground** with both GPU services stopped (`systemctl --user stop rustingstrata-inkling.service rustingstrata-qwen4-q3k.service`), passing the engine binary explicitly. The script reads flags from the unit files in `~/.config/systemd/user/` and honours a wrapper script if `ExecStart` uses one:

```bash
systemctl --user stop rustingstrata-inkling.service rustingstrata-qwen4-q3k.service
python3 followup-20261221/bench_compare.py \
  --binary /path/to/bin/rustingstrata \
  --prompt-file followup-20261221/pelican-prompt.txt \
  --out ./out \
  --port 8882 \
  --units qwen4=rustingstrata-qwen4-q3k.service inkling=rustingstrata-inkling.service
```
