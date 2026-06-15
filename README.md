# \# APEG v1.0 — AI / AI4Science Python Environment Guider

# 

# APEG is a Skill for reproducing, diagnosing, and repairing Python environments for AI and AI4Science research repositories.

# 

# APEG focuses on real-world research stacks involving:

# 

# \* PyTorch

# \* PyTorch Geometric (PyG)

# \* DGL

# \* RDKit

# \* CUDA

# \* PyTorch Lightning

# \* Legacy academic codebases

# 

# > Make broken research environments reproducible again.

# 

# \---

# 

# \## Why APEG exists

# 

# AI and AI4Science repositories frequently fail because of:

# 

# \* CUDA / PyTorch version mismatch

# \* PyG / DGL wheel incompatibility

# \* NumPy ABI breaks

# \* Over-pinned `requirements.txt`

# \* Legacy APIs from older repositories

# \* Cluster / workstation environment differences

# \* Regional package download constraints

# 

# APEG is not a simple installer.

# 

# It is a compatibility reasoning Skill designed to generate safe and reproducible environment setup plans.

# 

# \---

# 

# \## Core Workflow

# 

# ```mermaid

# flowchart LR

# A\[Probe Machine] --> B\[Audit Repository]

# B --> C\[Infer Constraints]

# C --> D\[Generate Install Plan]

# D --> E\[Install Safely]

# E --> F\[Verify Runtime]

# F --> G\[Collect Feedback]

# ```

# 

# APEG follows:

# 

# \*\*Probe → Analyze → Constrain → Plan → Install → Verify\*\*

# 

# \---

# 

# \## Installation

# 

# Please refer to:

# 

# \*\*\[docs/install-skill.md](docs/install-skill.md)\*\*

# 

# This document contains installation instructions for:

# 

# \* ChatGPT Skills

# \* Claude Code

# \* Codex

# \* Other agentic coding environments

# 

# \---

# 

# \## Community Feedback

# 

# APEG improves through real-world installation reports.

# 

# Users are encouraged to submit:

# 

# \* Success reports

# \* Partial-success reports

# \* Failure reports

# 

# via GitHub Issues.

# 

# Reported environments can be used to improve:

# 

# \* Known-good compatibility matrix

# \* Compatibility heuristics

# \* Legacy repair rules

# 

# \---

# 

# \## Version Policy

# 

# APEG v1.0 is the first stable release.

# 

# For the v1.0 series:

# 

# \* The workflow order is frozen.

# \* Existing compatibility matrix entries should not be removed without evidence.

# \* New heuristics, fixes, and evaluation cases may be added.

# \* APEG should remain non-destructive by default.

# 

# \---

# 

# \## Repository Structure

# 

# ```text

# APEG/

# ├── README.md

# ├── SKILL.md

# ├── docs/

# │   ├── install-skill.md

# │   ├── architecture.md

# │   ├── legacy-code-fixes.md

# │   └── ...

# ├── scripts/

# ├── evals/

# ├── community/

# └── .github/

# ```

# 

# \---

# 

# \## License

# 

# Licensed under the Apache License 2.0.

# 

# See `LICENSE` for details.

# 

