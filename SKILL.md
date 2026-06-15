---
name: ai4sci-env-setup
description: >-
  Install and reproduce AI4Science Python repos under mainland-China network
  conditions, without breaking the user's existing environment or CUDA. Use this
  skill WHENEVER the user gives a GitHub repo and wants it installed/run, hands
  over a requirements.txt / environment.yml / setup.py, or asks to set up an env
  for torch, PyG (torch-geometric / torch-scatter / torch-sparse / torch-cluster),
  DGL, rdkit, or pytorch-lightning. Also trigger on slow downloads, "compiled with
  different CUDA version", "undefined symbol", "Failed building wheel",
  "numpy.dtype size changed", "module compiled against NumPy 1.x", segfault-on-import,
  ModuleNotFoundError for renamed packages, or any request phrased as 装不上 / 镜像 /
  国内源 / 版本对齐 / 复现旧代码 / 装环境. Do NOT just run `pip install -r requirements.txt`
  blindly — that file is usually an over-pinned freeze from the author's old machine;
  this skill audits it against the local machine first and proposes safe substitutions.
---

# AI4Science Environment Setup & Reproduction

Get an AI4Science repo running on the user's actual machine, under China network
conditions, **without breaking anything that already works**. The naive path —
clone repo, `pip install -r requirements.txt` — fails constantly because those
files are over-pinned freezes exported from the author's machine years ago, and
they say nothing about whether they fit *this* GPU, driver, or the packages
already installed here.

The fix is a strict ordering: **find out what the machine can take, then find out
what the code needs, then solve for the best overlap.** Never assume hardware or
versions — probe them.

## Default posture

- **Aggressive substitution, but only inside a non-destructive boundary.** Prefer
  getting the code running on modern, easy-to-install versions over faithfully
  reproducing the author's exact pins — UNLESS the code has hard constraints
  (removed APIs, old binaries it must read). "Aggressive" is only fully unleashed
  in a *fresh* environment; when installing into an existing env, any substitution
  that would move `torch`, `numpy`, `cuda`, or other core packages is downgraded to
  "open a new env" instead.
- **Report, don't block.** When a conflict forces a new environment, print the
  conflict report and the planned env, then keep going — opening the conda env and
  proceeding. The report gives the owner a chance to offer a better plan; it is not
  a gate that stalls the work.
- **conda for environments, pip for packages inside them.** AI4Sci deps (rdkit,
  cudatoolkit, isolated gcc) are best from conda; torch/PyG wheels are best from pip.
  Use `mamba` in place of `conda` if available (much faster solves).

## The three-step chain

### Step 1 — Probe the machine (always first, never skipped)

Run the diagnostic script and read its output before touching anything:

```bash
bash scripts/diagnose.sh
```

It reports: GPU model (→ compute arch), **driver version (→ the CUDA *ceiling*;
drivers are backward compatible, so a cu118 wheel runs fine on a cu121-capable
driver)**, any system CUDA toolkit, gcc version, and — critically for the
non-destructive rule — **what core packages (torch, numpy, scipy) are already
installed in the current and other conda envs**. These existing versions are
themselves constraints: in a non-destructive install you must fit around the numpy
already present, not fight it.

If the script is unavailable, the same probes are listed in
`references/diagnostics.md` to run by hand.

Do not assume hardware tiers or pin a CUDA version up front — Step 1 supplies them.

### Step 2 — Collect what the code needs (gather only, don't decide)

Pull constraints from every source, in descending authority:
`environment.yml` / `requirements.txt` pins → `setup.py` / `pyproject.toml`
`install_requires` → README install steps → **what the code actually imports and
which version-sensitive APIs it calls** → git commit era (rough lower bound on the stack).

Run the audit helper to parse the dependency files and flag issues:

```bash
python scripts/audit_requirements.py <path-to-repo>
```

It classifies each requirement (see `references/requirements-audit.md` for the
logic) into: hard core constraint, releasable noise pin, renamed/moved package,
git or dead URL, or missing-guardrail (e.g. unpinned numpy). It only reports — it
does not install.

