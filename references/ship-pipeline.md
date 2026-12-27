# Ship pipeline

One-command quality gate for a `pixel-art/<asset>/` pack.

```bash
python -m afirepix ship <asset> [--no-build] [--no-privacy] [--ref PATH] [--regions PATH]
```

## Steps (in order)

1. **Build** — `PYTHONPATH=scripts python3 pixel-art/<asset>/build.py` (skip with `--no-build`).
2. **Critique** — `afirepix critique pixel-art/<asset>/out --strict` (frames from `*.afire-quality.json` when present).
3. **Validate** — atlas PNG + `.afire-atlas.json`.
4. **Parity** (optional) — if `--ref` or `pixel-art/<asset>/parity_regions.json` + default design ref exists.
5. **Tip parity** (optional) — if `pixel-art/<asset>/scarf_keys.json` exists (`scarf_tip_parity` logic).
6. **Privacy** — `./scripts/audit_privacy.sh` (disable with `--no-privacy`).

Exit non-zero on any failed step.

## Scaffold first

```bash
python -m afirepix scaffold my_hero --track jrpg|fighter|prop|tileset
```

Creates `pixel-art/my_hero/{PROMPT.md,build.py,README.md}` from `pixel-art/_templates/<track>/`.

## Extract / parity CLIs

```bash
python -m afirepix extract scarf --study pixel-art/_study/male_hero_ref --out scripts/afirepix/ref_male_hero_scarf.json
python -m afirepix parity pixel-art/male_hero/out \
  --ref pixel-art/_study/male_hero_ref/design/source_1x.png \
  --regions pixel-art/male_hero/parity_regions.json
```

See [validations.md](validations.md) for the full pre-ship checklist.
