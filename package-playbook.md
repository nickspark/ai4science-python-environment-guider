# Package Playbook

Per-package: dependency chain / version rules / prebuilt-wheel availability /
common traps / fixes. Check the relevant entry before installing any of these,
and before hand-compiling anything.

---

## torch

**Chain**: driver → (torch bundles its own CUDA runtime). Installing torch needs
no system CUDA toolkit.
**Version rule**: only constraint is `nvidia-smi`'s CUDA ceiling ≥ torch's cuXXX,
and python within torch's supported range (e.g. torch 2.1 ⇒ py3.8–3.11).
**Wheels**: all official; use a China pytorch-wheels mirror.
**Trap**: ending up with the CPU build (`torch.cuda.is_available()` False) — usually
no cuXXX index-url specified. Fix: explicit `--index-url .../cuXXX` and pin the version.
**Role**: this is the root anchor of the version graph. Don't script its version
choice — that's the Step 3 decision the agent makes.

---

## PyG five-pack: torch-scatter / torch-sparse / torch-cluster / torch-spline-conv / pyg-lib

**The single highest-frequency failure in AI4Sci installs. Use
`scripts/install_pyg_ext.py` instead of hand-building the command.**

**Chain**: torch (specific version + specific cuda) → these extensions' prebuilt
`.so`, which must be compiled against the **exact same** torch version and cuda.
**Version rule (iron law)**: the wheel is selected by the four-tuple
`torch major.minor + cuda + python + platform`. Get one wrong → import fails.
**Wheels**: yes, at `https://data.pyg.org/whl/torch-${TORCH}+${CUDA}.html`.

**Step 0 — do you even need them?** From PyG 2.3, basic GNNs run WITHOUT these
extensions (pure python). Grep the code: if nothing imports `torch_scatter` etc.,
just `pip install torch_geometric` and skip all the compilation pain.

**Correct install** (confirm the installed torch first, then fill in):
```bash
python -c "import torch; print(torch.__version__, torch.version.cuda)"
# e.g. 2.1.0 / 11.8  -> TORCH=2.1.0 CUDA=cu118
pip install pyg_lib torch_scatter torch_sparse torch_cluster torch_spline_conv \
  -f https://data.pyg.org/whl/torch-2.1.0+cu118.html
pip install torch_geometric
```

**Traps & fixes**:
- `Detected that PyTorch and torch_sparse were compiled with different CUDA versions`
  → extension cuda ≠ torch cuda. Uninstall, reinstall the four-tuple-matched wheel.
- `undefined symbol: _ZN5torch...` → extension's torch major.minor ≠ installed torch
  (common after a torch upgrade, or installing nightly torch). Reinstall extensions
  matched to the exact torch.
- `Failed building wheel for torch-sparse` → it's compiling, i.e. no prebuilt wheel
  was matched (torch too new, or `-f` link wrong/ineffective). Prefer dropping torch
  to a version that HAS wheels over compiling.
- `Segmentation fault (core dumped)` or `No module named 'torch_*._*_cuda'` on import
  → cuda path/version mismatch. Same four-tuple realignment.
- **torch too new, no wheels yet**: PyG-extension wheel releases lag torch. Per the
  aggressive-but-safe rule, drop to the nearest torch with a full wheel set (e.g.
  2.7 → 2.4 or 2.1) — the whole env gets much smoother.

---

## DGL

**Chain**: torch (wider version tolerance than the PyG five-pack) → DGL's prebuilt
`.so`, keyed by cuda. Same "pip-ok-but-import-fails" failure shape — script it via
`install_pyg_ext.py --target dgl`.
**Wheels**: dedicated index `https://data.dgl.ai/wheels/torch-${T}/${CUDA}/repo.html`.
```bash
pip install dgl -f https://data.dgl.ai/wheels/torch-2.1/cu118/repo.html
```
**Trap**: a bare `pip install dgl` often grabs a non-CUDA or version-mismatched build.
Always go through the index with the right cuda tag.

---

## rdkit

**Chain**: C++ (boost-backed).
**Install (prefer conda-forge)**:
```bash
conda install -c conda-forge rdkit
# modern pip wheel also exists (the distribution is named `rdkit`):
pip install rdkit          # official PyPI wheels since 2022.9
```
**Traps**:
- Old tutorials say `rdkit-pypi`: abandoned, only up to py3.9. Use `rdkit`
  (official wheel) or conda-forge.
- `conda install rdkit` in a crowded base env throws a wall of conflicts: don't
  install into base — make a fresh env: `conda create -n chem -c conda-forge rdkit`.
