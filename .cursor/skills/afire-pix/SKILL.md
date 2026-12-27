---
name: afire-pix
description: >-
  Production 2D pixel game art with the afire-pix toolkit: reference study, PROMPT.md,
  scaffold/build.py sprites and tilesets, Afire atlases, critique/validate/parity ship
  gates. Use when creating pixel art, platformer or JRPG characters, scarf fighters,
  tilesets, or Afire sprite packs in this repository.
---

# afire-pix (project skill)

Work inside the **afire-pix repository** (this workspace). The full production skill,
routing table, and quality bar live at the repo root:

→ **[SKILL.md](../../../SKILL.md)** (read this first)

## Quick commands

```bash
pip install -e .
python -m afirepix scaffold <name> --track jrpg|fighter|prop|tileset
python -m afirepix ship <name>
./scripts/audit_privacy.sh
```

## Docs

| Doc | Path |
|-----|------|
| Ship pipeline | [references/ship-pipeline.md](../../../references/ship-pipeline.md) |
| Knowledge index | [references/README.md](../../../references/README.md) |
| Privacy / install | [references/paths-and-privacy.md](../../../references/paths-and-privacy.md) |
| Fighter track | [references/platform-fighter.md](../../../references/platform-fighter.md) |

Do not embed machine-specific absolute paths in commits. Resolve the repo via
`Path(__file__)` or the current workspace root only.
