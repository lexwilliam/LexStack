# LexStack

Personal collection of reusable AI agent skills following the [Agent Skills](https://agentskills.io) standard.

## Available Skills

| Skill | Description |
|---|---|
| [`design-atlas`](skills/design-atlas/SKILL.md) | Multi-repo, multi-platform (Web, iOS, Android, React Native, Flutter, Desktop) Design System documentation, full-page visual QA, shared-component consistency & drift auditor, `$impeccable` review integration, and self-contained interactive HTML Flow Map + Screenshot Atlas generator. |
| [`unboring`](skills/unboring/SKILL.md) | Break out of generic first-prompt AI UI templates and invent unforgettable, tactile, physical-world signature moments, interactive toys, and playful micro-physics (thermal receipt slots that rip if yanked, gyro-foil boarding passes snipped by articulated SVG scissors, wax seals, developing Polaroids, split-flap boards) across React Native, Web, SwiftUI, Compose, and Flutter. |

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

Install all skills from this repo globally using the Skills CLI:

```bash
npx skills add lexwilliam/LexStack -g
```

Or install a specific skill globally:

```bash
npx skills add lexwilliam/LexStack --skill design-atlas -g
npx skills add lexwilliam/LexStack --skill unboring -g
```

Update installed skills after pulling new changes:

```bash
npx skills update -g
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
