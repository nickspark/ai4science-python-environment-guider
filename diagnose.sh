#!/usr/bin/env bash
# Step 1 of ai4sci-env-setup: probe the machine BEFORE installing anything.
# Everything here is fact-gathering. No installs, no changes.
set -uo pipefail

line() { printf '%s\n' "------------------------------------------------------------"; }
hdr()  { line; printf '## %s\n' "$1"; line; }

hdr "GPU & DRIVER (the CUDA ceiling)"
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader 2>/dev/null \
    || nvidia-smi
  # The "CUDA Version" shown by nvidia-smi is the MAX cuda the driver supports.
  # Drivers are backward compatible: a cu118 wheel runs on a cu121-capable driver.
  smi_cuda=$(nvidia-smi 2>/dev/null | grep -oiE "CUDA Version: [0-9.]+" | grep -oE "[0-9.]+" | head -1)
  echo "Driver supports CUDA up to: ${smi_cuda:-unknown}  (this is a CEILING, not what you must install)"
else
  echo "nvidia-smi not found — no NVIDIA GPU visible, or driver not installed. Plan for a CPU build."
fi
echo

hdr "SYSTEM CUDA TOOLKIT (only needed if compiling from source)"
if command -v nvcc >/dev/null 2>&1; then
  nvcc --version | grep -iE "release|cuda"
else
  echo "nvcc not found. Fine for installing prebuilt wheels — torch wheels bundle their own runtime."
  echo "Only matters if a package must be compiled; then prefer an isolated conda nvcc."
fi
echo

hdr "GCC / C++ TOOLCHAIN (only needed if compiling from source)"
if command -v gcc >/dev/null 2>&1; then
  gcc --version | head -1
  echo "Note: C++17 packages (e.g. building rdkit) need gcc >= 8.3. Do NOT change system gcc;"
  echo "if compilation is required, install an isolated 'gxx_linux-64' inside the conda env."
else
  echo "gcc not found."
fi
echo

hdr "CONDA / MAMBA"
if command -v mamba >/dev/null 2>&1; then
  echo "mamba available — prefer it over conda for faster solves."
elif command -v conda >/dev/null 2>&1; then
  echo "conda available."
else
  echo "Neither conda nor mamba found. New isolated envs assume conda — flag this to the user."
fi
echo

hdr "EXISTING ENVS & THEIR CORE PACKAGES (the non-destructive constraints)"
echo "Whatever torch/numpy is already here is a CONSTRAINT: a non-destructive install"
echo "must fit around it, not move it. If a needed substitution would move these, the"
echo "escalation ladder says open a fresh env instead."
echo
if command -v conda >/dev/null 2>&1; then
  conda env list 2>/dev/null
  echo
  echo "Core packages in the ACTIVE interpreter:"
fi
python - <<'PY' 2>/dev/null || echo "  (no python on PATH in this shell)"
import importlib
for mod in ("torch", "numpy", "scipy", "torch_geometric", "rdkit", "pytorch_lightning", "lightning", "dgl"):
    try:
        m = importlib.import_module(mod)
        v = getattr(m, "__version__", "?")
        extra = ""
        if mod == "torch":
            try:
                extra = f"  (built for CUDA {m.version.cuda}, cuda_available={m.cuda.is_available()})"
            except Exception:
                pass
        print(f"  {mod:18s} {v}{extra}")
    except Exception:
        print(f"  {mod:18s} not installed")
PY
echo
line
echo "PROBE COMPLETE. Feed these facts into Step 2 (read code constraints) and"
echo "Step 3 (intersect → known-good combo for the CUDA ceiling above)."
line
