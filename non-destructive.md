# Non-Destructive Installation

The rule: getting this repo running must not move `torch`, `numpy`, `cuda`, or
other core packages that other work depends on. Aggressive substitution is fine —
but only fully unleashed in a *fresh* env. In an existing env, any substitution
that would touch a core package becomes "open a new env" instead.

## Check before installing into the current env

```bash
# See exactly what a command would change — without changing anything:
pip install <pkg> --dry-run 2>&1 | grep -iE "would install|would uninstall"
# or for conda:
conda install <pkg> --dry-run
```

Read the output:
- Only the target package + harmless small (weak) deps would change → safe, install here.
- It would move torch / numpy / cuda / another strong dep others rely on → STOP.
  Per the escalation ladder, open a fresh env instead.

## Opening a fresh env (the fallback, not the default)

When a conflict forces it: print the conflict report and the env you intend to
create, then proceed (report, don't block — the owner can offer a better plan, but
the work doesn't stall).

```bash
conda create -n repro_<repo> python=<X.Y> -y    # python from the Step-3 plan
conda activate repro_<repo>
# install packages with pip inside; bring rdkit / isolated gcc / cudatoolkit via conda
```

Notes:
- Prefer a clean env with only python pinned over `--clone base` — clone drags the
  whole (possibly huge) base in. Clone only when you specifically want base's contents.
- Name it after the repo (`repro_<repo>`) so it's obvious what it's for and easy to
  remove later.
- Never modify system-level CUDA or gcc. All isolation lives inside the conda env.

## Why "fit around existing numpy" matters

In a non-destructive install into an existing env, the numpy already present is a
fixed constraint. If the repo needs compiled packages built against a different
numpy ABI, you can't just swap numpy without risking other packages in that env —
that's exactly the kind of core-package move that should trigger a new env.
