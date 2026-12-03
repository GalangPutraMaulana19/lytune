#!/usr/bin/env python3
"""
render_variants.py - Batch compile lightweight 30s MP4s or QA showcase frames
across multiple (variant, theme) combinations from a single studio directory.

Example:
  python scripts/render_variants.py \
    --studio-dir ./workspace/studio \
    --manifest ./workspace/studio/song_manifest.json \
    --audio ./workspace/media/audio.mp3 \
    --out-dir ./workspace/variants_30s \
    --max-duration 30 --fps 30
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


DEFAULT_COMBOS = [
    "vscode-cinema:vscode-neon-tokyo",
    "git-diff-story:vscode-dracula",
    "terminal-cli-stream:vscode-gruvbox",
    "chat-compiler-split:vscode-monokai-pro",
    "matrix-hacker-hud:cyberpunk-glitch",
    "notebook-markdown:vscode-nord-frost",
    "api-postman-response:vscode-catppuccin",
    "git-blame-timeline:lofi-cassette",
    "ai-chat-prompt:vaporwave-crt",
    "spotify-code-card:liquid-glass",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Batch compile 30s variant videos or showcase frames.")
    parser.add_argument("--studio-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--audio", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument(
        "--combos",
        nargs="+",
        default=DEFAULT_COMBOS,
        help="List of variant:theme pairs to compile.",
    )
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--max-duration", type=float, default=30.0)
    parser.add_argument("--keyframes-only", action="store_true", help="Export QA keyframes per combo instead of MP4s.")
    args = parser.parse_args()

    render_script = Path(__file__).resolve().parent / "render_html_to_mp4.py"
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for combo in args.combos:
        if ":" not in combo:
            print(f"[warn] Skipping invalid combo '{combo}' (expected variant:theme)", file=sys.stderr)
            continue
        variant, theme = combo.split(":", 1)
        out_target = (
            args.out_dir / f"{variant}__{theme}"
            if args.keyframes_only
            else args.out_dir / f"{variant}__{theme}_30s.mp4"
        )
        print(f"\n=== Compiling {variant} ({theme}) -> {out_target} ===", flush=True)
        cmd = [
            sys.executable,
            str(render_script),
            "--studio-dir", str(args.studio_dir),
            "--manifest", str(args.manifest),
            "--audio", str(args.audio),
            "--out", str(out_target),
            "--width", str(args.width),
            "--height", str(args.height),
            "--fps", str(args.fps),
            "--max-duration", str(args.max_duration),
            "--variant", variant,
            "--theme", theme,
        ]
        if args.keyframes_only:
            cmd.append("--keyframes-only")
        subprocess.run(cmd, check=True)

    print(f"\n[done] Compiled {len(args.combos)} variant(s) -> {args.out_dir}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
