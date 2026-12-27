# Art generation prompt: ember_courier

Original **64×64 JRPG Q** courier hero for Afire — not a port of third-party IP.

---

## Source

- No external sheet. Motion language borrowed from in-repo Q locomotion
  (idle breath, walk 8f, run 6f + lean) — same phase structure as `ref_youth`.
- Originality: **New character** — ember quiff hair, slate courier coat, teal iris, leather belt read.

---

## Style

- Canvas: **64×64**, side view **+X**
- Palette budget: **≤22** opaque RGB; light from **upper-left**
- Outline: selective hull via `finish_production_humanoid`, ink `#141820`
- Quality: `SKILL.md` + `afirepix ship ember_courier`

---

## Character knobs (`build.py` mapping)

| Category | Prompt value | `build.py` |
|----------|--------------|------------|
| Track | JRPG Q | `JrpgHeroKnobs` |
| Hair style | quiff + light fringe | `HEAD_LOOK.hair_style="quiff"`, `fringe_over_eye=True` |
| Hair color | ember / copper | `PALETTE.hair = ramp("#6a2810", 5)` |
| Eye style | vertical strip | `eye_style="vertical"` |
| Eye colors | teal iris | `EyeColors(iris="#2a9a8a", …)` |
| Face extras | clean brow (no band — bandana read too large at 1×) | `forehead="none"`, `beard=False` |
| Clothes style | long coat | `KNOBS.outfit="long_coat"` |
| Clothes colors | slate coat, warm shirt trim, brown pants | `shirt` / `trim` / `pants` |
| Shoe style | Q boot | `shoe="q_boot"` |
| Shoe color | dark leather | `boot` ramp |
| Weapon | unarmed courier | `weapon="none"` |
| Animations | idle / walk / run | `AnimationPlan` below |

---

## Original character brief

- **Silhouette:** Compact Q runner; tall ember quiff; coat hem reads as a short cape block.
- **Face:** Youth skin; **no mouth**; teal vertical eye; ember quiff reads as the silhouette cue.
- **Outfit:** Slate-blue long coat over warm sand shirt (trim); brown pants; stub boots.
- **Weapon:** None — clenched sleeve fists for v1.

---

## Clips

| Clip | Frames | FPS | Loop | Motion notes |
|------|--------|-----|------|----------------|
| idle | 4 | 4 | yes | ±1 px breath; hand sway |
| walk | 8 | 10 | yes | Opposing feet on `FOOT_Y` |
| run | 6 | 14 | yes | Lean +2; squash; larger stride |

---

## Rig

- Skeleton: `Q64` (`FOOT_Y`, `KNEE_Y`)
- `finalize()` → `rig.apply_shift` before draw
- Layer order: shadow → back leg → back arm → torso → chest bridge → front leg → head → front arm → outline

---

## Export

```bash
python -m afirepix ship ember_courier
```

Outputs: `out/preview_idle.png` (8×), `preview_sheet.png`, `ember_courier.png` + Afire atlas JSON, GIF.
