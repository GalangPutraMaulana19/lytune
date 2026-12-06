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
import concurrent.futures
import shutil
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
    "vim-neovim-zen:vscode-catppuccin",
    "docker-ci-pipeline:vscode-neon-tokyo",
    "sql-database-query:vscode-nord-frost",
    "debugger-stacktrace:vscode-dracula",
    "macos-spotlight-cmd:liquid-glass",
    "bsod-kernel-panic:cyberpunk-glitch",
    "slack-dev-thread:vscode-monokai-pro",
    "audio-oscilloscope-ide:vaporwave-crt",
    "kanban-sprint-board:editorial-film",
    "retro-bios-boot:vscode-gruvbox",
    "chrome-devtools-network:vscode-neon-tokyo",
    "kubernetes-pod-monitor:code-terminal",
    "figma-design-inspect:liquid-glass",
    "regex-live-matcher:vscode-dracula",
    "htop-system-monitor:vscode-gruvbox",
    "github-contrib-heatmap:vscode-catppuccin",
    "markdown-docs-preview:editorial-film",
    "apple-music-code-stage:liquid-glass",
    "hex-memory-dumper:cyberpunk-glitch",
    "circuit-pcb-trace:vscode-nord-frost",
    "npm-package-installer:vscode-monokai-pro",
    "websocket-packet-sniffer:vscode-neon-tokyo",
    "swagger-openapi-spec:vscode-catppuccin",
    "cassette-tape-deck:lofi-cassette",
    "shader-audio-orb:vaporwave-crt",
    "redis-cache-monitor:vscode-dracula",
    "terraform-plan-diff:vscode-catppuccin",
    "blender-node-graph:cyberpunk-glitch",
    "ascii-donut-terminal:code-terminal",
    "polaroid-exif-frame:editorial-film",
    "drum-machine-sequencer:lofi-cassette",
    "stock-ticker-bloomberg:vscode-gruvbox",
    "macos-notification-stack:liquid-glass",
    "github-pr-checks:vscode-neon-tokyo",
    "gameboy-pixel-hud:vscode-gruvbox",
    "ssh-server-motd:vscode-nord-frost",
    "piano-roll-midi:vaporwave-crt",
    "qr-matrix-badge:vscode-monokai-pro",
    "browser-console-repl:vscode-dracula",
    "zen-typewriter-minimal:editorial-film",
    "wireshark-packet-trace:vscode-solarized-osaka",
    "grafana-metrics-panel:vscode-ayu-mirage",
    "win95-desktop-dialog:vscode-synthwave-84",
    "cinema-letterbox-sub:vscode-vesper-amber",
    "leetcode-judge-pass:vscode-one-dark-pro",
    "raytracing-wireframe-cube:arctic-aurora-borealis",
    "vinyl-record-turntable:sunset-miami-drive",
    "git-merge-conflict:vscode-github-dark",
    "docker-compose-stack:vscode-kanagawa-wave",
    "neofetch-system-card:vscode-everforest",
    "notion-minimal-doc:vscode-rose-pine",
    "cyber-radar-sonar:matrix-phosphor-green",
    "storybook-component-doc:cherry-blossom-night",
    "matrix-audio-equalizer:vscode-synthwave-84",
    "cyber-receipt-thermal:amber-crt-vintage",
    "iphone-imessage-typing:imessage-midnight-blue",
    "instagram-notes-lyric:matcha-latte-zen",
    "cursor-ai-composer:spotify-emerald-stage",
    "lyrics-karaoke-glow:crimson-velvet-noir",
    "iphone-notes-confession:editorial-film",
    "macro-cursor-zoom-type:vscode-neon-tokyo",
    "google-search-zoom:vscode-github-dark",
    "typewriter-carriage-zoom:editorial-film",
    "whatsapp-dark-chat:spotify-emerald-stage",
    "capcut-3d-tilt-bounce:vscode-synthwave-84",
    "tiktok-live-stream:crimson-velvet-noir",
    "arc-browser-url-zoom:cherry-blossom-night",
    "handycam-rec-viewfinder:amber-crt-vintage",
    "instagram-close-friends:liquid-glass",
    "spotify-wrapped-poster:sunset-miami-drive",
    "discord-cyber-dm:vscode-one-dark-pro",
    "sublime-minimap-zoom:vscode-ayu-mirage",
    "kinetic-crash-zoom:cyberpunk-glitch",
    "cinema-pause-overlay:vscode-vesper-amber",
    "waveform-seekbar-zoom:arctic-aurora-borealis",
    "sniper-hud-reticle:matrix-phosphor-green",
    "figma-infinite-canvas:vscode-rose-pine",
    "ai-slash-command-zoom:imessage-midnight-blue",
    "instant-polaroid-frame:matcha-latte-zen",
    "spatial-vision-glass:vscode-kanagawa-wave",
    "wrapped-aura-photo:wrapped-acid-lime",
    "wrapped-artist-persona:wrapped-ultraviolet-aura",
    "ios-lockscreen-player:imessage-midnight-blue",
    "apple-music-sing-cover:crimson-velvet-noir",
    "vogue-magazine-cover:vogue-ivory-noir",
    "kpop-hologram-photocard:kpop-pastel-holo",
    "y2k-cyber-digicam:y2k-chrome-silver",
    "kodak-film-contact:kodak-portra-warm",
    "scrapbook-ransom-collage:polaroid-golden-hour",
    "newspaper-front-headline:newspaper-ink-sepia",
    "vinyl-gatefold-sleeve:vinyl-warm-walnut",
    "museum-gallery-plaque:editorial-film",
    "spotify-canvas-loop:spotify-emerald-stage",
    "polaroid-clothesline-drop:polaroid-golden-hour",
    "couple-chat-wallpaper:cherry-blossom-night",
    "festival-tour-poster:wrapped-tangerine-pop",
    "vhs-camcorder-memory:amber-crt-vintage",
    "cd-jewel-case-insert:y2k-chrome-silver",
    "pinterest-moodboard-grid:matcha-latte-zen",
    "cinema-imax-poster:vogue-ivory-noir",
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
    parser.add_argument("--workers", type=int, default=1, help="Number of parallel variant workers (default: 1).")
    parser.add_argument("--photo", type=Path, default=None, help="Optional photo/cover image path for photo-Wrapped variants.")
    parser.add_argument("--keyframes-only", action="store_true", help="Export QA keyframes per combo instead of MP4s.")
    args = parser.parse_args()

    render_script = Path(__file__).resolve().parent / "render_html_to_mp4.py"
    args.out_dir.mkdir(parents=True, exist_ok=True)

    # Copy themes.json once up-front to avoid parallel file-copy races
    themes_src = Path(__file__).resolve().parent.parent / "assets" / "themes.json"
    if themes_src.exists():
        shutil.copy2(themes_src, args.studio_dir / "themes.json")

    valid_combos: list[tuple[str, str]] = []
    for combo in args.combos:
        if ":" not in combo:
            print(f"[warn] Skipping invalid combo '{combo}' (expected variant:theme)", file=sys.stderr)
            continue
        v, t = combo.split(":", 1)
        valid_combos.append((v, t))

    def compile_one(item: tuple[str, str]) -> None:
        variant, theme = item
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
        if args.photo and args.photo.exists():
            cmd += ["--photo", str(args.photo)]
        if args.keyframes_only:
            cmd.append("--keyframes-only")
        subprocess.run(cmd, check=True)

    workers = max(1, int(args.workers))
    if workers == 1:
        for item in valid_combos:
            compile_one(item)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(compile_one, valid_combos))

    print(f"\n[done] Compiled {len(valid_combos)} variant(s) -> {args.out_dir}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
