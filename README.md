# APEG — AI / AI4Science Python Environment Guider

APEG is a Skill for reproducing, diagnosing, and repairing Python environments for AI and AI4Science research repositories.

APEG focuses on real-world research stacks involving:

- PyTorch
- PyTorch Geometric (PyG)
- DGL
- RDKit
- CUDA
- PyTorch Lightning
- Legacy academic codebases

> Make broken research environments reproducible again.

---

## Why APEG Exists

AI and AI4Science repositories frequently fail because of:

- CUDA / PyTorch version mismatch
- PyG / DGL wheel incompatibility
- NumPy ABI breaks
- Over-pinned `requirements.txt`
- Legacy APIs from older repositories
- Cluster / workstation environment differences
- Regional package download constraints

APEG is not a simple installer.

It is a compatibility reasoning Skill designed to generate safe and reproducible environment setup plans.

---

## Core Workflow

```mermaid
flowchart LR
A[Probe Machine] --> B[Audit Repository]
B --> C[Infer Constraints]
C --> D[Generate Install Plan]
D --> E[Install Safely]
E --> F[Verify Runtime]
F --> G[Collect Feedback]
```

APEG follows:

**Probe → Analyze → Constrain → Plan → Install → Verify**

---

## Installation

Please refer to:

**docs/install-skill.md**

This document contains installation instructions for:

- ChatGPT Skills
- Claude Code
- Codex
- Other agentic coding environments

---

## Key Features

### Environment Diagnostics

Automatically inspect:

- Python version
- CUDA version
- GPU availability
- OS information
- Existing package ecosystem

### Dependency Reasoning

Analyze:

- requirements.txt
- pyproject.toml
- setup.py
- environment.yml

Identify:

- incompatible pins
- unsafe upgrades
- wheel availability constraints

### Compatibility Matrix

APEG maintains a known-good compatibility matrix for common AI and AI4Science stacks.

### Legacy Repository Support

Special handling for research repositories from 2019–2022.

---

## Community Feedback

Users are encouraged to submit:

- Success reports
- Partial-success reports
- Failure reports

via GitHub Issues.

---

## Version Policy

APEG v1.0 is the first stable release.

---

## Repository Structure

```text
APEG/
├── README.md
├── SKILL.md
├── docs/
├── scripts/
├── evals/
├── community/
└── .github/
```

---

## License

Licensed under the Apache License 2.0.
