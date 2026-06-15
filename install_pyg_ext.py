#!/usr/bin/env python3
"""
install_pyg_ext.py — resolve the install command for the CUDA-extension packages
that share a dedicated prebuilt-wheel index: the PyG five-pack
(torch-scatter / torch-sparse / torch-cluster / torch-spline-conv / pyg-lib)
and DGL.

These are the highest-frequency "pip says ok but import segfaults" packages.
Success is governed entirely by the four-tuple: torch major.minor + CUDA + python + platform.
This script does the mechanical lookup + URL assembly so the agent doesn't hand-build
the index URL (and get the version wrong).

It does NOT install. It prints the exact command(s) and flags likely problems.

Usage:
    python install_pyg_ext.py --auto                 # read torch/cuda from current env
    python install_pyg_ext.py --torch 2.1.0 --cuda cu118 --target pyg
    python install_pyg_ext.py --torch 2.4.0 --cuda cu121 --target dgl
"""
import argparse, re, sys

# torch minor -> CUDA tags that have PyG-extension wheels at data.pyg.org.
# Source of truth is the live index page; this is a fast-path sanity table, not exhaustive.
PYG_WHEEL_TABLE = {
    "2.4": ["cpu", "cu118", "cu121", "cu124"],
    "2.3": ["cpu", "cu118", "cu121"],
    "2.2": ["cpu", "cu118", "cu121"],
    "2.1": ["cpu", "cu118", "cu121"],
    "2.0": ["cpu", "cu117", "cu118"],
    "1.13": ["cpu", "cu116", "cu117"],
    "1.12": ["cpu", "cu102", "cu113", "cu116"],
}

def detect_env():
    try:
        import torch
        ver = torch.__version__.split("+")[0]
        cuda = torch.version.cuda
        tag = "cpu" if cuda is None else "cu" + cuda.replace(".", "")
        return ver, tag
    except Exception as e:
        sys.exit(f"Could not import torch to auto-detect ({e}). Pass --torch and --cuda explicitly.")

def minor(ver):
    m = re.match(r"(\d+)\.(\d+)", ver)
    return f"{m.group(1)}.{m.group(2)}" if m else ver

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true", help="detect torch+cuda from current env")
    ap.add_argument("--torch", help="torch version, e.g. 2.1.0")
    ap.add_argument("--cuda", help="cuda tag, e.g. cu118 / cpu")
    ap.add_argument("--target", choices=["pyg", "dgl"], default="pyg")
    ap.add_argument("--py", default=f"{sys.version_info.major}.{sys.version_info.minor}")
    args = ap.parse_args()

    if args.auto or not (args.torch and args.cuda):
        tver, tag = detect_env()
        args.torch = args.torch or tver
        args.cuda = args.cuda or tag

    mv = minor(args.torch)
    print(f"# torch={args.torch} (minor {mv})  cuda={args.cuda}  python={args.py}  target={args.target}")
    print()

    if args.target == "pyg":
        print("# STEP 0: does the code actually import these? If it never imports torch_scatter/")
        print("#   torch_sparse/etc, PyG 2.3+ runs basic GNNs WITHOUT them. Then just:")
        print("#     pip install torch_geometric")
        print("#   and skip everything below.")
        print()
        supported = PYG_WHEEL_TABLE.get(mv)
        if supported is None:
            print(f"# WARNING: torch {mv} not in the fast-path table. Wheels may not exist yet")
            print(f"#   (torch too new is the #1 cause of 'Failed building wheel'). Verify the live page,")
            print(f"#   and per the aggressive-but-safe rule, consider dropping to the nearest torch")
            print(f"#   with a full wheel set (e.g. 2.1 or 2.4) — usually smoother than compiling.")
        elif args.cuda not in supported:
            print(f"# WARNING: {args.cuda} not listed for torch {mv}. Available: {', '.join(supported)}")
            print(f"#   Re-pick CUDA within the driver ceiling, or change the torch anchor.")
        else:
            print(f"# OK: torch {mv} + {args.cuda} has prebuilt wheels.")
        url = f"https://data.pyg.org/whl/torch-{args.torch}+{args.cuda}.html"
        print()
        print("# China note: data.pyg.org can be slow but usually connects. If it stalls, open the")
        print("#   page in a browser, grab the matching cp{py}/{cuda} .whl direct links, wget, then")
        print("#   pip install ./<file>.whl. (Old PyG 1.x used pytorch-geometric.com/whl/ instead.)")
        print()
        print("pip install pyg_lib torch_scatter torch_sparse torch_cluster torch_spline_conv \\")
        print(f"    -f {url}")
        print("pip install torch_geometric   # main package is pure-python")
    else:
        # DGL: same failure shape, different dedicated index.
        t = mv  # dgl index is keyed by torch minor
        url = f"https://data.dgl.ai/wheels/torch-{t}/{args.cuda}/repo.html"
        print("# DGL has its own prebuilt index. Do NOT use a bare `pip install dgl`")
        print("#   (often grabs a non-CUDA or mismatched build).")
        print()
        print(f"pip install dgl -f {url}")

    print()
    print("# AFTER INSTALL: force-import verify (pip success != it imports):")
    if args.target == "pyg":
        print("python -c \"import torch_scatter, torch_sparse; print('pyg ext ok')\"")
    else:
        print("python -c \"import dgl; print('dgl', dgl.__version__)\"")
    print("# undefined symbol / segfault / 'compiled with different CUDA' => four-tuple mismatch.")
    print("#   See references/troubleshooting.md.")

if __name__ == "__main__":
    main()