- Building rdkit from source (rarely needed) needs gcc ≥ 8.3 (C++17 `<charconv>`);
  conda's default gcc may be 7.3 (too old), and boost/py-boost versions clash easily.
  Always use the prebuilt package unless there's a strong reason not to.

---

## pytorch-lightning

**The big trap is the rename**, which collides head-on with "install from
requirements as-is":
- The project was renamed/split: the package can be `pytorch-lightning`
  (import `pytorch_lightning`) OR `lightning` (import `lightning.pytorch`). Old code
  doing `import pytorch_lightning as pl` will `ModuleNotFoundError` in an env where
  only `lightning` is installed, and vice versa. **Match the installed distribution
  to the import name the code actually uses.**

**1.x → 2.0 API breaks** (hit when aggressively upgrading old code):
- `Trainer(gpus=...)` was deprecated in 1.7 and **removed in 2.0** — old code with
  `Trainer(gpus=1)` errors on 2.x. Use `Trainer(accelerator="gpu", devices=1)`.
- `pytorch_lightning.profiler` → `pytorch_lightning.profilers`.
- `Trainer(auto_select_gpus=...)` → `find_usable_cuda_devices`.
- 1.9 → 2.0 is mostly smooth; jumps from older versions hit the above.

**Chain risk**: Lightning follows NEP 29, so a newer Lightning may *require* a newer
torch/python. Installing "latest lightning" can therefore force a torch bump —
which, under the non-destructive rule in an existing env, means open a new env
instead. Pin Lightning to the seed-row version for the chosen torch.

---

## numpy (ABI guardrail, not an install recipe)

NumPy 2.0 (mid-2024) **broke the ABI**: binaries compiled against numpy 1.x crash
on import under 2.0. This is the #1 hidden killer of aggressive "install latest"
on old repos whose requirements never pinned numpy.
**Errors**: `A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x`,
or `ValueError: numpy.dtype size changed, may indicate binary incompatibility`.
**Compatibility line**: torch ≤ 2.1 + numpy 2.0 → `.numpy()`/`from_numpy()` break;
torch ≥ 2.2 is numpy-2 ready.
**Rule**: pin `numpy<2` whenever the chosen torch ≤ 2.1, OR when any compiled strong
dep in the repo lacks a numpy-2 build. Apply this guardrail across the whole graph
proactively — don't wait for the import to crash.

---

## Packages that need compiling (generic last resort)

Only here once you've confirmed no prebuilt wheel exists anywhere.

**First, find someone else's prebuilt wheel** (skips all cmake pain):
- Search terms: `<pkg> <version> whl cuXXX cp3x linux`, `<pkg> precompiled wheel torch X.Y`,
  the repo's GitHub Releases page, issues (people post self-built wheels), and
  huggingface space requirements.
- In China: CSDN / Zhihu often share matching `.whl` files; gitee mirror repos.
- Install with `pip install ./<file>.whl`, then verify import.

**If you truly must compile, isolate the toolchain in conda (never touch system gcc/cuda)**:
```bash
conda create -n build_env python=3.10 -y && conda activate build_env
conda install -c conda-forge gxx_linux-64=11 cmake ninja -y   # isolated gcc
conda install -c nvidia cuda-nvcc cuda-toolkit -y             # isolated nvcc (for cuda exts)
export TORCH_CUDA_ARCH_LIST="8.0"   # set to YOUR gpu: V100=7.0 A100=8.0 RTX30=8.6 RTX40=8.9
pip install <pkg> --no-build-isolation -v
```
**Compile traps**:
- cmake can't find cuda → `export CUDA_HOME=$CONDA_PREFIX`.
- unsupported arch / very slow build → `TORCH_CUDA_ARCH_LIST` unset or wrong.
- `nvcc fatal: unsupported gcc version` → nvcc/gcc mismatch; install matched pair via conda.
- compiling against the wrong torch → `--no-build-isolation` uses the env's torch headers.

---

## Old PyG `.pt` binary migration (your recurring pain)

Old-version PyG `processed/*.pt` won't load in new PyG (`Data` storage changed
around 2.0). In order of preference:
1. Run in the locked old-version env; don't migrate.
2. Delete `processed/`, keep `raw/`, let the new version re-`process()`.
3. Cross-version read: in the old env, `torch.load` then extract the inner tensors
   (x / edge_index / y …) to a plain dict on disk; rebuild `Data` with the new API
   in the new env.
