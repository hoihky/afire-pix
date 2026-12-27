#!/usr/bin/env python3
"""Command-line interface for afire-pix."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from afirepix import game_palette

_ROOT = Path(__file__).resolve().parents[2]


def _cmd_validate(args: argparse.Namespace) -> int:
    from afirepix.validate_atlas import validate_atlas_dir

    root = Path(args.directory)
    errors = validate_atlas_dir(root)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print("OK")
    return 0


def _cmd_critique(args: argparse.Namespace) -> int:
    from afirepix.quality import critique_atlas_dir, format_report

    root = Path(args.directory)
    frames = tuple(int(x) for x in args.frames.split(",") if x.strip())
    report = critique_atlas_dir(root, sample_frames=frames or (0,), max_colors=args.max_colors)
    print(format_report(report))
    if not report.ok():
        return 1
    if report.warn_count() and args.strict:
        return 1
    return 0


def _cmd_study(args: argparse.Namespace) -> int:
    scripts = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(scripts))
    from study import analyze  # noqa: WPS433

    report = analyze(Path(args.input), Path(args.output))
    print(json.dumps(report, indent=2))
    return 0


def _cmd_palette(args: argparse.Namespace) -> int:
    if args.palette_cmd == "list":
        print("afire_game")
        return 0
    if args.palette_cmd == "show":
        for i, (r, g, b, a) in enumerate(game_palette.AFIRE_GAME):
            print(f"{i:2d}  #{r:02x}{g:02x}{b:02x}  a={a}")
        print(f"\n{game_palette.describe()}")
        return 0
    if args.palette_cmd == "export":
        out = Path(args.path) if args.path else Path("pixel-art/_shared/afire_game.palette.json")
        game_palette.export_json(out)
        print(f"wrote {out}")
        return 0
    return 2


def _cmd_manifest(args: argparse.Namespace) -> int:
    path = Path(args.manifest)
    data = json.loads(path.read_text(encoding="utf-8"))
    if args.manifest_cmd == "show":
        print(json.dumps(data, indent=2))
        return 0
    if args.manifest_cmd == "summary":
        clips = data.get("clips", [])
        print(f"texture={data.get('texture')} grid={data.get('columns')}x{data.get('rows')}")
        print(f"frame={data.get('frameWidth')}x{data.get('frameHeight')} padding={data.get('padding', 0)}")
        for c in clips:
            print(
                f"  clip {c.get('name')}: frames {c.get('firstFrame')}.."
                f"{int(c.get('firstFrame', 0)) + int(c.get('frameCount', 1)) - 1} "
                f"@ {c.get('framesPerSecond')} fps loop={c.get('loop')}"
            )
        return 0
    return 2


def _cmd_scaffold(args: argparse.Namespace) -> int:
    from afirepix.scaffold import scaffold_asset

    try:
        dest = scaffold_asset(args.name, args.track, force=args.force)
    except (ValueError, FileExistsError, FileNotFoundError) as e:
        print(e, file=sys.stderr)
        return 1
    print(f"scaffolded {dest}")
    return 0


def _cmd_ship(args: argparse.Namespace) -> int:
    from afirepix.ship import ship_asset

    return ship_asset(
        args.name,
        build=not args.no_build,
        privacy=not args.no_privacy,
        ref=Path(args.ref) if args.ref else None,
        regions=Path(args.regions) if args.regions else None,
        critique_strict=not args.no_strict_critique,
    )


def _cmd_extract(args: argparse.Namespace) -> int:
    from afirepix.platform_style import P128
    from afirepix.ref_extract import extract_strip_clips, scarf_step

    study = Path(args.study)
    out = Path(args.out) if args.out else _ROOT / "scripts" / "afirepix" / f"ref_extract_{args.kind}.json"
    if args.kind == "scarf":
        clips = {"idle": args.frames, "walk": args.frames, "run": args.frames}
        extract_strip_clips(
            study,
            clips=clips,
            anchor=tuple(P128.neck),
            step_of=scarf_step,
            out_path=out,
            prune=args.prune,
        )
        return 0
    print(f"extract kind {args.kind!r} not yet wired — use scripts/extract_ref_male_hero_{args.kind}.py", file=sys.stderr)
    return 2


def _cmd_parity(args: argparse.Namespace) -> int:
    from PIL import Image

    from afirepix.parity import compare_frames

    out_dir = Path(args.out_dir)
    ref = Path(args.ref)
    gen = out_dir / "frame0_art.png"
    if not gen.is_file():
        print(f"missing {gen}", file=sys.stderr)
        return 1
    if not ref.is_file():
        print(f"missing {ref}", file=sys.stderr)
        return 1
    regions = Path(args.regions) if args.regions else None
    report = compare_frames(
        Image.open(ref),
        Image.open(gen),
        regions_path=regions,
        use_male_hero_defaults=args.male_hero_defaults,
    )
    sidecar = out_dir / "parity_report.json"
    sidecar.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    # side-by-side preview
    ref_i = Image.open(ref).convert("RGBA")
    gen_i = Image.open(gen).convert("RGBA")
    canvas = Image.new("RGBA", (ref_i.width * 2 + 8, max(ref_i.height, gen_i.height)), (52, 56, 72, 255))
    canvas.paste(ref_i, (0, 0))
    canvas.paste(gen_i, (ref_i.width + 8, 0))
    canvas.save(out_dir / "parity_ref_vs_gen.png")
    print(json.dumps(report, indent=2))
    if not report.get("regions_ok", True):
        print("region parity failed", file=sys.stderr)
    return 0 if report.get("ok") else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="afirepix", description="Afire-pix pixel art toolkit")
    sub = p.add_subparsers(dest="command", required=True)

    v = sub.add_parser("validate", help="Validate atlas PNG + .afire-atlas.json in a directory")
    v.add_argument("directory")
    v.set_defaults(func=_cmd_validate)

    cr = sub.add_parser("critique", help="Heuristic art-quality warnings on atlas frames")
    cr.add_argument("directory")
    cr.add_argument("--frames", default="0", help="Comma-separated frame indices (default: 0)")
    cr.add_argument("--max-colors", type=int, default=32, help="Opaque RGB budget per frame")
    cr.add_argument("--strict", action="store_true", help="Exit 1 when any WARN")
    cr.set_defaults(func=_cmd_critique)

    st = sub.add_parser("study", help="Analyze a reference PNG or GIF")
    st.add_argument("input")
    st.add_argument("output")
    st.set_defaults(func=_cmd_study)

    pal = sub.add_parser("palette", help="Shared game palette")
    pal_sub = pal.add_subparsers(dest="palette_cmd", required=True)
    for name in ("list", "show"):
        sp = pal_sub.add_parser(name)
        sp.set_defaults(func=_cmd_palette, palette_cmd=name)
    pal_export = pal_sub.add_parser("export", help="Write afire_game.palette.json")
    pal_export.add_argument("path", nargs="?")
    pal_export.set_defaults(func=_cmd_palette, palette_cmd="export")

    man = sub.add_parser("manifest", help="Inspect .afire-atlas.json")
    man_sub = man.add_subparsers(dest="manifest_cmd", required=True)
    man_show = man_sub.add_parser("show")
    man_show.add_argument("manifest")
    man_show.set_defaults(func=_cmd_manifest, manifest_cmd="show")
    man_sum = man_sub.add_parser("summary")
    man_sum.add_argument("manifest")
    man_sum.set_defaults(func=_cmd_manifest, manifest_cmd="summary")

    sc = sub.add_parser("scaffold", help="Create pixel-art/<name> from a track template")
    sc.add_argument("name")
    sc.add_argument("--track", required=True, choices=("jrpg", "fighter", "prop", "tileset"))
    sc.add_argument("--force", action="store_true", help="Overwrite existing pack")
    sc.set_defaults(func=_cmd_scaffold)

    sh = sub.add_parser("ship", help="Build + critique + validate (+ parity/privacy)")
    sh.add_argument("name", help="pixel-art/<name>")
    sh.add_argument("--no-build", action="store_true")
    sh.add_argument("--no-privacy", action="store_true")
    sh.add_argument("--no-strict-critique", action="store_true")
    sh.add_argument("--ref", help="Design/reference PNG for parity")
    sh.add_argument("--regions", help="parity_regions.json path")
    sh.set_defaults(func=_cmd_ship)

    ex = sub.add_parser("extract", help="Extract reference stamps (scarf/hair/face)")
    ex.add_argument("kind", choices=("scarf", "hair", "face"))
    ex.add_argument("--study", required=True, help="Study dir with <clip>/source_1x.png")
    ex.add_argument("--out", help="Output JSON path")
    ex.add_argument("--frames", type=int, default=10)
    ex.add_argument("--prune", action="store_true", help="Prune back stamps to knot-connected")
    ex.set_defaults(func=_cmd_extract)

    pr = sub.add_parser("parity", help="Compare frame0_art.png to a reference PNG")
    pr.add_argument("out_dir", help="Asset out/ directory")
    pr.add_argument("--ref", required=True)
    pr.add_argument("--regions", help="Declarative parity_regions.json")
    pr.add_argument("--male-hero-defaults", action="store_true", help="Use built-in male_hero ROIs")
    pr.set_defaults(func=_cmd_parity)

    return p


def main(argv: list[str] | None = None) -> int:
    scripts_dir = Path(__file__).resolve().parent.parent
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
