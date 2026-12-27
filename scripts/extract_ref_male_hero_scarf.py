#!/usr/bin/env python3
"""Rebuild ``ref_male_hero_scarf.json`` from male_hero reference strips (idle/walk/run)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "pixel-art" / "_study" / "male_hero_ref"
OUT = ROOT / "scripts" / "afirepix" / "ref_male_hero_scarf.json"


def main() -> int:
    sys.path.insert(0, str(ROOT / "scripts"))
    from afirepix.platform_style import P128
    from afirepix.ref_extract import extract_strip_clips, scarf_step

    if not STUDY.is_dir():
        print(f"missing study {STUDY}", file=sys.stderr)
        return 1
    extract_strip_clips(
        STUDY,
        clips={"idle": 10, "walk": 10, "run": 10},
        anchor=tuple(P128.neck),
        step_of=scarf_step,
        out_path=OUT,
        prune=False,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
