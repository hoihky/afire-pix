"""Scaffold ``pixel-art/<name>/`` from track templates."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

TRACKS = ("jrpg", "fighter", "prop", "tileset")

_ROOT = Path(__file__).resolve().parents[2]
_TEMPLATES = _ROOT / "pixel-art" / "_templates"


def _safe_name(name: str) -> str:
    n = name.strip().lower().replace("-", "_")
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", n):
        raise ValueError(f"invalid asset name {name!r} (use lowercase letters, digits, _)")
    return n


def _subst(text: str, *, name: str) -> str:
    return (
        text.replace("{{NAME}}", name)
        .replace("{{NAME_TITLE}}", name.replace("_", " ").title())
    )


def scaffold_asset(name: str, track: str, *, force: bool = False) -> Path:
    track = track.strip().lower()
    if track not in TRACKS:
        raise ValueError(f"track must be one of {TRACKS}, got {track!r}")
    name = _safe_name(name)
    src = _TEMPLATES / track
    if not src.is_dir():
        raise FileNotFoundError(f"missing templates: {src}")
    dest = _ROOT / "pixel-art" / name
    if dest.exists() and not force:
        raise FileExistsError(f"already exists: {dest} (pass force=True to overwrite)")
    if dest.exists() and force:
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for path in sorted(src.rglob("*")):
        if path.is_dir():
            continue
        rel = path.relative_to(src)
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        raw = path.read_text(encoding="utf-8")
        out.write_text(_subst(raw, name=name), encoding="utf-8")
    return dest
