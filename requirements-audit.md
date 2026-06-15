# Requirements Audit — classification logic

The logic behind `scripts/audit_requirements.py`. A requirements.txt is usually an
over-pinned `pip freeze` from the author's old machine; this is how to separate the
few real constraints from the noise, so substitution targets the right things.

## Classify each requirement

**Strong dependency** — drives the version graph; resolve first. A package is strong
if it entangles CUDA, a compiler, or the binary ABI:
torch / torchvision / torchaudio, the PyG five-pack (torch-scatter, torch-sparse,
torch-cluster, torch-spline-conv, pyg-lib), torch-geometric, dgl, rdkit, numpy.
Anchor on torch, then fit the rest around it.

**Noise pin** — a precise `==` on a transitive dependency the author froze
(e.g. `idna==3.4`, `six==1.16.0`). Almost never a real constraint. Don't fight it;
let the resolver pick it around the strong deps. Relax/drop unless it actually conflicts.

**Renamed / moved / deprecated** — fix the name before installing:
- `sklearn` → `scikit-learn` (the `sklearn` shim is deprecated).
- `rdkit-pypi` → `rdkit` (rdkit-pypi is abandoned, only up to py3.9).
- `pytorch-lightning` vs `lightning` — the project was renamed/split. Match the
  installed distribution to the import name the code actually uses, or you get
  ModuleNotFoundError despite a "successful" install.
- torch-geometric is fine, but its extensions install from data.pyg.org, not PyPI.

**VCS / git dependency** — `git+https://...@<commit>` or `-e`. May be unreachable
(author's private/deleted repo) or pin a dead commit. Flag for manual handling;
try to find the package on PyPI or a live fork.

**Missing guardrail** — something the file *should* constrain but doesn't. The key
case: **unpinned numpy**. Aggressive installs then pull numpy 2.x and break anything
compiled against numpy 1.x. Rule: if the chosen torch ≤ 2.1, add `numpy<2`; only
allow numpy 2.x when the whole stack is numpy-2 ready.

## Beyond the dependency files

Requirements never mention everything. Also grep the repo for hidden install steps:
- `pip install -e .` — the repo installs itself as a package.
- Custom CUDA kernels compiled in `setup.py` or a separate build script.
- Pretrained weights / datasets that must be downloaded before anything runs.
- README prose listing versions that the requirements file omits.

## Reconstructing when there's no dependency file

Many older repos have none — just README prose. Infer the stack from:
- what the code imports (which strong deps are actually used),
- version-sensitive API usage (e.g. PyG `Data` patterns, `Trainer(gpus=...)`),
- the git commit era as a rough lower bound,
then converge onto the nearest known-good seed row.

## Output discipline

Default is report-only: present the classified plan with a risk level per
substitution, let the owner weigh in. Per "report, don't block," if no better plan
is offered, proceed with the plan.
