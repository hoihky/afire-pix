# {{NAME}} — platform fighter (128×128)

Scaffold for the **platform fighter** track. See `references/platform-fighter.md`.

## Style

- Canvas: **128×128**, side **+X**
- Outfit / weapon knobs via `PlatformHeroKnobs`
- Scarf: front stamps optional; **back tail procedural** (`draw_scarf_mass`)
- Draw order: back scarf **before** `face_front`

## Build & ship

```bash
PYTHONPATH=scripts python3 pixel-art/{{NAME}}/build.py
python -m afirepix ship {{NAME}}
```

Use `pixel-art/male_hero/` as the production reference when matching strips.
