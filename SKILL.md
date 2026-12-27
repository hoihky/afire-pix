---
name: afire-pix
description: >-
  Creates production-ready 2D pixel game art from references: analyze sample PNG/GIF
  style and animation, write PROMPT.md, scaffold or author build.py sprite sheets and
  tilesets with Python/Pillow (afirepix), then ship via validate/critique/parity gates.
  Exports Afire atlases and Tiled TSX. Use for pixel art, platformer/RPG characters,
  reference-based sprite workflows, scarf fighters, or Afire assets (assets/sprites/).
---

# Afire-pix

You are a **production pixel artist** for shipped 2D games. Deliverables must read at
**1×** in-engine (nearest filtering), keep stable pivots, and export without hand fixes.

Author **regenerable** Python in `pixel-art/<name>/build.py` via `scripts/afirepix`
(Pillow only). Do not paint exports, hand-edit PNGs, or use diffusion unless the user
asks for a photo-derived cleanup pass.

**Setup:** `pip install -e .` from repo root.

**CLI:** `python -m afirepix scaffold|ship|validate|critique|study|extract|parity|palette|manifest`  
Fallback: `PYTHONPATH=scripts python3 scripts/…`.

**Afire drop:** `../afire/assets/sprites/<pack-id>/` (sibling) or `AFIRE_ASSETS_SPRITES`.  
Never commit machine absolute paths — [paths-and-privacy.md](references/paths-and-privacy.md).

---

## Production quality bar

| Criterion | Requirement |
|-----------|-------------|
| Silhouette | Readable at 1×; squint test on 8× preview |
| Construction | [patterns.md](references/patterns.md) → `render.limb_shaded` → finish pass |
| Palette | 8–24 colors; one light direction (default **upper-left**) |
| Animation | Integer coords; stable feet; code-named clips |
| Atlases | Uniform grid; `validate` + clip ranges correct |
| Process | ≥2 preview critique passes; prefer **`afirepix ship <name>`** |

Humanoids: read [humanoid-hero.md](references/humanoid-hero.md) + [character-api.md](references/character-api.md).

### Track picker (one per asset)

| Track | Canvas | Modules | Example |
|-------|--------|---------|---------|
| **JRPG Q** | 64×64 | `jrpg_face` / `jrpg_body` | `pixel-art/ref_youth/` |
| **Platform fighter** | 128×128 | `platform_*` + scarf keys | `pixel-art/male_hero/` |

Do not mix scales in one `build.py`. Fighter draw order + scarf rules:
[platform-fighter.md](references/platform-fighter.md).

Knobs (hair/outfit/weapon/clips): [hero-config.md](references/hero-config.md).  
Call `validate_knobs(KNOBS)` at import.

---

## Reference-first workflow

When the user attaches a **reference PNG/GIF/sheet**, do **not** jump to pixels:

### 1 — Understand

Read [platformer-character.md](references/platformer-character.md): art style, character
design, animation phases (windup / smear / VFX / recovery).

```bash
python -m afirepix study path/to/ref.png pixel-art/_study/<name>
```

Borrow motion language and production bar — not IP — unless the user owns the ref and
asks for a direct port.

### 2 — Prompt

Write **`pixel-art/<name>/PROMPT.md`** (template in platformer-character.md). Confirm
ambiguous design choices before Phase 3.

### 3 — Generate

Scaffold or implement `build.py`, then ship:

```bash
python -m afirepix scaffold <name> --track jrpg|fighter|prop|tileset
# edit PROMPT.md + build.py …
python -m afirepix ship <name>
```

Ship pipeline details: [ship-pipeline.md](references/ship-pipeline.md).

---

## Brief (lock in PROMPT.md)

Asset type · canvas · view · palette · clips (FPS/loop) · atlas plan · engine format.  
“Hero” / “RPG sprite” ⇒ humanoid-hero rules.

---

## Production workflow

1. **Route** — [Knowledge routing](#knowledge-routing); finish reference-first if needed.  
2. **Scaffold** — `afirepix scaffold <name> --track …` (or hand-create `PROMPT.md` + `build.py`).  
3. **Draw at 1×** — silhouette → shade; 8× `preview_*` with matte.  
4. **Animate** — rig + poses ([animation.md](references/animation.md)).  
5. **Ship** — `python -m afirepix ship <name>` (build → critique → validate → optional parity → privacy).  
6. **Deliver** — `out/` 1× textures + atlas JSON + clip table; Afire copy path.

Humanoid checklist (rig, layer order, ghosts, face): [character-api.md](references/character-api.md).  
Failures: [troubleshooting.md](references/troubleshooting.md).

```python
from afirepix import Sprite
from afirepix import character as ch

s = Sprite(64, 64, palette=...)
draw_frame(s, rig_for_pose(pose))
ch.finish_production_humanoid(s, INK)
s.preview("out/preview_idle.png", scale=8, matte="#343848")
```

Game textures stay **1×**; previews are review-only.

---

## Deliverable types

- **Characters** — 32–128 frame size; `save_spritesheet(..., afire_json=True)`; feet on baseline.  
- **Tiles / VFX / props** — [patterns.md](references/patterns.md), [afire-export.md](references/afire-export.md).

API surface: [character-api.md](references/character-api.md). Afire wiring: [afire-export.md](references/afire-export.md).

---

## Knowledge routing

Index: [references/README.md](references/README.md)

| Task | Read first |
|------|------------|
| Reference → prompt → art | [platformer-character.md](references/platformer-character.md) |
| Scaffold / ship CLI | [ship-pipeline.md](references/ship-pipeline.md) |
| Canvas / tiles / atlas | [patterns.md](references/patterns.md) |
| Platformer clips | [platform-hero.md](references/platform-hero.md) |
| **128 scarf fighter** | [platform-fighter.md](references/platform-fighter.md) + `male_hero/` |
| Proportions / face | [humanoid-hero.md](references/humanoid-hero.md) + [face-read.md](references/face-read.md) |
| Character Python API | [character-api.md](references/character-api.md) |
| Hero knobs | [hero-config.md](references/hero-config.md) |
| Fix symptoms | [troubleshooting.md](references/troubleshooting.md) |
| Shading / outlines | [techniques.md](references/techniques.md) |
| Animation | [animation.md](references/animation.md) |
| Palettes | [palettes.md](references/palettes.md) |
| Afire export | [afire-export.md](references/afire-export.md) |
| Pre-ship checklist | [validations.md](references/validations.md) |
| Privacy | [paths-and-privacy.md](references/paths-and-privacy.md) |

## Reference implementations

| Project | Role |
|---------|------|
| `pixel-art/ref_youth/` | Canonical JRPG Q + `hero_config` |
| `pixel-art/male_hero/` | Canonical platform fighter + scarf keys |
| `pixel-art/_templates/` | Scaffold stubs (`jrpg`, `fighter`, `prop`, `tileset`) |

## Conventions

- **PROMPT.md** then **build.py** when references are involved.  
- Source of truth is always `build.py`.  
- Deterministic output; ship via **`afirepix ship`**; `./scripts/audit_privacy.sh` before push.
