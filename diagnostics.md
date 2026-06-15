# Manual Diagnostics & Verification

Run these by hand if the scripts aren't available. Same probes as
`scripts/diagnose.sh` (Step 1) and `scripts/verify_install.sh` (Step 4).

## Step 1 — probe the machine

```bash
# GPU + driver. The "CUDA Version" here is the driver's CEILING (backward compatible),
# NOT what you must install. A cu118 wheel runs fine on a cu121-capable driver.
nvidia-smi
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader

# System CUDA toolkit — only needed for compiling from source.
nvcc --version 2>/dev/null || echo "no nvcc (fine for prebuilt wheels)"

# gcc — only needed for compiling. C++17 builds (rdkit) need >= 8.3.
gcc --version

# conda/mamba availability + existing envs (mamba preferred for speed)
conda env list

# Core packages already installed in the ACTIVE interpreter — these are
# non-destructive constraints you must fit around.
python -c "
import importlib
for m in ['torch','numpy','scipy','torch_geometric','rdkit','pytorch_lightning','lightning','dgl']:
    try:
        mod=importlib.import_module(m); v=getattr(mod,'__version__','?')
        extra=''
        if m=='torch':
            try: extra=f' (CUDA {mod.version.cuda}, avail={mod.cuda.is_available()})'
            except Exception: pass
        print(f'{m}: {v}{extra}')
    except Exception:
        print(f'{m}: not installed')
"
```

## Step 4 — verify the install actually works

pip "success" does not mean a compiled extension imports. Force-import everything:

```bash
python -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available())"
python -c "import numpy; print('numpy', numpy.__version__)"      # watch for ABI errors
python -c "import torch_scatter, torch_sparse; print('pyg ext ok')"   # if the repo uses them
python -c "import torch_geometric; print('pyg ok')"
python -c "import dgl; print('dgl', dgl.__version__)"            # if used
python -c "from rdkit import Chem; print('rdkit ok')"           # if used
```

Pass bar: no `undefined symbol`, no `numpy.dtype size changed` / NumPy-1.x ABI
message, no segfault, and `torch.cuda.is_available()` True when a GPU is expected.
Any such error → look it up in `troubleshooting.md`. For higher confidence, run the
repo's own test suite or demo script.
