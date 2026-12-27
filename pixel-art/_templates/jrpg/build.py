#!/usr/bin/env python3
"""{{NAME}} — JRPG Q 64×64 scaffold (idle preview). Expand clips before ship."""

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
from afirepix.hero_config import CharacterPalette, EyeColors, JrpgHeroKnobs, validate_knobs  # noqa: E402
from afirepix.jrpg_face import JrpgHeadLook  # noqa: E402
from afirepix.platform_outfit import (  # noqa: E402
    draw_jrpg_arm,
    draw_jrpg_chest_bridge,
    draw_jrpg_leg,
    draw_jrpg_torso,
)
from afirepix.q_style import FOOT_Y, Q64  # noqa: E402
from afirepix.quality import build_quality_meta, write_quality_sidecar  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
NAME = "{{NAME}}"
INK = "#101420"
SHADOW = (12, 10, 18, 90)

HEAD_LOOK = JrpgHeadLook(
    hair_style="spiky",
    eye_style="vertical",
    forehead="none",
    beard=False,
    fringe_over_eye=True,
)
PALETTE = CharacterPalette(
    hair=ramp("#0c2840", 5),
    skin=ramp("#d8a880", 4),
    shirt=ramp("#786840", 4),
    pants=ramp("#382820", 4),
    boot=ramp("#503828", 3),
    ink=INK,
    eye=EyeColors(pupil="#0a1018", iris="#2878a8", sclera="#ffffff", paper="#f8fcff"),
)
KNOBS = JrpgHeroKnobs(head=HEAD_LOOK, outfit="tunic", shoe="q_boot", weapon="none")
validate_knobs(KNOBS)

SPRITE_PALETTE = (
    [INK, PALETTE.eye.paper, PALETTE.eye.pupil, PALETTE.eye.iris, PALETTE.eye.sclera]
    + list(PALETTE.skin)
    + list(PALETTE.hair)
    + list(PALETTE.shirt)
    + list(PALETTE.pants)
    + list(PALETTE.boot)
    + [SHADOW]
)


@dataclass
class Rig:
    dy: int = 0
    lean: int = 0
    squash: float = 1.0
    foot_f: Tuple[int, int] = Q64.foot_f
    foot_b: Tuple[int, int] = Q64.foot_b
    knee_f: Tuple[int, int] = Q64.knee_f
    knee_b: Tuple[int, int] = Q64.knee_b
    hip: Tuple[int, int] = Q64.hip
    shoulder: Tuple[int, int] = Q64.shoulder
    elbow: Tuple[int, int] = Q64.elbow
    hand: Tuple[int, int] = Q64.hand
    head: Tuple[int, int] = Q64.head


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
    )
    return Rig(dy=0, lean=0, squash=r.squash, **pts)


def draw_frame(s: Sprite, rig_in: Rig) -> None:
    s.clear()
    r = finalize(rig_in)
    cx = (r.foot_f[0] + r.foot_b[0]) // 2
    ch.drop_shadow_oval(s, cx, FOOT_Y, SHADOW, half_w=6)
    draw_jrpg_leg(
        s, KNOBS.outfit, hip=r.hip, knee=r.knee_b, foot=r.foot_b, back=True, palette=PALETTE, shoe=KNOBS.shoe
    )
    sx, sy = r.shoulder[0] - 2, r.shoulder[1] + 1
    ch.limb(s, (sx, sy), (sx - 3, sy + 7), 2, PALETTE.shirt[1])
    draw_jrpg_torso(s, KNOBS.outfit, hip=r.hip, shoulder=r.shoulder, palette=PALETTE, squash=r.squash)
    draw_jrpg_chest_bridge(s, KNOBS.outfit, r.shoulder, PALETTE)
    draw_jrpg_leg(
        s, KNOBS.outfit, hip=r.hip, knee=r.knee_f, foot=r.foot_f, back=False, palette=PALETTE, shoe=KNOBS.shoe
    )
    eye = PALETTE.eye
    ch.profile_head_facing_right(
        s,
        r.head[0],
        r.head[1],
        skin=PALETTE.skin,
        hair=PALETTE.hair,
        band=PALETTE.shirt,
        eye_green=eye.iris,
        sclera=eye.sclera,
        paper=eye.paper,
        pupil=eye.pupil,
        lash=PALETTE.hair[0],
        look=KNOBS.head,
        cute=True,
    )
    draw_jrpg_arm(s, KNOBS.outfit, shoulder=r.shoulder, elbow=r.elbow, hand=r.hand, palette=PALETTE)
    ch.finish_production_humanoid(s, PALETTE.ink)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    s = Sprite(64, 64, palette=SPRITE_PALETTE)
    draw_frame(s, Rig())
    save_png(s.flatten_frame(0), OUT / "frame0_art.png", scale=1)
    s.preview(OUT / "preview_idle.png", scale=8, matte="#343848")
    write_quality_sidecar(
        OUT,
        NAME,
        build_quality_meta(outline_ink=INK, foot_y=FOOT_Y, critique_frames=[0]),
    )
    print(f"wrote {OUT} (scaffold idle; copy ref_youth for full clips)")


if __name__ == "__main__":
    main()
