#!/usr/bin/env bash
# Step 4 of ai4sci-env-setup: verify the install actually WORKS.
# pip reporting "success" does NOT mean a compiled extension imports.
set -uo pipefail

echo "Verifying imports (a clean pip install can still fail at import time)..."
python - <<'PY'
import importlib, sys

CORE = ["torch", "numpy", "scipy"]
EXT  = ["torch_scatter", "torch_sparse", "torch_cluster", "torch_spline_conv", "pyg_lib"]
HIGH = ["torch_geometric", "dgl", "rdkit", "pytorch_lightning", "lightning"]

def check(mod):
    try:
        m = importlib.import_module(mod)
        return True, getattr(m, "__version__", "?")
    except Exception as e:
        # The exact wording matters for troubleshooting; surface it verbatim.
        return False, f"{type(e).__name__}: {e}"

fail = 0
for group, mods in (("core", CORE), ("pyg/dgl C++ extensions", EXT), ("high-level", HIGH)):
    print(f"\n[{group}]")
    for mod in mods:
        ok, info = check(mod)
        if mod in ("pyg_lib","dgl","pytorch_lightning","lightning","torch_spline_conv") and not ok and "No module" in str(info):
            print(f"  - {mod:18s} not installed (skip if the repo doesn't use it)")
            continue
        mark = "ok " if ok else "FAIL"
        print(f"  {mark} {mod:18s} {info}")
        if not ok and "No module" not in str(info):
            fail += 1  # an import that errors with undefined-symbol/ABI/segfault is a real failure

print("\n[cuda]")
try:
    import torch
    avail = torch.cuda.is_available()
    print(f"  torch.cuda.is_available() = {avail}  (built for CUDA {torch.version.cuda})")
    if not avail:
        print("  WARNING: GPU expected but CUDA not available -> likely a CPU-only torch wheel.")
except Exception as e:
    print(f"  torch not importable: {e}")

if fail:
    print(f"\n{fail} extension(s) failed with a real (non-missing) error.")
    print("Look up the exact message in references/troubleshooting.md — usually a")
    print("torch/cuda four-tuple mismatch or a NumPy 2.0 ABI break.")
    sys.exit(1)
print("\nVerification passed. For higher confidence, run the repo's own test or demo.")
PY
