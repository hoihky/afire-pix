"""Atlas / frame parity helpers — bbox, palette overlap, declarative regions, tip X."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image

from afirepix.platform_parity import (
    Roi,
    _bbox_ok,
    _count_ok,
    color_bbox,
    count_color,
    count_colors,
    count_face_skin,
    run_male_hero_idle_regions,
)


def opaque_bbox(img: Image.Image, *, skip_black: bool = True) -> tuple | None:
    w, h = img.size
    xs, ys, x2, y2 = w, h, 0, 0
    n = 0
    for y in range(h):
        for x in range(w):
            p = img.getpixel((x, y))
            if p[3] == 0:
                continue
            if skip_black and p[:3] == (0, 0, 0):
                continue
            n += 1
            xs = min(xs, x)
            ys = min(ys, y)
            x2 = max(x2, x)
            y2 = max(y2, y)
    if n == 0:
        return None
    return xs, ys, x2, y2, x2 - xs + 1, y2 - ys + 1, n


def palette_hex_sets(img: Image.Image) -> set[str]:
    out: set[str] = set()
    for r, g, b, a in img.getdata():
        if a and (r, g, b) != (0, 0, 0):
            out.add(f"#{r:02x}{g:02x}{b:02x}")
    return out


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def run_regions_from_spec(ref: Image.Image, gen: Image.Image, spec: dict[str, Any]) -> dict:
    """
    Declarative region checks.

    Spec shape::
      {
        "regions": [
          {"name": "iris_pixels", "kind": "exact_color", "color": "#59c135", "require_ge": 1},
          {"name": "face_skin_roi", "kind": "male_hero_face_skin", "roi": [54,44,76,62],
           "frac": 0.55, "abs_tol": 18},
          {"name": "back_glove_pixels", "kind": "count_colors", "roi": [...],
           "colors": ["#5c2c4f", ...], "frac": 0.45, "abs_tol": 20},
          {"name": "back_glove_bbox", "kind": "color_bbox", "roi": [...],
           "colors": [...], "tol": 4}
        ]
      }
    """
    ref = ref.convert("RGBA")
    gen = gen.convert("RGBA")
    rows: list[dict] = []
    for rspec in spec.get("regions", []):
        name = rspec["name"]
        kind = rspec.get("kind", "count_colors")
        if kind == "exact_color":
            rgb = _hex_to_rgb(rspec["color"])
            rc, gc = count_color(ref, rgb), count_color(gen, rgb)
            ok = rc == gc and gc >= int(rspec.get("require_ge", 1))
            rows.append({"name": name, "ref": rc, "gen": gc, "ok": ok})
            continue
        if kind == "male_hero_face_skin":
            x0, y0, x1, y1 = rspec["roi"]
            roi = Roi(x0, y0, x1, y1)
            rc, gc = count_face_skin(ref, roi), count_face_skin(gen, roi)
            ok = _count_ok(rc, gc, frac=float(rspec.get("frac", 0.55)), abs_tol=int(rspec.get("abs_tol", 18)))
            rows.append({"name": name, "roi": roi.__dict__, "ref": rc, "gen": gc, "ok": ok})
            continue
        x0, y0, x1, y1 = rspec["roi"]
        roi = Roi(x0, y0, x1, y1)
        colors = frozenset(_hex_to_rgb(c) for c in rspec["colors"])
        if kind == "count_colors":
            rc, gc = count_colors(ref, roi, colors), count_colors(gen, roi, colors)
            ok = _count_ok(rc, gc, frac=float(rspec.get("frac", 0.45)), abs_tol=int(rspec.get("abs_tol", 20)))
            rows.append({"name": name, "roi": roi.__dict__, "ref": rc, "gen": gc, "ok": ok})
        elif kind == "color_bbox":
            rb, gb = color_bbox(ref, roi, colors), color_bbox(gen, roi, colors)
            tol = int(rspec.get("tol", 4))
            ok = rb is not None and gb is not None and _bbox_ok(rb, gb, tol)
            rows.append({"name": name, "roi": roi.__dict__, "ref": rb, "gen": gb, "ok": ok})
        else:
            rows.append({"name": name, "ok": False, "error": f"unknown kind {kind}"})
    return {"regions": rows, "regions_ok": all(r.get("ok") for r in rows)}


def compare_frames(
    ref: Image.Image,
    gen: Image.Image,
    *,
    regions_path: Path | None = None,
    use_male_hero_defaults: bool = False,
) -> dict:
    ref_i = ref.convert("RGBA")
    gen_i = gen.convert("RGBA")
    rb = opaque_bbox(ref_i)
    gb = opaque_bbox(gen_i)
    report: dict[str, Any] = {"ref_bbox": rb, "gen_bbox": gb}
    if rb and gb:
        report["foot_delta_y"] = gb[3] - rb[3]
        report["center_delta_x"] = (gb[0] + gb[4] // 2) - (rb[0] + rb[4] // 2)
    ref_colors = palette_hex_sets(ref_i)
    gen_colors = palette_hex_sets(gen_i)
    report["ref_color_count"] = len(ref_colors)
    report["gen_color_count"] = len(gen_colors)
    report["overlap_hex"] = len(ref_colors & gen_colors)
    report["missing_from_gen"] = sorted(ref_colors - gen_colors)[:12]

    if regions_path and regions_path.is_file():
        spec = json.loads(regions_path.read_text(encoding="utf-8"))
        region_report = run_regions_from_spec(ref_i, gen_i, spec)
    elif use_male_hero_defaults:
        region_report = run_male_hero_idle_regions(ref_i, gen_i)
    else:
        region_report = {"regions": [], "regions_ok": True}
    report["regions"] = region_report["regions"]
    report["regions_ok"] = region_report["regions_ok"]
    coarse = rb and gb and abs(report.get("foot_delta_y", 99)) <= 3 and report["overlap_hex"] >= 8
    report["ok"] = bool(coarse and report["regions_ok"])
    return report


def tip_x_left(cell: Image.Image, *, scarf_test, cut_frac: float = 0.55) -> int | None:
    xs = []
    cut = int(cell.size[0] * cut_frac)
    for y in range(cell.size[1]):
        for x in range(cut):
            p = cell.getpixel((x, y))
            if p[3] and p[:3] != (0, 0, 0) and scarf_test(p[:3]):
                xs.append(x)
    return min(xs) if xs else None


def scarf_tip_parity_report(
    *,
    out_dir: Path,
    study_dir: Path,
    clips: tuple[str, ...] = ("idle", "walk", "run"),
    frames: int = 10,
    gen_scale: int = 4,
    max_err: int = 2,
) -> tuple[dict, bool]:
    import sys

    scripts = Path(__file__).resolve().parents[1]
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    from scarf_keys_from_strips import _is_scarf  # noqa: WPS433

    report: dict = {}
    for clip in clips:
        ref_path = study_dir / clip / "source_1x.png"
        gen_path = out_dir / f"{clip}_strip_art.png"
        if not ref_path.is_file() or not gen_path.is_file():
            continue
        ref = Image.open(ref_path).convert("RGBA")
        gen = Image.open(gen_path).convert("RGBA")
        fw = ref.size[0] // frames
        gen_fw = gen.size[0] // frames
        errs = []
        for i in range(frames):
            ref_tip = tip_x_left(ref.crop((i * fw, 0, (i + 1) * fw, ref.size[1])), scarf_test=_is_scarf)
            gen_tip = tip_x_left(gen.crop((i * gen_fw, 0, (i + 1) * gen_fw, gen.size[1])), scarf_test=_is_scarf)
            if ref_tip is None or gen_tip is None:
                errs.append({"i": i, "err": None})
                continue
            gen_1x = gen_tip // gen_scale
            errs.append({"i": i, "ref": ref_tip, "gen": gen_1x, "err": gen_1x - ref_tip})
        abs_err = [abs(e["err"]) for e in errs if e.get("err") is not None]
        report[clip] = {
            "frames": errs,
            "mean_abs_err": round(sum(abs_err) / max(1, len(abs_err)), 2),
            "max_abs_err": max(abs_err) if abs_err else None,
        }
    ok = bool(report) and all(
        report[c]["max_abs_err"] is not None and report[c]["max_abs_err"] <= max_err for c in report
    )
    return report, ok
