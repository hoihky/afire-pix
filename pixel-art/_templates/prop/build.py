#!/usr/bin/env python3
"""{{NAME}} — static prop scaffold."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from afirepix import Sprite, ramp  # noqa: E402
from afirepix.export import save_png  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
INK = "#101420"
FILL = ramp("#c87840", 3)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    s = Sprite(32, 32, palette=[INK] + list(FILL))
    s.rect(10, 12, 22, 24, fill=FILL[1], outline=INK)
    s.px(12, 14, FILL[2])
    save_png(s.flatten_frame(0), OUT / "frame0_art.png", scale=1)
    s.preview(OUT / "preview.png", scale=8, matte="#343848")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
