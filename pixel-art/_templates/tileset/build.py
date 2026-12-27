#!/usr/bin/env python3
"""{{NAME}} — 16×16 tileset scaffold."""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from afirepix.game_palette import GRASS, INK  # noqa: E402
from afirepix.tileset import TileProps, TilesetBuilder  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"


def _rgba(c) -> tuple[int, int, int, int]:
    if isinstance(c, tuple) and len(c) >= 3:
        return (int(c[0]), int(c[1]), int(c[2]), 255 if len(c) < 4 else int(c[3]))
    from afirepix.color import parse_color

    p = parse_color(c, [])
    assert p is not None
    return p


def _tile(fill, *, outline: bool = True) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    fill_c = _rgba(fill)
    ink_c = _rgba(INK)
    for y in range(16):
        for x in range(16):
            edge = outline and (x in (0, 15) or y in (0, 15))
            im.putpixel((x, y), ink_c if edge else fill_c)
    return im


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    b = TilesetBuilder(16, 16, name="{{NAME}}", columns=2)
    b.add_tile(
        _tile(GRASS[1]),
        TileProps(walkable=False, collision="full", blocks_pathfinding=True),
    )
    b.add_tile(
        _tile(GRASS[3], outline=False),
        TileProps(walkable=True, collision=None, blocks_pathfinding=False),
    )
    b.export_tiled(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
