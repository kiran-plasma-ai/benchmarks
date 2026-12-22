# Installation & Benchmarking Workbook — RustingStrata on RX 6800 XT

> **Last verified:** 2026-12-22, engine `rustingstrata 1.8.8` (v32 = upstream v1.8.8 + our patch set).
> Paths in service units use systemd's `%h` specifier (your home directory). Shell snippets use `$HOME` and relative paths only — no machine-specific usernames.

This workbook takes a clean machine from zero to a running Qwen4-35B-A3B or Inkling-2-Mini local server on port `8882`, plus a reproducible benchmark run that cannot silently hit the wrong model.

Companion documents in this branch:
- [`RUNNING-QWEN4-AND-INKLING.md`](RUNNING-QWEN4-AND-INKLING.md) — tuning rationale, long-context findings, sampling rules, and benchmark history.
- `bench_compare.py` — the benchmark harness referenced in [Step 6](#step-6--benchmarking).

---

## 0. Target hardware & prerequisites

Validated on: **AMD Ryzen 5 5600X (6 cores / 12 threads)**, **32 GB system RAM**, **AMD Radeon RX 6800 XT (16 GB, Navi 21 / gfx1030)** running Mesa **RADV** Vulkan drivers on Linux (systemd user session).

Required tools (all from standard distro repos or rustup):

| Tool | Minimum / verified version | Purpose |
|---|---|---|
| Vulkan driver (`libvulkan1`, `mesa-vulkan-drivers`) | RADV on gfx1030 | GPU backend (`--backend vulkan`) |
| `rustc` + `cargo` | stable, locked via `Cargo.lock` | Build engine |
| `glslc` (Shaderc) | **≥ 2026.5** (`glslc --version`) | Regenerating `.spv` when shaders change (required by v1.8.8's reproducible SPIR-V pipeline) |
| `spirv-opt` | SPIRV-Tools | Optional optimizer invoked by `tools/gen_spirv.sh` |
| `aria2c` | any | Resumable multi-connection model downloads |
| `python3` | ≥ 3.10, stdlib only (PyYAML optional for config prep) | Benchmark harness |
| `omp` (optional) | recent | Agent client used for the pelican end-to-end test |

Enable lingering so user services survive logout and survive port-race restarts predictably:
```bash
loginctl enable-linger "$USER"
```

**Golden rules (learned from measurements, do not skip):**
1. **One model resident at a time.** Qwen4 Q3_K weights+ngram take ~38.4 GB mapped (10,496 experts mostly on GPU), Inkling + Pi LoRA takes ~14 GB on GPU. Both bind port `8882` and cannot fit together in 16 GB VRAM. Units in this workbook declare mutual `Conflicts=` so starting one stops the other cleanly.
2. **Always pass `--force-sampling` on sub-Q5 Qwen4.** Without it, clients (`omp`, `jcode`) override server sampling with their own defaults (e.g. `temp 0.8–1.0` + penalties) and corrupt long structured output.
3. **Never pass `--min-p > 0` for thinking-mode loops with high temperature** on these 3-bit quants. Tail admission at `min-p 0.1` produced corrupted attributes (`900u`, fullwidth `＝`, non-ASCII letters). Keep `--min-p 0.0`.
4. **`--dry-*` penalties on the Qwen4 unit only, and only via server flags.** Do not port Qwen4's sampling numbers onto Inkling — Inkling has its own sampling.

---

## Step 1 — Build the engine

Use our fork (`main` = upstream v1.8.8 + our local patches, merge commit `83ee4b3f`). Building from upstream alone works too, but you will not have the `ldkv4` `hd=64` RADV fix and `warm-decode-kernels`.

```bash
mkdir -p "$HOME/src" "$HOME/strata/bin/v32"
cd "$HOME/src"
git clone https://github.com/kiran-plasma-ai/RustingStrata.git
cd RustingStrata
git checkout main            # expected commit 83ee4b3ff1787dcf58839a977cc351ecc61d16f9 for the verified build
cargo build --release --locked
./target/release/rustingstrata --version   # -> rustingstrata 1.8.8
```

Verify SPIR-V freshness and Vulkan kernel correctness (both run on the GPU and take <60 s once compiled):

```bash
cargo test --locked --test backend spirv_is_fresh     # -> 1 passed (CI gate)
cargo test --locked --lib vulkan                      # -> kernel tests pass (hd=64, gemmi, moe)
```

Install the binary (repoint existing service units with `systemctl --user edit` or by editing the unit file, never delete an in-use binary while it is running):

```bash
cp target/release/rustingstrata "$HOME/strata/bin/v32/rustingstrata"
"$HOME/strata/bin/v32/rustingstrata" --version
```

Reference binary SHA-256 (our verified v32 build; yours may differ by build flags/paths):
`287dec77ae465b864859685a1996e21fe6afbd43edd609ea524dcca8fae1dc0b`

---

## Step 2 — Download & verify models

All sizes below are exact bytes on disk; verify them with `stat -c '%s'` after download so a truncated file never reaches the loader.

### Qwen4-35B-A3B — ISTA-DASLab `GSQ-RCO Q3_K` (recommended workhorse)

**Important naming trap:** the weight file is named `-00001-of-00002.gguf`, **but there is no shard 2** in this repository — the second GGUF in the pairing is the n-gram PLE table under `ngram/`. Do not hunt for `...-00002-of-00002.gguf` (HTTP 404).

| File | URL (under `https://huggingface.co/`) | Exact bytes | Local destination |
|---|---|---:|---|
| `Q3_K` weights | `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/main/Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf` | `16614736160` | `$HOME/strata/models/qwen4/` |
| `Q8_0` n-gram PLE | `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/main/ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf` | `21760487616` | `$HOME/strata/models/qwen4/ngram/` |

```bash
mkdir -p "$HOME/strata/models/qwen4/ngram"
cd "$HOME/strata/models/qwen4"
aria2c -c -x 4 -s 4 -o Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf \
  https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/main/Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf
cd ngram
aria2c -c -x 4 -s 4 -o Qwen4-35B-A3B-ngram-Q8_0.gguf \
  https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/main/ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf

stat -c '%s %n' "$HOME/strata/models/qwen4/Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf" \
               "$HOME/strata/models/qwen4/ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf"
# must print: 16614736160 ... and 21760487616 ...
```

### Inkling-2-Mini — Unsloth `UD-Q3_K_XL` + Pi LoRA

| File | URL (under `https://huggingface.co/`) | Exact bytes | Local destination |
|---|---|---:|---|
| `UD-Q3_K_XL` weights (single file) | `unsloth/Inkling-2-Mini-GGUF/resolve/main/Inkling-2-Mini-UD-Q3_K_XL.gguf` | `13631779296` | `$HOME/models/inkling2/` |
| Pi LoRA (`F16`) | `harness-hub/Inkling-2-Mini-pi-adapted-preview-GGUF/resolve/main/Inkling-2-Mini-pi-lora-F16.gguf` | `26752000` | `$HOME/models/inkling2/` (rename to match unit) |

```bash
mkdir -p "$HOME/models/inkling2"
cd "$HOME/models/inkling2"
aria2c -c -x 4 -s 4 -o Inkling-2-Mini-UD-Q3_K_XL.gguf \
  https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/main/Inkling-2-Mini-UD-Q3_K_XL.gguf
aria2c -c -x 4 -s 4 -o Inkling-2-Mini-pi-adapted-lora-F16.gguf \
  https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-preview-GGUF/resolve/main/Inkling-2-Mini-pi-lora-F16.gguf

stat -c '%s %n' "$HOME/models/inkling2/Inkling-2-Mini-UD-Q3_K_XL.gguf" \
               "$HOME/models/inkling2/Inkling-2-Mini-pi-adapted-lora-F16.gguf"
```

GGUF header sanity check (catches truncated or HTML error pages):
```bash
python3 - <<'PY'
import struct, pathlib
for p in [pathlib.Path.home()/"strata/models/qwen4/Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf",
          pathlib.Path.home()/"models/inkling2/Inkling-2-Mini-UD-Q3_K_XL.gguf"]:
    with p.open("rb") as f:
        magic, ver, nt, nk = struct.unpack("<4sIQQ", f.read(24))
    assert magic == b"GGUF", f"{p}: not GGUF (got {magic!r})"
    print(p.name, "GGUF v", ver, "tensors", nt, "keys", nk)
PY
```

---

## Step 3 — Install systemd user services

Create `~/.config/systemd/user/`. Both units bind `0.0.0.0:8882` and declare `Conflicts=` against each other, so only one can run at a time.

**Qwen4** (`~/.config/systemd/user/rustingstrata-qwen4-q3k.service`):
```ini
[Unit]
Description=RustingStrata Qwen4-35B-A3B Q3_K (Vulkan)
After=network.target
Conflicts=rustingstrata-inkling.service

[Service]
Type=simple
Environment=STRATA_MTP_ADAPT=1
Environment=STRATA_KV_HOST=all
Environment=STRATA_NO_UPDATE_CHECK=1
Environment=STRATA_VK_PRIORITY=low
Environment=STRATA_PROMPT_CACHE_MAX_MB=16384
ExecStart=%h/strata/bin/v32/rustingstrata serve --gpu --backend vulkan \
    --model %h/strata/models/qwen4/Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf \
    --ple %h/strata/models/qwen4/ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf \
    --ctx 131072 --kv q4 --mtp 3 --chunk 2048 --short 32 \
    --force-sampling --thinking-budget 8192 \
    --temp 1.0 --top-k 20 --top-p 0.95 --min-p 0.0 --presence-penalty 0.0 \
    --repeat-penalty 1.05 \
    --dry-multiplier 0.8 --dry-base 1.75 --dry-allowed-length 2 \
    --reasoning-effort high \
    --alias qwen4-q3k-rs --addr 0.0.0.0:8882
ExecStop=/bin/kill -TERM $MAINPID
TimeoutStopSec=30
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
```

**Inkling** (`~/.config/systemd/user/rustingstrata-inkling.service`):
```ini
[Unit]
Description=RustingStrata Inkling-2-Mini UD-Q3_K_XL + Pi LoRA (Vulkan)
After=network.target
Conflicts=rustingstrata-qwen4-q3k.service

[Service]
Type=simple
Environment=STRATA_DS_PF_TOKENS=512
Environment=STRATA_KV_HOST=all
Environment=STRATA_NO_UPDATE_CHECK=1
ExecStart=%h/strata/bin/v32/rustingstrata serve --gpu --backend vulkan \
    --model %h/models/inkling2/Inkling-2-Mini-UD-Q3_K_XL.gguf \
    --lora %h/models/inkling2/Inkling-2-Mini-pi-adapted-lora-F16.gguf \
    --ctx 131072 --kv f16 \
    --chunk 1024 --thinking-budget 8192 \
    --force-sampling --min-p 0.0 \
    --temp 0.6 --top-k 32 --repeat-penalty 1.05 --penalty-last-n 128 \
    --vram-margin 640 \
    --alias inkling-q3_k_xl --addr 0.0.0.0:8882
ExecStop=/bin/kill -TERM $MAINPID
TimeoutStopSec=30
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
```

Activate and switch between them:
```bash
systemctl --user daemon-reload

# Start Qwen4 (stops Inkling automatically via Conflicts= if running)
systemctl --user reset-failed rustingstrata-qwen4-q3k.service
systemctl --user start rustingstrata-qwen4-q3k.service
curl -fsS http://127.0.0.1:8882/health

# Switch to Inkling (stops Qwen4 automatically)
systemctl --user start rustingstrata-inkling.service
curl -fsS http://127.0.0.1:8882/health
```

Do **not** run `systemctl --user start A B` together: they race for `8882` and one exits with SIGTERM (exit code 143), leaving it `failed` until `reset-failed`. Start only one.

---

## Step 4 — Configure the agent client (`omp`)

Edit `~/.omp/agent/models.yml` so provider `qwen4` points at port `8882` (the provider id and model id can stay `qwen4/qwen4-35b-a3b`; both servers answer regardless of requested `model`):

```yaml
providers:
  qwen4:
    name: RustingStrata Local
    baseUrl: http://127.0.0.1:8882/v1
    api: openai-completions
    models:
      - id: qwen4-35b-a3b
        name: Local RustingStrata (8882)
        contextWindow: 131072
        maxTokens: 32768
        reasoning: true
        input: [text]
        cost: {input: 0, output: 0, cacheRead: 0, cacheWrite: 0}
```

**Two pitfalls that invalidate benchmarks:**
- `~/.omp/agent/config.yml` `modelRoles.default` or `retry.fallbackChains` may point at a **remote** model (e.g. a hosted API). If port 8882 is down or slow to accept, `omp` silently falls back to that remote model and produces great-looking output that your local server never generated. Pass `--model qwen4/qwen4-35b-a3b` and verify via server-side `done:` log lines (`model=<alias>`).

---

## Step 5 — Health & smoke check

After `/health` returns `"status":"ok"`, send one forced tool call to confirm JSON schema parsing and float precision:

```bash
curl -s http://127.0.0.1:8882/v1/chat/completions -H 'Content-Type: application/json' -d '{
  "model": "local",
  "messages": [{"role":"user","content":"Return point x=0.123456789, y=42"}],
  "tools": [{"type":"function","function":{"name":"point","parameters":{"type":"object","properties":{"x":{"type":"number"},"y":{"type":"number"}},"required":["x","y"]}}}],
  "tool_choice": {"type":"function","function":{"name":"point"}},
  "max_tokens": 128
}'
```

Expected: `finish_reason: "tool_calls"`, `arguments` parses as valid JSON with `x == 0.123456789` (full float precision — our `chat.rs` repair preserves `tool_args()`).

---

## Step 6 — Benchmarking

`bench_compare.py` (in this branch) benchmarks each unit **sequentially** using that unit's exact `ExecStart` flags and `STRATA_*` environment, on a fixed ~20K-token micro prompt and the pelican end-to-end task.

### 6a. Micro benchmark (single prompt, 512 output tokens, `temperature: 0`)

Requires server running; reads the engine's own `done:` summary lines (not client timing):
```bash
python3 bench_compare.py --units qwen4=rustingstrata-qwen4-q3k.service \
  --out /tmp/bench-micro --binary "$HOME/strata/bin/v32/rustingstrata" --port 8882 --skip-pelican
```
(Or omit `--skip-pelican` to run micro + pelican for both Qwen4 and Inkling sequentially — ~12 min total.)

### 6b. Reference numbers measured on this exact setup (v32, 2026-12-22)

Measured with server-log verification (`model=<alias>` matched on every turn; 0 retries/fallbacks):

| Model & config | Micro decode | Micro prefill | Expert hit / MTP | Pelican wall time | Pelican out tokens (turns) | Pelican SVG |
|---|---:|---:|---|---:|---|---|
| **Qwen4 Q3_K** (workbook Qwen4 unit, MTP3) | 96.5–110.3 tok/s | 1,439–1,638 tok/s | 99.2–99.8% / 65–72% | **75 s** (exit 0, `stop`) | 7,308 (10 turns) | Valid namespace, 5 SMIL tags (minor leg/pedal geometry issue) |
| **Inkling UD-Q3_K_XL + Pi LoRA** (workbook Inkling unit) | 48.1–52.5 tok/s | 529–629 tok/s | n/a / no MTP | **374 s** (exit 0, `stop`) | 15,722 (18 turns) | Valid namespace, 11 SMIL tags (stiff leg struts) |

Ranges cover repeated runs on the units in this document (verified via `bench_compare.py --skip-pelican` and full pelican runs on 2026-12-22). Note Inkling's micro sometimes stops early at `finish=stop` (e.g. 331 output tokens after its `<think>` block closes cleanly — not an error).

Comparison to upstream Qwen4 expectations: decode speed here is **engine + VRAM-residency bound**, not sampler-bound. Any quant larger than ~16.6 GB weights (e.g. Q4_K_S at 20.9 GB or Q3_K_XL at 18.7 GB) spills ~2,000–3,400 experts to the 6-core CPU and drops decode to **75–95 tok/s**.

### 6c. Model quality / sanity checks on generated files
Never trust `xml.etree.ElementTree.parse` alone for SVGs — it passes wrong namespaces. Check:
1. Root tag is `{http://www.w3.org/2000/svg}svg` (we caught `http://www.w3.org/0000/svg` once).
2. `rasterize` (rsvg-convert, ImageMagick, Chromium) and inspect visually.
3. For long-context tests, check `toolResult` content in the `omp` session JSONL before believing a model's claim that "the tool returned corrupted numbers" — we verified the tool outputs were exact to 5 decimals while the model re-ran the same arithmetic 72 times.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Service `failed` with `exit-code` `143` (SIGTERM) right after start | Two units started at once and raced for `8882` | Start one unit only; run `systemctl --user reset-failed <unit>` then `start` |
| New model server OOMs to load / exits `code 2` during load | Previous model process still holds VRAM | Stop the other unit, wait 10–20 s, check `radeontop` or `/sys/class/drm/card*/device/mem_info_vram_used` |
| Cargo test env vars (`STRATA_*`) ignored | A custom `cargo` wrapper (`systemd-run` env whitelist) drops `STRATA_*` | Export them inside the binary invocation or whitelist `STRATA_*` in the wrapper |
| `cargo build` succeeds but `spirv_is_fresh` fails | `.comp` edited without regenerating `.spv`, or `glslc` version mismatch | Run `tools/gen_spirv.sh` with Shaderc `2026.5+`; ensure files using `MB` include `mailbox.glsl` |
| Model repeats `awk`/`python` trig commands calling results "corrupted" | Model behavior (Qwen4-35B-A3B, especially sub-Q5 / long context) | Tool outputs are clean — compact/restart session, keep `--force-sampling` and `--thinking-budget 8192`, prefer ~75 s direct tasks over 20-turn loops |
| `omp` benchmark finishes suspiciously fast or with unusually polished SVG while server is idle | Silent remote model fallback in `omp` | Point `models.yml` at `127.0.0.1:8882/v1`, clear fallback chains, assert server log `done:` lines per `model=` |
| `SYSTEMD` unit passes literal `#` or fails with `unrecognized argument` | `#` inside a multi-line `ExecStart` is an argument, not a comment | Put comments on their own lines outside `ExecStart` |