Also scan for hidden install steps that requirements never mention: `pip install -e .`
for the repo itself, custom CUDA kernels compiled in `setup.py` or a build script,
pretrained weights or datasets that must be downloaded. Flag these.

### Step 3 — Solve for the best overlap, then act

Now intersect "what the machine can take" (Step 1) with "what the code needs"
(Step 2) and produce a substitution plan:

1. The driver's CUDA ceiling prunes the torch options (a cu121 wheel is out if the
   driver only supports cu118).
2. Hard code constraints decide whether aggressive upgrades are allowed at all. If
   the code reads old PyG `.pt` binaries or calls removed APIs, lean toward
   reproducing the old stack instead of upgrading.
3. Converge onto a **known-good combination** — see `references/known-good-matrix.md`.
   That file is organized *by CUDA version* (the thing Step 1 gives you), and within
   each, lists torch / PyG-extension / lightning / numpy versions verified to mesh.
   Look up the row for the probed CUDA, don't assume one. Add guardrails the matrix
   prescribes (most importantly `numpy<2` whenever torch ≤ 2.1, to avoid the NumPy 2.0
   ABI break).
4. Configure China mirrors before any download — see `references/china-mirrors.md`.
5. Decide install target via the escalation ladder below.

Output a short plan: chosen versions, what was substituted and why, risk level per
substitution, and the install target. With `report-only` as the default, present
this and let the owner weigh in — but per "report, don't block," if no better plan
is offered, proceed.

## Escalation ladder (install target)

```
Can every needed package go into the CURRENT env without moving torch/numpy/cuda?
  ├─ YES → install here. Verify with `pip install --dry-run` first that nothing
  │        core would be touched (see references/non-destructive.md).
  └─ NO (a substitution would move a core package, or solver conflicts)
        → Print conflict report + the env you intend to create.
        → Open a fresh conda env and continue (do NOT stall waiting):
              conda create -n repro_<repo> python=<X.Y> -y
              conda activate repro_<repo>
          Install packages with pip inside it. Bring in rdkit / isolated gcc /
          cudatoolkit via conda when needed.
```

Never modify system-level CUDA or gcc. Isolation always lives inside conda envs.

## Step 4 — Verify (pip "success" ≠ it runs)

Compiled extensions can install cleanly and still fail at import. Always verify:

```bash
bash scripts/verify_install.sh   # or run the checks in references/diagnostics.md
```

Minimum bar: every core package imports without `undefined symbol`, NumPy-ABI, or
segfault errors, and `torch.cuda.is_available()` is True when a GPU is expected.
Better: run the repo's own test or demo. The verification depth scales with how
aggressive the substitution was.

## When things break

`references/troubleshooting.md` maps concrete errors → cause → fix. Consult it
directly on `undefined symbol`, `compiled with different CUDA versions`,
`Failed building wheel`, `numpy.dtype size changed`, ABI messages, or
segfault-on-import — don't guess-and-retry.

## Package-specific knowledge

`references/package-playbook.md` has dedicated entries (dependency chain, version
rules, whether prebuilt wheels exist, common traps, fixes) for the packages that
break most: torch, the PyG extensions, DGL, rdkit, pytorch-lightning, and numpy.
Check it before installing any of these; check it before hand-compiling anything.

## Reference map

| File | When to read it |
|---|---|
| `references/diagnostics.md` | Manual probe + verify commands if scripts unavailable |
| `references/requirements-audit.md` | The classification logic behind the audit |
| `references/known-good-matrix.md` | Step 3: pick a verified version combo for the probed CUDA |
| `references/china-mirrors.md` | Configure mirrors before downloading |
| `references/non-destructive.md` | Dry-run technique; deciding here-vs-new-env |
| `references/package-playbook.md` | Per-package install strategy and traps |
| `references/troubleshooting.md` | Error → cause → fix lookup |
