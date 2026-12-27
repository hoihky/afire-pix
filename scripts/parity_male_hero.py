#!/usr/bin/env python3
"""Compare male_hero frame 0 bbox/palette to design reference study."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from afirepix.parity import compare_frames  # noqa: E402


def main() -> int:
    out = ROOT / "pixel-art" / "male_hero" / "out"
    ref = ROOT / "pixel-art" / "_study" / "male_hero_ref" / "design" / "source_1x.png"
    gen_path = out / "frame0_art.png"
    regions = ROOT / "pixel-art" / "male_hero" / "parity_regions.json"
    if not ref.is_file() or not gen_path.is_file():
        print("missing ref or frame0_art.png (run male_hero build)", file=sys.stderr)
        return 1

    report = compare_frames(
        Image.open(ref),
        Image.open(gen_path),
        regions_path=regions if regions.is_file() else None,
        use_male_hero_defaults=not regions.is_file(),
    )
    sidecar = out / "parity_report.json"
    sidecar.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))

    ref_i = Image.open(ref).convert("RGBA")
    gen_i = Image.open(gen_path).convert("RGBA")
    canvas = Image.new("RGBA", (128 * 2 + 8, 128), (52, 56, 72, 255))
    canvas.paste(ref_i, (0, 0))
    canvas.paste(gen_i, (136, 0))
    canvas.save(out / "parity_ref_vs_gen.png")

    if not report.get("regions_ok", True):
        failed = [r["name"] for r in report.get("regions", []) if not r.get("ok")]
        print("region parity failed:", ", ".join(failed), file=sys.stderr)
    return 0 if report.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
