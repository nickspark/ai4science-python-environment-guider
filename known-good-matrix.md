# Known-Good Matrix

Two parts: **seed combos** (verified version islands to converge onto) and the
**extension protocol** (how to place a strong dependency the seeds don't cover).
The seeds are seeds, not an exhaustive list — when you hit a strong dep outside
them, you grow a dependency graph from the nearest seed rather than giving up.

This file is organized **by CUDA tag**, because Step 1 (machine probe) gives you
the driver's CUDA ceiling first. Look up the row at or below that ceiling — never
assume a CUDA version.

## What counts as a "strong dependency"

A package is **strong** (it drives the version graph) if any of these hold:

- It ships a CUDA/C++ extension that must match torch's version **and** CUDA
  exactly — torch-scatter/sparse/cluster/spline-conv, pyg-lib, DGL, custom kernels.
- It's a large C++/CUDA library whose install pulls in a compiler or system libs —
  torch itself, rdkit (boost).
- It can trigger a binary-ABI chain reaction — numpy (NumPy 2.0's ABI break crashes
  every extension compiled against 1.x).

Everything else (matplotlib, tqdm, pandas, networkx, pyyaml, ...) is **weak**: pure
Python or depends only on things unrelated to CUDA/gcc. Weak deps do NOT enter the
matrix — let pip resolve them around the strong ones.

## Seed combos (CUDA-keyed islands)

Pick the row whose CUDA tag is ≤ the probed driver ceiling. Within a row, every
listed version is verified to mesh. `numpy<2` appears wherever torch ≤ 2.1.

### cu118 — the smoothest, widest-wheel-coverage island (default when unsure)
- torch 2.1.0 + torchvision 0.16.0 + torchaudio 2.1.0
- PyG five-pack: from `https://data.pyg.org/whl/torch-2.1.0+cu118.html`
- torch-geometric 2.4–2.6
- pytorch-lightning 2.1.x  (import name `pytorch_lightning` OR `lightning` — verify)
- dgl: from `https://data.dgl.ai/wheels/torch-2.1/cu118/repo.html`
- **numpy<2** (torch 2.1's `.numpy()`/`from_numpy()` break under numpy 2.0)
- python 3.10

### cu121 — newer hardware (e.g. driver only as new as you need)
- torch 2.4.0 + torchvision 0.19.0 + torchaudio 2.4.0
- PyG five-pack: from `https://data.pyg.org/whl/torch-2.4.0+cu121.html`
- torch-geometric 2.5–2.6
- pytorch-lightning 2.3–2.4
- dgl: from `https://data.dgl.ai/wheels/torch-2.4/cu121/repo.html`
- numpy 2.x OK here (torch ≥ 2.2 is numpy-2 ready) — but still pin numpy<2 if any
  other strong dep in the repo is compiled against 1.x and has no numpy-2 build
- python 3.10–3.11

### cu117 — old-code reproduction anchor
- torch 1.13.1 + torchvision 0.14.1 + torchaudio 0.13.1
- PyG five-pack: from `https://data.pyg.org/whl/torch-1.13.0+cu117.html`
- torch-geometric 2.2–2.3  (2.3+ no longer *requires* the five-pack for basic GNNs)
- pytorch-lightning 1.8–1.9  (1.x Trainer API: `Trainer(gpus=...)` still works here)
- dgl: from `https://data.dgl.ai/wheels/torch-1.13/cu117/repo.html`
- **numpy<2** (mandatory)
- python 3.9–3.10

> Need an even older island (cu102-era torch 1.6/1.8)? Those wheels still exist on
> the same indices with fewer CUDA options; build the row on demand via the protocol
> below, anchored on the torch version the old code pins.

## Extension protocol — placing a strong dep the seeds don't cover

When the repo needs a strong dependency not in a seed row (e.g. a niche geometry
library with its own CUDA kernel), derive its version instead of guessing:

1. **Anchor on torch.** From Step 1's CUDA ceiling, lock the torch version+CUDA
   (use the nearest seed row). torch is the root; almost everything hangs off it.
2. **Read the new package's torch constraint.** Check its wheel index / setup.py /
   release notes for which torch versions it supports. Intersect with the anchored torch.
3. **Find its prebuilt wheel by the four-tuple** (torch + cuda + python + platform).
   If it has a dedicated index (like PyG/DGL), use it. If not, search for a
   community-built wheel (see package-playbook.md "packages that need compiling").
   Compile only as a last resort, with an isolated conda toolchain.
4. **Apply the numpy guardrail** across the whole graph (torch ≤ 2.1 → numpy<2).
5. **If satisfying the package would require moving torch**, it's incompatible with
   this island: either switch islands (re-lock the whole row around a torch the
   package supports) or report the conflict. Never silently bump torch to please one dep.

The PyG five-pack and DGL are the two strong-dep families common enough to be
scripted — use `scripts/install_pyg_ext.py` rather than hand-deriving them.
