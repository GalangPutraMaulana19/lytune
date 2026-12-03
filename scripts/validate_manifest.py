#!/usr/bin/env python3
"""
validate_manifest.py - Validate song_manifest.json structure, timestamps, and visual contrast.
"""

from __future__ import annotations

import argparse
import json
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate song_manifest.json before rendering.")
    parser.add_argument("manifest", type=Path, help="Path to song_manifest.json.")
    args = parser.parse_args()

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
