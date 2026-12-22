#!/usr/bin/env python3
"""Head-to-head: Inkling and Qwen4 on RustingStrata using their exact systemd unit configs.

For each candidate it:
  1. Reads ExecStart and STRATA_* Environment lines from the unit file (no flag drift).
  2. Launches that exact command on a common port (default 8882) with an isolated prompt cache.
  3. Runs an identical micro-benchmark (warm request + 512-token decode at ~4.8K context).
  4. Runs the identical pelican agent task through `omp` using an isolated config directory
     (PI_CODING_AGENT_DIR) that forbids retries/fallback to other models. Verifies from the
     SERVER log that >=5 decode turns ran on this model before scoring any artifact.
  5. Strictly validates any SVG (XML parse + correct SVG namespace) and renders a PNG preview.

Prerequisites: only ONE GPU model at a time (16 GB VRAM); ports free before running.
Usage:
  python3 bench_compare.py --out ./out --units qwen4=rustingstrata-qwen4-q3k.service inkling=rustingstrata-inkling.service
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import signal
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = "http://www.w3.org/2000/svg"
# Engine per-request summary line, e.g.:
# done: out=512 tok prefill=4828 (4819 cached) in 2.9s decode=106.7 tok/s (MTP 65.1% ...) expert hit rate 99.8% ... finish=stop
DONE_RE = re.compile(
    r"done: \S+ model=\S+ prompt=(\d+) tok \((\d+) cached\) -> (\d+) tok in ([\d.]+) s,"
    r" decode ([\d.]+) tok/s, prefill ([\d.]+) tok/s, (?:expert hit rate ([\d.]+)%)?.*?finish=(\w+)"
)


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def read_unit(path: Path) -> tuple[list[str], dict[str, str]]:
    text = path.read_text()
    m = re.search(r"^ExecStart=(.*?)(?=^\S|\Z)", text, re.S | re.M)
    if not m:
        raise SystemExit(f"no ExecStart in {path}")
    raw = "\n".join(line.rstrip("\\").strip() for line in m.group(1).splitlines() if line.strip() and not line.strip().startswith("#"))
    raw = raw.replace("%%", "\x00").replace("%h", str(Path.home())).replace("\x00", "%")
    argv = shlex.split(raw)
    env = {}
    for em in re.finditer(r"^Environment=(.*)$", text, re.M):
        for tok in shlex.split(em.group(1).strip()):
            if "=" in tok:
                k, v = tok.split("=", 1)
                if k.startswith("STRATA_"):
                    env[k] = v
    return argv, env


def replace_flag(argv: list[str], flag: str, value: str) -> list[str]:
    out, i = [], 0
    while i < len(argv):
        if argv[i] == flag:
            out.extend([flag, value])
            i += 2
        else:
            out.append(argv[i])
            i += 1
    if flag not in out:
        out.extend([flag, value])
    return out


def http_json(url: str, payload: dict | None = None, timeout: int = 1200) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def build_micro_prompt() -> str:
    lines = [
        "Item %04d: rotary encoder %d indexes bearing %d; torque %.2f Nm, backlash %.4f rad, seal lot %d."
        % (i, (i * 7919) % 100003, (i * 104729) % 99991, (i * 0.137) % 50, (i * 0.0013) % 1, 7000 + i)
        for i in range(400)
    ]
    return "Audit table.\n" + "\n".join(lines) + "\nList any three lot numbers and their torque values briefly."


def parse_done_lines(log_path: Path, start_offset: int) -> list[dict]:
    text = log_path.read_text(errors="replace")[start_offset:]
    out = []
    for m in DONE_RE.finditer(text):
        out.append({
            "prompt_tokens": int(m.group(1)),
            "cached_tokens": int(m.group(2)),
            "out_tokens": int(m.group(3)),
            "elapsed_s": float(m.group(4)),
            "decode_tok_s": float(m.group(5)),
            "prefill_tok_s": float(m.group(6)),
            "expert_hit_pct": float(m.group(7)) if m.group(7) else None,
            "finish": m.group(8),
        })
    mtp = re.findall(r"MTP drafts accepted (\d+)/(\d+) \(([\d.]+)%\)", text)
    retry_lines = len(re.findall(r"fallback|retrying|rejected tool", text, re.I))
    return out, {"mtp_last_pct": float(mtp[-1][2]) if mtp else None, "retry_or_fallback_lines": retry_lines}


def run_micro(base: str, log_path: Path) -> dict:
    off = log_path.stat().st_size
    http_json(f"{base}/v1/chat/completions", {"messages": [{"role": "user", "content": "Reply OK."}], "max_tokens": 16, "stream": False})
    prompt = build_micro_prompt()
    resp = http_json(f"{base}/v1/chat/completions", {
        "messages": [{"role": "user", "content": prompt}], "max_tokens": 512, "stream": False,
    }, timeout=600)
    turns, extra = parse_done_lines(log_path, off)
    last = turns[-1] if turns else {}
    return {"prompt_tokens_reported": resp.get("usage", {}).get("prompt_tokens"), **last, **extra}


def isolated_omp_dir(work: Path, base: str, model: str) -> Path:
    d = work / "omp-home"
    if d.exists():
        import shutil
        shutil.rmtree(d)
    d.mkdir(parents=True)
    # Minimal models.yml pointing only at our local server; NO fallback chains, maxRetries=0.
    (d / "models.yml").write_text(
        "providers:\n"
        "  localbench:\n"
        f"    baseUrl: {base}/v1\n"
        "    api: openai-completions\n"
        "    apiKey: local\n"
        "    models:\n"
        f"      - id: {model}\n"
        "        contextWindow: 131072\n"
        "        maxTokens: 32768\n"
    )
    (d / "config.yml").write_text(
        "modelRoles:\n  default: localbench/" + model + "\n"
        "retry:\n  maxRetries: 0\n  fallbackChains: {}\n"
    )
    return d


def check_svg(svg_dir: Path) -> dict:
    candidates = sorted(svg_dir.glob("*.svg"), key=lambda p: -p.stat().st_size)
    if not candidates:
        return {"svg_present": False, "svg_valid": False}
    svg = candidates[0]
    try:
        root = ET.parse(svg).getroot()
        if root.tag != f"{{{SVG_NS}}}svg":
            return {"svg_file": svg.name, "svg_bytes": svg.stat().st_size, "svg_present": True,
                    "svg_valid": False, "svg_error": f"wrong root namespace {root.tag}"}
        png = svg.with_suffix(".png")
        r = subprocess.run(["rsvg-convert", "-w", "800", str(svg), "-o", str(png)], capture_output=True, timeout=30)
        return {"svg_file": svg.name, "svg_bytes": svg.stat().st_size, "svg_present": True,
                "svg_valid": True, "rendered_png": png.name if r.returncode == 0 else None}
    except Exception as e:
        return {"svg_file": svg.name, "svg_bytes": svg.stat().st_size, "svg_present": True, "svg_valid": False, "svg_error": str(e)[:200]}


def run_pelican(work: Path, base: str, model: str, log_path: Path, prompt_text: str) -> dict:
    svg_dir = work / "svg"
    svg_dir.mkdir(parents=True, exist_ok=True)
    (svg_dir / "prompt").write_text(prompt_text)
    off = log_path.stat().st_size
    omp_dir = isolated_omp_dir(work, base, model)
    env = os.environ.copy()
    env["PI_CODING_AGENT_DIR"] = str(omp_dir.resolve())
    stdout_text, t0 = "", time.time()
    try:
        r = subprocess.run(
            ["omp", "--print", "--auto-approve", "--max-time", "12m", "--model", f"localbench/{model}", prompt_text],
            cwd=svg_dir, env=env, capture_output=True, text=True, timeout=780,
        )
        rc, stderr_tail, stdout_text = r.returncode, r.stderr[-500:], r.stdout
    except subprocess.TimeoutExpired:
        rc, stderr_tail = 124, "subprocess timeout 780s"
    elapsed = round(time.time() - t0, 1)
    (work / "omp_stdout.txt").write_text(stdout_text)
    turns, extra = parse_done_lines(log_path, off)
    res = {
        "elapsed_s": elapsed, "omp_exit": rc, "stderr_tail": stderr_tail,
        "verified_model_turns": len(turns), **extra,
    }
    if turns:
        dec = sorted(t["decode_tok_s"] for t in turns)
        finishes: dict[str, int] = {}
        for t in turns:
            finishes[t["finish"]] = finishes.get(t["finish"], 0) + 1
        res.update({
            "output_tokens_total": sum(t["out_tokens"] for t in turns),
            "decode_median_tok_s": dec[len(dec) // 2],
            "decode_mean_tok_s": round(statistics.mean(dec), 1),
            "finish_reasons": finishes,
        })
        hits = [t["expert_hit_pct"] for t in turns if t["expert_hit_pct"] is not None]
        if hits:
            res["expert_hit_mean_pct"] = round(statistics.mean(hits), 2)
    # Instrument guard: refuse to score if our server did not serve the agent session.
    res["traffic_verified"] = len(turns) >= 5 and extra["retry_or_fallback_lines"] == 0
    if res["traffic_verified"]:
        res.update(check_svg(svg_dir))
    else:
        res["svg_valid"] = False
        res["scoring_error"] = "insufficient server traffic or fallback/retry detected; artifact not scored"
    return res


def stop_proc(proc: subprocess.Popen, log_path: Path) -> None:
    if proc.poll() is None:
        proc.send_signal(signal.SIGTERM)
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)
    # Wait until AMD VRAM allocation is released so the next model has full memory.
    vram_nodes = sorted(Path("/sys/class/drm").glob("card*/device/mem_info_vram_used"))
    for _ in range(30):
        used = sum(int(p.read_text().strip()) for p in vram_nodes if p.exists())
        if used < 2 * 1024 ** 3:
            break
        time.sleep(2)
    log(f"server stopped, VRAM free ({log_path.name})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--binary", type=Path, default=Path(__file__).resolve().parent / "rustingstrata", help="engine binary to run (default: ./rustingstrata next to script)")
    ap.add_argument("--port", type=int, default=8882)
    ap.add_argument("--prompt-file", type=Path, default=Path(__file__).resolve().parent / "pelican-prompt.txt")
    ap.add_argument("--units", nargs="+", required=True, metavar="NAME=UNIT.service")
    ap.add_argument("--unit-dir", type=Path, default=Path.home() / ".config/systemd/user")
    ap.add_argument("--skip-pelican", action="store_true", help="run micro benchmark only")
    args = ap.parse_args()

    base = f"http://127.0.0.1:{args.port}"
    prompt_text = args.prompt_file.read_text().strip()
    args.out.mkdir(parents=True, exist_ok=True)
    summary = {}

    for spec in args.units:
        name, unit_name = spec.split("=", 1)
        work = args.out / name
        work.mkdir(parents=True, exist_ok=True)
        log_path = work / "server.log"
        argv, unit_env = read_unit(args.unit_dir / unit_name)
        log(f"=== {name} ({unit_name}) ===")
        argv = replace_flag(argv, "--addr", f"127.0.0.1:{args.port}")
        argv = replace_flag(argv, "--alias", f"bench-{name}")
        argv = replace_flag(argv, "--prompt-cache", str(work / "pcache"))
        env = os.environ.copy()
        env.update(unit_env)
        env["STRATA_NO_UPDATE_CHECK"] = "1"
        log(f"launching binary: {args.binary}; extra env from unit: {unit_env}")
        if len(argv) > 1 and argv[0].endswith(".sh"):
            full_argv = [argv[0], str(args.binary)] + argv[2:]
        else:
            full_argv = [str(args.binary)] + argv[1:]
        with open(log_path, "w") as lf:
            proc = subprocess.Popen(full_argv, env=env, stdout=lf, stderr=subprocess.STDOUT)
        try:
            deadline = time.time() + 360
            healthy = False
            while time.time() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError(f"server exited early (code {proc.returncode}); see {log_path}")
                try:
                    h = http_json(f"{base}/health", timeout=3)
                    if h.get("status") == "ok":
                        healthy = True
                        break
                except Exception:
                    pass
                time.sleep(3)
            if not healthy:
                raise RuntimeError("server never became healthy within 360s")
            log(f"{name} healthy")
            micro = run_micro(base, log_path)
            log(f"{name} micro: {micro}")
            result = {"name": name, "unit": unit_name, "env_overrides": unit_env, "micro": micro}
            if not args.skip_pelican:
                pel = run_pelican(work, base, f"bench-{name}", log_path, prompt_text)
                log(f"{name} pelican: exit={pel['omp_exit']} elapsed={pel['elapsed_s']}s turns={pel['verified_model_turns']} verified={pel['traffic_verified']} valid_svg={pel['svg_valid']}")
                result["pelican"] = pel
            (work / "result.json").write_text(json.dumps(result, indent=2))
            summary[name] = result
        finally:
            stop_proc(proc, log_path)

    (args.out / "summary.json").write_text(json.dumps(summary, indent=2))
    log("ALL_DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
