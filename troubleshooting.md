# Troubleshooting: error → cause → fix

Match the error, don't guess-and-retry.

## Install phase

**`Failed building wheel for torch-sparse` (or torch-scatter, etc.)**
Cause: it's compiling — no prebuilt wheel was matched.
Fix: check the `-f` link and whether that torch version has wheels. Prefer dropping
torch to a version that has wheels over compiling. See playbook PyG entry.

**`Solving environment: failed ... Found conflicts!` (conda)**
Cause: installing a heavy package into a crowded env (especially base).
Fix: make a fresh env. `conda create -n xxx -c conda-forge <pkg>`.

**Very slow download / partial download / connection reset**
Cause: not using a China mirror, or hitting download.pytorch.org directly.
Fix: see china-mirrors.md. torch via NJU/SJTU mirror, ordinary packages via Tsinghua/cernet.

**`pip install` wants to upgrade/downgrade torch or numpy**
Cause: the target package's declared deps conflict with the existing env.
Fix: `--dry-run` first. If it would move a core package → stop, open a new env;
don't force it into the existing env.

## Import / runtime phase (pip reported success but it won't run)

**`Detected that PyTorch and torch_sparse were compiled with different CUDA versions`**
Cause: extension cuda ≠ torch cuda.
Fix: uninstall the extension, reinstall the wheel matched to the
`torch + cuda + python` four-tuple.

**`undefined symbol: _ZN5torch8autograd...` (on import torch_scatter)**
Cause: extension's torch major.minor ≠ installed torch (often after torch upgrade,
or nightly torch).
Fix: reinstall the extension wheel matched **exactly** to the current torch. Confirm
with `python -c "import torch;print(torch.__version__)"` first.

**`Segmentation fault (core dumped)` (crash on import)**
Cause: cuda path/version mismatch, common with PyG extensions.
Fix: redo the four-tuple alignment; check `LD_LIBRARY_PATH` for a stray wrong cuda.

**`No module named 'torch_scatter._scatter_cuda'` (or similar `_cuda` submodule missing)**
Cause: a CPU-build extension installed but the code wants cuda, or compile didn't find cuda.
Fix: reinstall the cuXXX wheel (not the cpu one).

**`torch.cuda.is_available()` returns False**
Cause: a CPU torch build, or the driver/container isn't exposing the GPU.
Fix: confirm the build is +cuXXX (`torch.__version__` should contain `+cu`); confirm
`nvidia-smi` sees the card; reinstall with an explicit cuda index-url.

**`A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x`**
Cause: NumPy 2.0 ABI break — a package compiled against numpy 1.x under numpy 2.x.
Fix: `pip install 'numpy<2'` (simplest), or upgrade the offending package to a
numpy-2 build. Best avoided proactively: pin numpy<2 when torch ≤ 2.1. See playbook.

**`ValueError: numpy.dtype size changed, may indicate binary incompatibility`**
Cause: same numpy ABI mismatch (often `Expected 96 ... got 88`).
Fix: align numpy with what the compiled deps expect — usually `numpy<2`.

**`ModuleNotFoundError: No module named 'pytorch_lightning'` (but lightning is installed)**
Cause: the package was renamed/split; code imports `pytorch_lightning` but only
`lightning` is installed (or vice versa).
Fix: install the distribution matching the import the code uses. See playbook lightning entry.

**`TypeError: __init__() got an unexpected keyword argument 'gpus'` (Lightning)**
Cause: `Trainer(gpus=...)` removed in Lightning 2.0.
Fix: `Trainer(accelerator="gpu", devices=...)`, or pin Lightning 1.x for old code.

## Compile phase

**`nvcc fatal: unsupported gcc version`**
Cause: nvcc's required host gcc ≠ current gcc.
Fix: install a matched gcc + cuda-nvcc pair via conda; don't touch system gcc.

**cmake `Could NOT find CUDA` / `CUDA_HOME not set`**
Fix: `export CUDA_HOME=$CONDA_PREFIX` (when using conda-installed cuda-toolkit).

**Build hangs / architecture errors**
Cause: `TORCH_CUDA_ARCH_LIST` unset, compiling all architectures.
Fix: set it to your GPU's compute capability, e.g. A100 `export TORCH_CUDA_ARCH_LIST="8.0"`.

**`fatal error: <charconv>: No such file` (compiling rdkit or other C++17)**
Cause: gcc < 8.3.
Fix: `conda install -c conda-forge gxx_linux-64=11`; better, don't compile — use the
conda-forge prebuilt package.

## Old-code reproduction

**Old `.pt` / `processed/` data won't load in new PyG**
Fix: see playbook "Old PyG .pt binary migration". Prefer running in the locked old env.

**`cannot import name X from torch_geometric...` in old code**
Cause: the API was moved/removed in a newer version.
Fix: install the PyG version contemporaneous with the code (check repo commit date
or requirements); lock it in a fresh env.
