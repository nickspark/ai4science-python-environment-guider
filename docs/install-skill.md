# Installing APEG v1.0 as a Skill

APEG is installed by placing this folder where your coding agent expects skills.

## Claude Code

Project-local install:

```bash
mkdir -p .claude/skills/apeg
cp -R APEG_v1.0/* .claude/skills/apeg/
```

Expected result:

```text
.claude/skills/apeg/SKILL.md
.claude/skills/apeg/README.md
.claude/skills/apeg/docs/
.claude/skills/apeg/scripts/
```

Then ask Claude Code:

```text
Use APEG to diagnose this repository and create a safe environment plan.
```

## Codex / OpenAI Agent Skills

Local skill bundle layout:

```bash
mkdir -p skills/apeg
cp -R APEG_v1.0/* skills/apeg/
```

Expected result:

```text
skills/apeg/SKILL.md
skills/apeg/README.md
skills/apeg/docs/
skills/apeg/scripts/
```

Optional project instruction in `AGENTS.md`:

```md
Use the APEG skill in `skills/apeg/` before installing dependencies for AI / AI4Science repositories.
Always diagnose Python, CUDA, Torch, and repository constraints first.
```

## Minimal install check

```bash
test -f .claude/skills/apeg/SKILL.md || test -f skills/apeg/SKILL.md
```

If this command succeeds, the skill files are in place.
