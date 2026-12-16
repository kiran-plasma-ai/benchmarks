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
| `inkling2-v21` | `rx6800xt-inkling2-mini-ud-q3_k_xl-rustingstrata-vulkan-v21-benchmarks` | 2 | `07b3be5a393f` | Inkling 2 Mini UD-Q3_K_XL + pi LoRA on RustingStrata 1.8.4 v21 (controlled bench + pelican) |
| `inkling2-v22` | `rx6800xt-inkling2-mini-ud-q3_k_xl-rustingstrata-vulkan-v22-benchmarks` | 3 | `a9003ad1fe5a` | Inkling 2 Mini UD-Q3_K_XL + pi LoRA on RustingStrata 1.8.4 v22 (controlled bench + jcode pelican) |

All imported branches preserve the exact commit SHAs and trees of their source repositories. The branch
histories are independent (unrelated roots); `main` is not an ancestor of the benchmark branches.

The seven legacy source repositories were moved intact to
`../archive/benchmarks-pre-consolidation-20261216/` after verification.

## Creating or inspecting runs with Worktrunk (`wt`)

One benchmark repository, one branch per run:

```sh
# list worktrees and local branches without worktrees
wt -C /home/data3/node/strata/benchmarks list --branches

# open an existing benchmark branch in its own worktree
wt -C /home/data3/node/strata/benchmarks switch qwen4-ora26-v22-mtp4

# create a new experiment branch from the default branch (main)
wt -C /home/data3/node/strata/benchmarks switch --create qwen4-ora26-v22-mtp4-next

# create a new experiment from the current checkout instead of main
wt -C /home/data3/node/strata/benchmarks switch --create qwen4-ora26-v22-mtp4-ab --base HEAD
```

Worktrunk creates new worktrees as siblings by default (`../benchmarks.<branch>`). For non-interactive
automation pass `--no-cd --no-hooks`. Shell integration and the omp plugin were not configured.

## Public repository mapping

| Local branch | Public repository | Status |
|---|---|---|
| `qwen4-iq2s` | `kiran-plasma-ai/rx6800xt-qwen4-rustingstrata-vulkan-benchmarks` | already public; local branch matches its published tree |
| `qwen4-ora26-v22-mtp4` | `kiran-plasma-ai/rx6800xt-qwen4-ora26-rustingstrata-vulkan-v22-mtp4-benchmarks` | already public; branch commits `d0513a7..764c959` match |
| `qwen4-ora26-base`, `qwen4-ora26-v21`, `qwen4-ora26-v22`, `inkling2-v21`, `inkling2-v22` | none | not published |

Other public benchmark-related repositories not represented by these seven legacy local repos:
`kiran-plasma-ai/rx6800xt-llama-cpp-benchmarks` and `kiran-plasma-ai/bonsai-vulkan-rdna2`.
They were not imported, pushed to, or deleted during this consolidation; publication mapping is a future
decision.

The consolidated repository has no remote configured, and no GitHub repository was modified or pushed to.
