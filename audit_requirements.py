#!/usr/bin/env python3
"""
audit_requirements.py — Step 2 helper. Parse a repo's dependency files and
CLASSIFY each requirement so the agent can plan substitutions. Report only;
installs nothing.

Why this exists: a requirements.txt is usually an over-pinned `pip freeze` from
the author's old machine. Blindly installing it fails or drags in ancient packages.
This separates the few real constraints from the noise, flags renamed/moved/dead
packages, and applies the numpy<2 ABI guardrail.

Usage:
    python audit_requirements.py <path-to-repo>
"""
import os, re, sys, glob

# Packages whose install genuinely entangles CUDA / a compiler / the binary ABI.
# These are the "strong dependencies" — they drive the version graph.
STRONG = {
    "torch", "torchvision", "torchaudio",
    "torch-scatter", "torch_scatter", "torch-sparse", "torch_sparse",
    "torch-cluster", "torch_cluster", "torch-spline-conv", "torch_spline_conv",
    "pyg-lib", "pyg_lib", "torch-geometric", "torch_geometric",
    "dgl", "rdkit", "numpy",
}

# Renamed / moved / deprecated distributions seen in old AI4Sci requirements.
RENAMED = {
    "sklearn": "scikit-learn (the 'sklearn' shim is deprecated)",
    "rdkit-pypi": "rdkit (rdkit-pypi is abandoned, only covers <=py3.9)",
    "pytorch-lightning": "still valid, BUT code may `import lightning` instead — check the import name matches the installed distribution; the project was renamed/split into `lightning`",
    "torch-geometric": "fine, but its extensions install from data.pyg.org, not PyPI",
}

def norm(name):
    return name.lower().replace("_", "-").strip()

def parse_line(line):
    line = line.split("#", 1)[0].strip()
    if not line:
        return None
    if line.startswith("-") and not line.startswith("-e"):  # pip flags like --extra-index-url
        return ("flag", line, None, None)
    if line.startswith("-e") or line.startswith("git+") or "git+" in line:
        return ("vcs", line, None, None)
    m = re.match(r"^([A-Za-z0-9_.\-]+)\s*(==|>=|<=|~=|>|<)?\s*([0-9A-Za-z.\-*]+)?", line)
    if not m:
        return ("other", line, None, None)
    return ("pkg", norm(m.group(1)), m.group(2), m.group(3))

def find_dep_files(repo):
    files = []
    for pat in ("requirements*.txt", "environment*.yml", "environment*.yaml",
                "setup.py", "setup.cfg", "pyproject.toml"):
        files += glob.glob(os.path.join(repo, pat))
        files += glob.glob(os.path.join(repo, "**", pat), recursive=True)
    return sorted(set(files))

def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python audit_requirements.py <path-to-repo>")
    repo = sys.argv[1]
    files = find_dep_files(repo)
    if not files:
        print("No dependency files found. This repo may rely on README prose only —")
        print("reconstruct the stack from imports and commit era (see SKILL.md Step 2).")
        return

    print(f"# Dependency files found:")
    for f in files:
        print(f"#   {os.path.relpath(f, repo)}")
    print()

    strong, noise, renamed, vcs, flags, numpy_pin = [], [], [], [], [], None

    for f in files:
        if not f.endswith((".txt",)):  # only line-parse plain requirements; yml/toml flagged for manual read
            print(f"# NOTE: read {os.path.relpath(f,repo)} manually (yml/toml/py — not line-parsed here)")
            continue
        with open(f, errors="ignore") as fh:
            for raw in fh:
                p = parse_line(raw)
                if not p:
                    continue
                kind = p[0]
                if kind == "vcs":
                    vcs.append(p[1])
                elif kind == "flag":
                    flags.append(p[1])
                elif kind == "pkg":
                    name, op, ver = p[1], p[2], p[3]
                    if name in RENAMED:
                        renamed.append((name, op, ver))
                    if name == "numpy":
                        numpy_pin = (op, ver) if op else None  # bare "numpy" = unpinned
                    is_strong = name in {norm(s) for s in STRONG}
                    is_renamed = name in RENAMED
                    if is_strong:
                        strong.append((name, op, ver))
                    # A package is classified once: renamed/strong take priority over noise.
                    if not is_strong and not is_renamed:
                        noise.append((name, op, ver))

    def fmt(items):
        return [f"{n}{o or ''}{v or ''}" for n, o, v in items]

    print("## STRONG dependencies (drive the version graph — resolve these first)")
    print("   These entangle CUDA/compiler/ABI. Anchor on torch, then fit the rest.")
    for s in fmt(strong) or ["(none found)"]:
        print(f"   - {s}")
    print()

    print("## NumPy ABI guardrail")
    if numpy_pin is None:
        print("   numpy is UNPINNED. Aggressive installs will pull numpy 2.x, which breaks any")
        print("   package compiled against numpy 1.x (ImportError / 'numpy.dtype size changed').")
        print("   RULE: if the chosen torch <= 2.1, pin `numpy<2`. Only allow numpy 2.x when the")
        print("   whole stack (torch>=2.2 and all compiled deps) is known numpy-2 ready.")
    else:
        print(f"   numpy pinned as {numpy_pin[0] or ''}{numpy_pin[1] or ''} — keep if it respects the rule above.")
    print()

    print("## RENAMED / MOVED / DEPRECATED (fix the name before installing)")
    for n, o, v in renamed or []:
        print(f"   - {n}{o or ''}{v or ''}  ->  {RENAMED[n]}")
    if not renamed:
        print("   (none detected)")
    print()

    print("## VCS / git dependencies (may be unreachable or pin a dead commit)")
    for x in vcs or ["(none)"]:
        print(f"   - {x}")
    print()

    print("## NOISE pins (likely transitive freeze — safe to relax/drop unless they conflict)")
    print("   Don't fight these. Let the resolver pick them around the strong deps.")
    for x in (fmt(noise)[:40] or ["(none)"]):
        print(f"   - {x}")
    if len(noise) > 40:
        print(f"   ... and {len(noise)-40} more")
    print()

    print("## Index/source flags present in the files")
    for x in flags or ["(none)"]:
        print(f"   - {x}")
    print()
    print("# REMINDER: also grep the code for hidden steps not in requirements:")
    print("#   `pip install -e .`, compiled kernels in setup.py/build scripts, weight/data downloads.")
    print("# Default mode is report-only: present the plan, let the owner weigh in, then proceed.")

if __name__ == "__main__":
    main()
