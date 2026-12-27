#!/usr/bin/env python3
"""Report scarf tip X error per frame vs reference strips (idle/walk/run)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from afirepix.parity import scarf_tip_parity_report  # noqa: E402


def main() -> int:
    out = ROOT / "pixel-art" / "male_hero" / "out"
    study = ROOT / "pixel-art" / "_study" / "male_hero_ref"
    report, ok = scarf_tip_parity_report(out_dir=out, study_dir=study)
    sidecar = out / "scarf_tip_parity.json"
    sidecar.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
