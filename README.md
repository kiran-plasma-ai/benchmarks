# RX 6800 XT benchmark runs

One local benchmark git repository for the RX 6800 XT RustingStrata / Qwen4 / Inkling experiments.
Each benchmark run or model/engine version lives on its own branch; `main` is the index and branch map.

## Branch map

| Branch | Legacy source repository | Commits | Tip | Run |
|---|---|---:|---|---|
| `qwen4-iq2s` | `rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` | 3 | `cccca58a7210` | Qwen4-35B-A3B IQ2_S on RustingStrata Vulkan (initial public benchmark) |
| `qwen4-ora26-base` | `rx6800xt-qwen4-ora-2.6bpw-rustingstrata-vulkan-benchmarks` | 13 | `9a542bb85130` | Qwen4-35B-A3B Ora 2.6bpw on RustingStrata Vulkan (base/tuning history) |
| `qwen4-ora26-v21` | `rx6800xt-qwen4-ora-2.6bpw-rustingstrata-vulkan-v21-benchmarks` | 2 | `5221844c48c6` | Qwen4 Ora 2.6bpw on RustingStrata 1.8.4 v21 (controlled bench + pelican) |
| `qwen4-ora26-v22` | `rx6800xt-qwen4-ora-2.6bpw-rustingstrata-vulkan-v22-benchmarks` | 2 | `6f451bd0be85` | Qwen4 Ora 2.6bpw on RustingStrata 1.8.4 v22 (controlled bench + jcode pelican) |
| `qwen4-ora26-v22-mtp4` | `rx6800xt-qwen4-ora-2.6bpw-rustingstrata-vulkan-v22-mtp4-benchmarks` | 2 | `764c95936a0f` | Qwen4 Ora 2.6bpw on RustingStrata 1.8.4 v22 with MTP4 tuned profile (controlled bench + jcode pelican + observational rate) |
| `qwen4-ora26-v29-mtp4` | created from `main` with `wt switch --create` (local-only) | 1 new | `d66ac337eb08` | Qwen4 Ora 2.6bpw + Q8 engram on RustingStrata 1.8.5 v29 with MTP4 and full expert residency (controlled bench + jcode pelican) |
| `inkling2-v21` | `rx6800xt-inkling2-mini-ud-q3_k_xl-rustingstrata-vulkan-v21-benchmarks` | 2 | `07b3be5a393f` | Inkling 2 Mini UD-Q3_K_XL + pi LoRA on RustingStrata 1.8.4 v21 (controlled bench + pelican) |
| `inkling2-v22` | `rx6800xt-inkling2-mini-ud-q3_k_xl-rustingstrata-vulkan-v22-benchmarks` | 3 | `a9003ad1fe5a` | Inkling 2 Mini UD-Q3_K_XL + pi LoRA on RustingStrata 1.8.4 v22 (controlled bench + jcode pelican) |
| `qwen4-q3k-v31-cardaligned` | created from `main` with `wt switch --create` (local-only) | 1 new | `d3ae90bed` | Qwen4-35B-A3B ISTA GSQ-RCO Q3_K + Q8 ngram on RustingStrata 1.8.7 v31 with card-aligned sampling (engine v30→v187 A/B, 45K recall A/B, screening, long-context findings, omp pelican) |
| `inkling2-v31-pi` | created from `main` with `wt switch --create` (local-only) | 1 new | `95f3e479` | Inkling 2 Mini UD-Q3_K_XL + Pi LoRA on RustingStrata 1.8.7 v31 tuned sampling (sampling-corruption isolation matrix, omp pelican) |
| `qwen4-inkling-runbook` | created from `main` (local-only) | 1 new | `8a4d699` | Run-book: how to run Qwen4-35B-A3B + Inkling-2-Mini on RustingStrata v31 (service defs, card-aligned sampling, follow-up tests: empty-string XML / repeat-1.05 / replay-on-off cleared, grammar-lockup open; model screening) |

All imported branches preserve the exact commit SHAs and trees of their source repositories. The branch
histories are independent (unrelated roots); `main` is not an ancestor of the benchmark branches.

The seven legacy source repositories were archived during migration, verified against these branches,
and removed on 2026-12-16.

## Creating or inspecting runs with Worktrunk (`wt`)

One benchmark repository, one branch per run:

```sh
# list worktrees and local branches without worktrees
wt -C /path/to/benchmarks list --branches

# open an existing benchmark branch in its own worktree
wt -C /path/to/benchmarks switch qwen4-ora26-v22-mtp4

# create a new experiment branch from the default branch (main)
wt -C /path/to/benchmarks switch --create qwen4-ora26-v22-mtp4-next

# create a new experiment from the current checkout instead of main
wt -C /path/to/benchmarks switch --create qwen4-ora26-v22-mtp4-ab --base HEAD
```

Worktrunk creates new worktrees as siblings by default (`../benchmarks.<branch>`). For non-interactive
automation pass `--no-cd --no-hooks`. Shell integration and the omp plugin were not configured.

## Public repository mapping

The seven previously imported run branches are published in the single unified public repository
`kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks`; `main` holds this index and branch map.
Each imported branch keeps its exact imported commits and tree. The new `qwen4-ora26-v29-mtp4` branch is
local-only and has not been pushed.

| Local branch | Public location | Status |
|---|---|---|
| `qwen4-iq2s` | `kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` branch `qwen4-iq2s` | published; preserves the original public `main` history |
| `qwen4-ora26-base` | `kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` branch `qwen4-ora26-base` | published |
| `qwen4-ora26-v21` | `kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` branch `qwen4-ora26-v21` | published |
| `qwen4-ora26-v22` | `kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` branch `qwen4-ora26-v22` | published |
| `qwen4-ora26-v22-mtp4` | `kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` branch `qwen4-ora26-v22-mtp4` | published; history from the retired standalone MTP4 repository |
| `inkling2-v21` | `kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` branch `inkling2-v21` | published |
| `inkling2-v22` | `kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` branch `inkling2-v22` | published |
| `qwen4-ora26-v29-mtp4` | not published | local-only; created from `main` with `wt switch --create` |

The standalone `rx6800xt-qwen4-ora26-rustingstrata-vulkan-v22-mtp4-benchmarks` repository was retired on
2026-12-16; its history is preserved as branch `qwen4-ora26-v22-mtp4` in the unified repository.

Other public benchmark-related repositories not represented by these seven legacy local repos:
`kiran-plasma-ai/rx6800xt-llama-cpp-benchmarks` and `kiran-plasma-ai/bonsai-vulkan-rdna2`.
They were not imported, pushed to, or deleted during this consolidation.
