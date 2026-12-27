# Paths and privacy

**Production standard:** Shippable repos contain no machine paths, secrets, or hand-edited exports.
Run `./scripts/audit_privacy.sh` before every push; run `validate` on every atlas pack.

## Rules for this repo

1. **No machine-specific absolute paths** in Python, config, docs, or JSON metadata  
   (e.g. no `/Users/...`, `/home/...`, real usernames).
2. **Build scripts** resolve the repo via `Path(__file__).resolve().parents[...]` only.
3. **Afire deployment** uses **repo-relative** or **environment** paths:
   - Sibling checkout: `../afire/assets/sprites/<pack>/`
   - Or set `AFIRE_ASSETS_SPRITES` to your Afire `assets/sprites` directory (absolute path is OK in **local shell env**, not committed to git).
4. **Do not commit:** see root `.gitignore` — `.venv/`, `*.egg-info/`, `pixel-art/**/out/`, most of `.cursor/` (except tracked `.cursor/skills/`), secrets (`.env`, keys), local reference uploads under `pixel-art/_study/`.
5. **User reference images** dropped in chat should not be copied into the repo unless the user explicitly wants them; use `study.py` output only under `_study/` (ignored).

## Copying art into Afire

```bash
# From afire-pix repo root; Afire as sibling folder "afire"
PACK=robot_ranger
cp pixel-art/$PACK/out/*.png pixel-art/$PACK/out/*.afire-atlas.json ../afire/assets/sprites/$PACK/
```

## Cursor skill install

This repo ships a **project skill** at `.cursor/skills/afire-pix/SKILL.md` (tracked;
other `.cursor/` state stays gitignored).

**In-repo (preferred):** open the afire-pix workspace in Cursor — the project skill loads
from `.cursor/skills/`.

**Personal skills (optional):** symlink the project skill into your user skills dir
without copying absolute machine paths into git:

```bash
# From any machine: replace REPO with your local afire-pix clone path
REPO="$(pwd)"   # run from afire-pix root
mkdir -p "$HOME/.cursor/skills"
ln -sfn "$REPO/.cursor/skills/afire-pix" "$HOME/.cursor/skills/afire-pix"
```

Do not commit the expanded `$HOME` path. The skill body only links relative to the repo.

## Agent / skill authors

- Read the user’s workspace for Afire location; do not assume a fixed disk path.
- Generated `*.afirepix.json` projects must not embed home-directory paths (only relative asset names).

## CI / pre-push check

```bash
./scripts/audit_privacy.sh           # tracked files only (CI / pre-push)
./scripts/audit_privacy.sh --all      # full workspace (untracked packs, new scripts)
```

Exits non-zero on:

- Real `/Users/<name>` or `/home/<name>` paths
- Cursor-encoded project folder slugs under `~/.cursor/projects/` (username + machine path, no leading slash)
- Common secret / token patterns

**Gap:** Default mode only scans **git-tracked** files. Run `--all` before your first commit of a new pack so untracked `build.py` / scripts are included.

Optional env (local only, do not commit): `AFIRE_PIX_REF_ASSETS` for reference strip PNGs outside `_study/`.

Latest workspace audit log: [privacy-audit-2026-11-08.md](privacy-audit-2026-11-08.md).
