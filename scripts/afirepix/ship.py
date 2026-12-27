"""Unified ship gate: build → critique → validate → optional parity → privacy."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]


def _run(cmd: list[str], *, cwd: Path | None = None) -> int:
    print("+", " ".join(cmd), flush=True)
    env = os.environ.copy()
    scripts = str(_ROOT / "scripts")
    env["PYTHONPATH"] = scripts + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return int(subprocess.call(cmd, cwd=cwd or _ROOT, env=env))


def ship_asset(
    name: str,
    *,
    build: bool = True,
    privacy: bool = True,
    ref: Path | None = None,
    regions: Path | None = None,
    critique_strict: bool = True,
) -> int:
    asset = _ROOT / "pixel-art" / name
    out = asset / "out"
    build_py = asset / "build.py"
    if not build_py.is_file():
        print(f"missing {build_py}", file=sys.stderr)
        return 1

    if build:
        rc = _run([sys.executable, str(build_py)])
        if rc != 0:
            return rc

    has_atlas = bool(list(out.glob("*.afire-atlas.json")))
    if has_atlas:
        frames = "0"
        for side in out.glob("*.afire-quality.json"):
            try:
                meta = json.loads(side.read_text(encoding="utf-8"))
                cf = meta.get("critique_frames") or meta.get("frames")
                if cf:
                    frames = ",".join(str(int(x)) for x in cf)
                    break
            except (OSError, json.JSONDecodeError, TypeError, ValueError):
                pass

        critique_cmd = [sys.executable, "-m", "afirepix", "critique", str(out), "--frames", frames]
        if critique_strict:
            critique_cmd.append("--strict")
        rc = _run(critique_cmd)
        if rc != 0:
            return rc

        rc = _run([sys.executable, "-m", "afirepix", "validate", str(out)])
        if rc != 0:
            return rc
    else:
        print(f"WARN: no *.afire-atlas.json in {out} — skipping critique/validate (scaffold/preview only)")

    regions_path = regions or (asset / "parity_regions.json")
    ref_path = ref
    if ref_path is None and regions_path.is_file():
        # Convention: study design next to male_hero-style packs
        guess = _ROOT / "pixel-art" / "_study" / f"{name}_ref" / "design" / "source_1x.png"
        if guess.is_file():
            ref_path = guess
        elif name == "male_hero":
            alt = _ROOT / "pixel-art" / "_study" / "male_hero_ref" / "design" / "source_1x.png"
            if alt.is_file():
                ref_path = alt

    if ref_path and Path(ref_path).is_file():
        cmd = [sys.executable, "-m", "afirepix", "parity", str(out), "--ref", str(ref_path)]
        if regions_path.is_file():
            cmd.extend(["--regions", str(regions_path)])
        rc = _run(cmd)
        if rc != 0:
            return rc

    if (asset / "scarf_keys.json").is_file():
        tip = _ROOT / "scripts" / "scarf_tip_parity.py"
        if tip.is_file():
            rc = _run([sys.executable, str(tip)])
            if rc != 0:
                return rc

    if privacy:
        audit = _ROOT / "scripts" / "audit_privacy.sh"
        if audit.is_file():
            rc = _run(["bash", str(audit)])
            if rc != 0:
                return rc

    print(f"ship OK: {name}")
    return 0
