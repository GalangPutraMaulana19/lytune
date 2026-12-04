#!/usr/bin/env python3
"""
validate_manifest.py - Validate song_manifest.json structure, timestamps, and visual contrast.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def hex_to_luminance(hex_color: str) -> float:
    """Compute relative WCAG luminance for a #RRGGBB hex color."""
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        return 0.5
    r, g, b = (int(cleaned[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def channel(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = hex_to_luminance(c1), hex_to_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def validate_manifest(data: dict[str, Any], schema_path: Path | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for the provided manifest dictionary."""
    errors: list[str] = []
    warnings: list[str] = []

    if schema_path and schema_path.exists():
        try:
            import jsonschema  # type: ignore

            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            jsonschema.validate(instance=data, schema=schema)
        except ImportError:
            warnings.append("jsonschema package not installed; running built-in checks only.")
        except Exception as exc:
            errors.append(f"Schema validation failed: {exc}")

    track = data.get("track", {})
    duration = float(track.get("duration_sec", 0))
    clip_start = float(track.get("clip_start", 0))
    clip_end = float(track.get("clip_end", duration))
    if duration <= 0:
        errors.append("track.duration_sec must be > 0.")
    if clip_end <= clip_start:
        errors.append("track.clip_end must be greater than track.clip_start.")

    analysis = data.get("audio_analysis", {})
    if float(analysis.get("bpm", 0)) <= 0:
        errors.append("audio_analysis.bpm must be > 0.")
    if not analysis.get("energy_envelope"):
        warnings.append("audio_analysis.energy_envelope is empty; visual reactivity will be static.")

    palette = data.get("art_direction", {}).get("palette", {})
    bg = palette.get("bg")
    text = palette.get("text")
    if bg and text:
        ratio = contrast_ratio(bg, text)
        if ratio < 4.5:
            warnings.append(f"Low text/background contrast ratio ({ratio:.2f}:1 < 4.5:1) between {text} and {bg}.")

    prev_end = 0.0
    for idx, line in enumerate(data.get("lyrics", [])):
        start = float(line.get("start", 0))
        end = float(line.get("end", 0))
        if end <= start:
            errors.append(f"Lyric line {idx} has end <= start ({start} -> {end}).")
        if start < prev_end - 0.05:
            warnings.append(f"Lyric line {idx} overlaps previous line ({start} < {prev_end}).")
        if end > duration + 1.0:
            warnings.append(f"Lyric line {idx} extends past audio duration ({end} > {duration}).")
        prev_end = end

    return errors, warnings


FX_DESCRIPTIONS: dict[str, str] = {
    "none": "Clean native variant camera without extra global FX.",
    "typing-zoom": "Macro zoom-in (`~1.26x`) + horizontal cursor-tracking pan while typing each line.",
    "keystroke-shake": "Crisp micro camera shake synced to character keystrokes and beat energy.",
    "beat-punch": "Rhythmic CapCut-style beat crash-zoom punch + subtle tilt.",
    "gimbal-3d": "Smooth 3D perspective orbit (`rotateX` / `rotateY`).",
    "rec-viewfinder": "Camcorder `[● REC]` HUD overlay with corner focus brackets and live ISO/zoom readout.",
    "iphone-frame": "Rounded smartphone bezel overlay + Dynamic Island live audio pill + bottom home indicator.",
    "cinema-239": "2.39:1 anamorphic top/bottom letterbox mattes with SMPTE timecode.",
}


def check_catalogs(repo_root: Path) -> list[str]:
    """Verify variant, theme, FX parity and WCAG AA contrast across catalogs, UI, notebook, and SKILL.md."""
    errors: list[str] = []
    variants = json.loads((repo_root / "assets/variants.json").read_text(encoding="utf-8"))
    themes = json.loads((repo_root / "assets/themes.json").read_text(encoding="utf-8"))
    schema = json.loads((repo_root / "assets/manifest.schema.json").read_text(encoding="utf-8"))

    v_ids = set(variants.keys())
    t_ids = set(themes.keys())
    sv_ids = set(schema["properties"]["art_direction"]["properties"]["variant"]["enum"])
    st_ids = set(schema["properties"]["art_direction"]["properties"]["theme"]["enum"])
    fx_ids = set(schema["properties"]["art_direction"]["properties"]["fx"]["enum"])

    if v_ids != sv_ids:
        errors.append(f"Variant mismatch assets/variants.json ({len(v_ids)}) vs manifest.schema.json ({len(sv_ids)})")
    if t_ids != st_ids:
        errors.append(f"Theme mismatch assets/themes.json ({len(t_ids)}) vs manifest.schema.json ({len(st_ids)})")

    rv_txt = (repo_root / "scripts/render_variants.py").read_text(encoding="utf-8")
    rv_ids = {m.split(":", 1)[0] for m in re.findall(r'"([a-z0-9-]+:[a-z0-9-]+)"', rv_txt)}
    if v_ids != rv_ids:
        errors.append(f"Variant mismatch scripts/render_variants.py ({len(rv_ids)}) vs assets/variants.json ({len(v_ids)})")

    html_txt = (repo_root / "assets/templates/html-studio/index.html").read_text(encoding="utf-8")
    host_m = re.search(r"const VARIANT_HOSTS = \{(.*?)\};", html_txt, re.S)
    h_ids = set(re.findall(r'"([a-z0-9-]+)"\s*:\s*"host-[a-z0-9-]+"', host_m.group(1))) if host_m else set()
    if v_ids != h_ids:
        errors.append(f"Variant mismatch html-studio VARIANT_HOSTS ({len(h_ids)}) vs assets/variants.json ({len(v_ids)})")

    app_txt = (repo_root / "docs/app.js").read_text(encoding="utf-8")
    varr_m = re.search(r"const VARIANTS = \[(.*?)\];", app_txt, re.S)
    jsv_ids = set(re.findall(r'id:\s*"([a-z0-9-]+)"', varr_m.group(1))) if varr_m else set()
    tblk_m = re.search(r"const THEMES = \{(.*?)\n  \};", app_txt, re.S)
    jst_ids = set(re.findall(r'^\s*"([a-z0-9-]+)"\s*:', tblk_m.group(1), re.M)) if tblk_m else set()
    if v_ids != jsv_ids:
        errors.append(f"Variant mismatch docs/app.js ({len(jsv_ids)}) vs assets/variants.json ({len(v_ids)})")
    if t_ids != jst_ids:
        errors.append(f"Theme mismatch docs/app.js ({len(jst_ids)}) vs assets/themes.json ({len(t_ids)})")

    nb = json.loads((repo_root / "lytune_colab.ipynb").read_text(encoding="utf-8"))
    nb_src = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
    nb_v_line = next((ln for ln in nb_src.splitlines() if "VARIANT = " in ln and "#@param" in ln), "")
    nb_t_line = next((ln for ln in nb_src.splitlines() if "THEME = " in ln and "#@param" in ln), "")
    nb_fx_line = next((ln for ln in nb_src.splitlines() if "CAMERA_FX = " in ln and "#@param" in ln), "")
    nbv_ids = set(re.findall(r'"([a-z0-9-]+)"', nb_v_line.split("#@param", 1)[-1]))
    nbt_ids = set(re.findall(r'"([a-z0-9-]+)"', nb_t_line.split("#@param", 1)[-1]))
    nbf_ids = set(re.findall(r'"([a-z0-9-]+)"', nb_fx_line.split("#@param", 1)[-1]))
    if v_ids != nbv_ids:
        errors.append(f"Variant mismatch lytune_colab.ipynb ({len(nbv_ids)}) vs assets/variants.json ({len(v_ids)})")
    if t_ids != nbt_ids:
        errors.append(f"Theme mismatch lytune_colab.ipynb ({len(nbt_ids)}) vs assets/themes.json ({len(t_ids)})")
    if fx_ids != nbf_ids:
        errors.append(f"FX mismatch lytune_colab.ipynb ({len(nbf_ids)}) vs manifest.schema.json ({len(fx_ids)})")

    skill_txt = (repo_root / "SKILL.md").read_text(encoding="utf-8")
    miss_v = sorted(v for v in v_ids if f"`{v}`" not in skill_txt)
    miss_t = sorted(t for t in t_ids if f"`{t}`" not in skill_txt)
    miss_f = sorted(f for f in fx_ids if f"`{f}`" not in skill_txt)
    if miss_v:
        errors.append(f"SKILL.md missing variant IDs: {miss_v[:5]} ({len(miss_v)} total)")
    if miss_t:
        errors.append(f"SKILL.md missing theme IDs: {miss_t[:5]} ({len(miss_t)} total)")
    if miss_f:
        errors.append(f"SKILL.md missing FX IDs: {miss_f}")

    for tid, tdata in themes.items():
        pal = tdata.get("palette", {})
        if pal.get("bg") and pal.get("text"):
            ratio = contrast_ratio(pal["bg"], pal["text"])
            if ratio < 4.5:
                errors.append(f"Theme {tid} WCAG contrast too low ({ratio:.2f}:1 < 4.5:1)")

    return errors


def sync_skill_md(repo_root: Path) -> tuple[bool, str]:
    """Regenerate the AUTO-CATALOG block and summary counts inside SKILL.md from assets/."""
    variants = json.loads((repo_root / "assets/variants.json").read_text(encoding="utf-8"))
    themes = json.loads((repo_root / "assets/themes.json").read_text(encoding="utf-8"))
    schema = json.loads((repo_root / "assets/manifest.schema.json").read_text(encoding="utf-8"))
    fx_list: list[str] = list(schema["properties"]["art_direction"]["properties"]["fx"]["enum"])

    nv, nt, nf = len(variants), len(themes), len(fx_list)
    combos = nv * nt
    skill_path = repo_root / "SKILL.md"
    old_txt = skill_path.read_text(encoding="utf-8")

    dev_themes = [t for t in themes if t.startswith("vscode-") or t == "code-terminal"]
    mood_themes = [t for t in themes if t not in dev_themes]

    catalog_lines = [
        "<!-- AUTO-CATALOG:START -->",
        f"4. **Visual Variant × Theme × Camera/Frame FX Pairing ({nv} Variants × {nt} Themes × {nf} FX = {combos:,} Base Combos)**:",
        f"   - Mix and match freely—or combine any variant with `--fx` ({', '.join(f'`{f}`' for f in fx_list)})!",
        f"   - **{nv} Visual Variants (`assets/variants.json`)**:",
    ]
    for vid, vmeta in variants.items():
        desc = str(vmeta.get("description", "")).strip()
        catalog_lines.append(f"     - `{vid}` — {desc}")
    catalog_lines.append(f"   - **{nf} Universal Camera & Frame FX (`--fx` / `art_direction.fx`)**:")
    for fid in fx_list:
        fdesc = FX_DESCRIPTIONS.get(fid, "Universal overlay / motion mode.")
        catalog_lines.append(f"     - `{fid}` — {fdesc}")
    catalog_lines.append(f"   - **{nt} Theme Palettes (`assets/themes.json`)**:")
    catalog_lines.append(f"     - Dev/IDE ({len(dev_themes)}): {', '.join(f'`{t}`' for t in dev_themes)}.")
    catalog_lines.append(f"     - Viral Social, Retro CRT & Cinematic Mood ({len(mood_themes)}): {', '.join(f'`{t}`' for t in mood_themes)}.")
    catalog_lines.append("<!-- AUTO-CATALOG:END -->")
    catalog_block = "\n".join(catalog_lines)

    new_txt = re.sub(
        r"Supports \d+ distinct code-lyric visual variants × \d+ curated color themes × \d+ camera/frame FX \([\d,]+ base combinations\)",
        f"Supports {nv} distinct code-lyric visual variants × {nt} curated color themes × {nf} camera/frame FX ({combos:,} base combinations)",
        old_txt,
    )
    new_txt = re.sub(
        r"Gradio 4/5/6 Web Studio \([^)]+\)",
        f"Gradio 4/5/6 Web Studio ({nv} variants / ALL->ZIP, {nt} themes, {nf} FX, live logs, 413 Gofile fallback)",
        new_txt,
    )
    new_txt = re.sub(
        r"Customizing the \d+-variant HTML Studio renderer",
        f"Customizing the {nv}-variant HTML Studio renderer",
        new_txt,
    )
    new_txt = re.sub(
        r"Catalog of \d+ visual variants & \d+ curated color themes",
        f"Catalog of {nv} visual variants & {nt} curated color themes",
        new_txt,
    )
    new_txt = re.sub(
        r"<!-- AUTO-CATALOG:START -->.*?<!-- AUTO-CATALOG:END -->",
        lambda _: catalog_block,
        new_txt,
        flags=re.S,
    )

    changed = new_txt != old_txt
    if changed:
        skill_path.write_text(new_txt, encoding="utf-8")
    return changed, f"{nv} variants × {nt} themes × {nf} FX"


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate song_manifest.json or sync/check Lytune catalogs & SKILL.md.")
    parser.add_argument("manifest", nargs="?", type=Path, default=None, help="Path to song_manifest.json.")
    parser.add_argument("--sync-skill-md", action="store_true", help="Auto-update SKILL.md catalog & counts from assets/.")
    parser.add_argument("--check-catalogs", action="store_true", help="Verify variant/theme/FX parity across all codebase files.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    if args.sync_skill_md:
        changed, summary = sync_skill_md(repo_root)
        state = "updated" if changed else "already up to date"
        print(f"[sync] SKILL.md {state} ({summary})")

    if args.check_catalogs:
        cat_errors = check_catalogs(repo_root)
        if cat_errors:
            for e in cat_errors:
                print(f"[error] {e}", file=sys.stderr)
            return 1
        variants = json.loads((repo_root / "assets/variants.json").read_text(encoding="utf-8"))
        themes = json.loads((repo_root / "assets/themes.json").read_text(encoding="utf-8"))
        schema = json.loads((repo_root / "assets/manifest.schema.json").read_text(encoding="utf-8"))
        nf = len(schema["properties"]["art_direction"]["properties"]["fx"]["enum"])
        print(f"[ok] Catalog parity verified: {len(variants)} variants × {len(themes)} themes × {nf} FX across all 7 targets.")

    if args.manifest is None:
        if args.sync_skill_md or args.check_catalogs:
            return 0
        parser.error("provide a manifest path or pass --check-catalogs / --sync-skill-md")

    if not args.manifest.exists():
        print(f"[error] File not found: {args.manifest}", file=sys.stderr)
        return 1

    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    schema_path = Path(__file__).resolve().parent.parent / "assets" / "manifest.schema.json"
    errors, warnings = validate_manifest(data, schema_path)

    for w in warnings:
        print(f"[warn] {w}")
    for e in errors:
        print(f"[error] {e}", file=sys.stderr)

    if errors:
        return 1

    print(f"[ok] Manifest valid: {data['track']['title']} ({len(data.get('lyrics', []))} lyric lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
