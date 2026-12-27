#!/usr/bin/env python3
"""{{NAME}} — 128×128 platform fighter scaffold (idle silhouette)."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from afirepix import Sprite, ramp  # noqa: E402
from afirepix import character as ch  # noqa: E402
from afirepix import rig  # noqa: E402
from afirepix.export import save_png  # noqa: E402
from afirepix.hero_config import CharacterPalette, EyeColors, PlatformHeroKnobs, validate_knobs  # noqa: E402
from afirepix.platform_body import draw_arm_gi, draw_chest_bridge  # noqa: E402
from afirepix.platform_face import FighterHeadLook  # noqa: E402
from afirepix.platform_outfit import draw_platform_leg, draw_platform_torso  # noqa: E402
from afirepix.platform_scarf import draw_scarf_mass  # noqa: E402
from afirepix.platform_style import FOOT_Y, P128  # noqa: E402
from afirepix.quality import build_quality_meta, write_quality_sidecar  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
NAME = "{{NAME}}"
INK = "#141820"
SCARF = ["#5c2c4f", "#8b108f", "#cd3073", "#cd3073", "#ffc5b4"]
HEAD_LOOK = FighterHeadLook(hair_style="hero_spiky", eye_style="forward")
PALETTE = CharacterPalette(
    hair=ramp("#5c4030", 4),
    skin=ramp("#c89078", 4),
    shirt=ramp("#e8e8f0", 4),
    pants=ramp("#3a4a6a", 4),
    boot=ramp("#4a3020", 3),
    glove=ramp("#8a5840", 3),
    scarf=SCARF,
    ink=INK,
    eye=EyeColors(iris="#59c135", sclera="#ffffff", pupil="#0a1018", paper="#ffffff", blush="#ffc5b4"),
)
KNOBS = PlatformHeroKnobs(head=HEAD_LOOK, outfit="gi_shorts", shoe="gi_boot", weapon="scarf")
validate_knobs(KNOBS)

SHADOW = (20, 24, 32, 90)
SPRITE_PALETTE = (
    [INK]
    + list(PALETTE.skin)
    + list(PALETTE.hair)
    + list(PALETTE.shirt)
    + list(PALETTE.pants)
    + list(PALETTE.boot)
    + list(PALETTE.glove or ())
    + list(SCARF)
    + [SHADOW]
)


@dataclass
class Rig:
    dy: int = 0
    lean: int = 0
    foot_f: Tuple[int, int] = P128.foot_f
    foot_b: Tuple[int, int] = P128.foot_b
    knee_f: Tuple[int, int] = P128.knee_f
    knee_b: Tuple[int, int] = P128.knee_b
    hip: Tuple[int, int] = P128.hip
    shoulder: Tuple[int, int] = P128.shoulder
    elbow: Tuple[int, int] = P128.elbow
    hand: Tuple[int, int] = P128.hand
    neck: Tuple[int, int] = P128.neck
    head: Tuple[int, int] = P128.head


def finalize(r: Rig) -> Rig:
    pts = rig.apply_shift(
        r.dy,
        r.lean,
        r.foot_f,
        r.foot_b,
        r.knee_f,
        r.knee_b,
        r.hip,
        r.shoulder,
        r.elbow,
        r.hand,
        r.head,
        neck=r.neck,
    )
    return Rig(dy=0, lean=0, **pts)


def draw_frame(s: Sprite, rig_in: Rig) -> None:
    s.clear()
    r = finalize(rig_in)
    cx = (r.foot_f[0] + r.foot_b[0]) // 2
    ch.drop_shadow_oval(s, cx, FOOT_Y, SHADOW, half_w=6, max_y=FOOT_Y)
    draw_platform_leg(s, hip=r.hip, knee=r.knee_b, foot=r.foot_b, back=True, palette=PALETTE)
    draw_arm_gi(
        s, r.shoulder, r.elbow, r.hand, shirt=PALETTE.shirt, skin=PALETTE.skin, glove=PALETTE.glove_or_shirt(), back=True
    )
    draw_platform_torso(s, KNOBS.outfit, hip=r.hip, shoulder=r.shoulder, palette=PALETTE)
    draw_chest_bridge(s, r.shoulder, shirt=PALETTE.shirt)
    draw_platform_leg(s, hip=r.hip, knee=r.knee_f, foot=r.foot_f, back=False, palette=PALETTE)
    draw_scarf_mass(s, r.neck, scarf=SCARF, phase=0.0, behind=False)
    draw_arm_gi(
        s, r.shoulder, r.elbow, r.hand, shirt=PALETTE.shirt, skin=PALETTE.skin, glove=PALETTE.glove_or_shirt(), back=False
    )
    draw_scarf_mass(
        s,
        r.neck,
        scarf=SCARF,
        phase=0.0,
        behind=True,
        tip_dx=-18,
        tip_dy=-4,
        foot_floor_y=FOOT_Y,
    )
    eye = PALETTE.eye
    ch.fighter_head_facing_right(
        s,
        r.head[0],
        r.head[1],
        skin=PALETTE.skin,
        hair=PALETTE.hair,
        pupil=eye.pupil,
        iris=eye.iris,
        sclera=eye.sclera,
        paper=eye.paper,
        blush=eye.blush,
        look=HEAD_LOOK,
    )
    ch.finish_selective_humanoid(
        s,
        [(SCARF, "#701070"), (list(PALETTE.hair), PALETTE.hair[0])],
        fallback=INK,
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    s = Sprite(128, 128, palette=SPRITE_PALETTE)
    draw_frame(s, Rig())
    save_png(s.flatten_frame(0), OUT / "frame0_art.png", scale=1)
    s.preview(OUT / "preview_idle.png", scale=8, matte="#343848")
    write_quality_sidecar(
        OUT,
        NAME,
        build_quality_meta(outline_ink=INK, foot_y=FOOT_Y, critique_frames=[0]),
    )
    print(f"wrote {OUT} (scaffold; see male_hero for full clip set)")


if __name__ == "__main__":
    main()
