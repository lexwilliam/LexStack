# LexStack

Personal collection of reusable AI agent skills following the [Agent Skills](https://agentskills.io) standard.

## Structure

```text
LexStack/
├── README.md
└── skills/
    └── <skill-name>/
        ├── SKILL.md        # Required: YAML frontmatter (name, description) + instructions
        ├── references/     # Optional: supporting docs loaded on demand
        └── scripts/        # Optional: helper scripts
```

## Installing Skills

Install skills from this repo using the Skills CLI:

```bash
npx skills add lexwilliam/LexStack
```

Or install a specific skill:

```bash
npx skills add lexwilliam/LexStack --skill <skill-name>
```

## Creating a New Skill

1. Create a folder under `skills/<skill-name>/`.
2. Add a `SKILL.md` file with YAML frontmatter:

```markdown
---
name: my-skill
description: Brief description of what this skill does and when an agent should use it.
---

# My Skill

Step-by-step instructions for the agent.
```

3. Commit and push to `main`.
