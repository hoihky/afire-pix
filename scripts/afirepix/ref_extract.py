"""Reference stamp extraction (hair / face / scarf) — palette RGB → ramp step stamps."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Sequence

from PIL import Image

StepFn = Callable[[tuple[int, int, int]], int | None]


def merge_stamps(primary: list, extra: list) -> list:
    seen = {(s[0], s[1]) for s in primary}
    out = list(primary)
    for s in extra:
        key = (s[0], s[1])
        if key not in seen:
            out.append(s)
            seen.add(key)
    return out


def prune_connected(
    back: list,
    seeds: Sequence[tuple[int, int]],
    *,
    dy_min: int = -2,
    dy_max: int = 14,
    seed_pad: tuple[int, int, int, int] = (-4, 5, -6, 7),
) -> list:
    """Keep stamps 4-connected to seed neighborhood; drop floaters."""
    if not back:
        return back
    ox0, ox1, oy0, oy1 = seed_pad
    seed_set: set[tuple[int, int]] = set()
    for dx, dy in seeds:
        for ox in range(ox0, ox1):
            for oy in range(oy0, oy1):
                seed_set.add((dx + ox, dy + oy))
    cells = {(int(dx), int(dy)): int(step) for dx, dy, step in back}
    reachable: set[tuple[int, int]] = set()
    stack = [p for p in cells if p in seed_set]
    while stack:
        p = stack.pop()
        if p not in cells or p in reachable:
            continue
        reachable.add(p)
        x, y = p
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) in cells and (nx, ny) not in reachable:
                stack.append((nx, ny))
    return [[dx, dy, cells[(dx, dy)]] for dx, dy in sorted(reachable) if dy_min <= dy <= dy_max]


def extract_cell_stamps(
    cell: Image.Image,
    anchor: tuple[int, int],
    step_of: StepFn,
    *,
    front_box: tuple[int, int, int, int] | None = None,
) -> tuple[list, list]:
    """
    Extract stamps relative to ``anchor``.

    ``front_box`` = (dx0, dx1, dy0, dy1) inclusive relative to anchor for front layer;
    default is scarf-style knot box (-5..3, -2..8).
    """
    ax, ay = anchor
    if front_box is None:
        fx0, fx1, fy0, fy1 = -5, 3, -2, 8
    else:
        fx0, fx1, fy0, fy1 = front_box
    back: list[list[int]] = []
    front: list[list[int]] = []
    for y in range(cell.size[1]):
        for x in range(cell.size[0]):
            p = cell.getpixel((x, y))
            if p[3] == 0 or p[:3] == (0, 0, 0):
                continue
            step = step_of(p[:3])
            if step is None:
                continue
            dx, dy = x - ax, y - ay
            stamp = [dx, dy, int(step)]
            if fx0 <= dx <= fx1 and fy0 <= dy <= fy1:
                front.append(stamp)
            else:
                back.append(stamp)
    return back, front


def extract_strip_clips(
    study_dir: Path,
    *,
    clips: dict[str, int],
    anchor: tuple[int, int],
    step_of: StepFn,
    out_path: Path,
    prune: bool = False,
) -> dict:
    """Extract per-clip frame stamps from ``study_dir/<clip>/source_1x.png``."""
    payload_clips: dict[str, list[dict]] = {}
    for clip, n in clips.items():
        src = study_dir / clip / "source_1x.png"
        if not src.is_file():
            continue
        sheet = Image.open(src).convert("RGBA")
        fw = sheet.size[0] // n
        frames: list[dict] = []
        for i in range(n):
            cell = sheet.crop((i * fw, 0, (i + 1) * fw, sheet.size[1]))
            back, front = extract_cell_stamps(cell, anchor, step_of)
            if prune:
                seeds = [(s[0], s[1]) for s in front]
                back = prune_connected(back, seeds)
            frames.append({"i": i, "back": back, "front": front})
        payload_clips[clip] = frames
        avg_b = sum(len(f["back"]) for f in frames) // max(1, n)
        avg_f = sum(len(f["front"]) for f in frames) // max(1, n)
        print(f"{clip}: back stamps avg {avg_b} front {avg_f}")
    payload = {"anchor": list(anchor), "clips": payload_clips}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out_path}")
    return payload


# --- male_hero scarf defaults -------------------------------------------------

SCARF_RGB_STEPS: dict[tuple[int, int, int], int] = {
    (0x5C, 0x2C, 0x4F): 0,
    (0x8B, 0x10, 0x8F): 1,
    (0xCD, 0x30, 0x73): 2,
    (0xFF, 0xC5, 0xB4): 4,
    (0x70, 0x10, 0x70): 1,
    (0xCD, 0x30, 0x72): 2,
    (0x8B, 0x0F, 0x8F): 1,
    (0xD7, 0x7E, 0x86): 4,
}


def scarf_step(rgb: tuple[int, int, int]) -> int | None:
    if rgb in SCARF_RGB_STEPS:
        return SCARF_RGB_STEPS[rgb]
    r, g, b = rgb
    if r > 95 and b > 75 and g < 95:
        return 2
    return None
