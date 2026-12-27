# Troubleshooting (fix in `build.py`, not PNG edits)

Common production failures and the script-side fix. Agents: never hand-paint exported
atlases — change the generator and re-run.

| Symptom | Likely cause | Fix |
|---------|----------------|-----|
| Muddy silhouette | No outside outline | `ch.finish_outside_outline(ink)` or `finish_production_humanoid` after body |
| Attack swings upward | Baton angles all **positive** (tip below hand only) | Windup **deg < -38**; strike sweeps **-105° → +62°** (top→down) |
| Hair / eye muddy | Bangs cover sclera | [face-read.md](face-read.md) + `profile_head_facing_right(..., iris_shadow=EYE_DEEP, lash=hair[0], cute=True)` |
| Face covered on windup | Weapon always on top | `weapon_raised_behind_head` + split draw |
| “Stick” legs | `line()` or radius 1 | `ch.limb` / `platformer_leg` with radius ≥ 3 front shin |
| Invisible outline in previews | Transparent PNG on black | `preview(..., matte="#343848")` |
| Duplicated capsule math | Local `fill_capsule` | `Sprite.capsule` / `ch.limb` / `render.limb_shaded` |
| Atlas OK but art weak | Only `validate` run | Also `critique` on frames 0 + attack windup |
| Outline not visible in checks | No ink in sidecar | `write_quality_sidecar` in `build.py` |
| Scarf = isolated magenta dots | Back layer used sparse stamps under gi | Front knot = stamps; **back tail = procedural** `draw_scarf_mass` ([platform-fighter.md](platform-fighter.md)) |
| Scarf floats above head | Design∪strip merge kept disconnected islands | Prune stamps connected to neck knot; strip-only for tip parity |
| Iris missing / overpainted | Back scarf drawn after `face_front` | Draw back scarf **before** face ([platform-fighter.md](platform-fighter.md) draw order) |
| Home path / secret in repo | Absolute `/Users/...` or chat UUID filenames | Relative `Path(__file__)` only; `./scripts/audit_privacy.sh` |

## Quality sidecar

Every humanoid `build.py` should emit a quality sidecar when exporting atlases:

```python
from afirepix.quality import build_quality_meta, write_quality_sidecar

write_quality_sidecar(OUT, "platform_hero", build_quality_meta(
    outline_ink=INK, foot_y=FOOT_Y, critique_frames=[0, atk_i + 4, atk_i + 8],
))
```

`critique` / `afirepix ship` read the sidecar and warn on **`weak_outline`** if hull ink is low.
