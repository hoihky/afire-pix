# Art generation prompt: {{NAME}}

Canonical **64×64 JRPG Q** pack scaffold — fill in design before shipping.

---

## Style

- Canvas: **64×64**, side view **+X**
- Palette budget: **≤24** opaque RGB; light from **upper-left**
- Outline: selective / `finish_production_humanoid`
- Track: `JrpgHeroKnobs` + `JrpgHeadLook`

---

## Character knobs

| Category | Value |
|----------|-------|
| Hair | style + ramp |
| Eye | vertical / hero |
| Outfit | tunic / coat |
| Shoe | q_boot |
| Weapon | none / … |
| Clips | idle / walk / run (extend as needed) |

---

## Build & ship

```bash
PYTHONPATH=scripts python3 pixel-art/{{NAME}}/build.py
python -m afirepix ship {{NAME}}
```
