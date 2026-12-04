#!/usr/bin/env python3
"""
render_html_to_mp4.py - Deterministic 60fps headless browser renderer + FFmpeg audio muxer.

Starts a local HTTP server in `--studio-dir`, drives the HTML5 studio's
`window.__LYRIC_STUDIO__.seekTo(timeSec)` hook frame-by-frame via Playwright Chromium,
and encodes PNG frames + original audio into a crisp H.264 MP4 via FFmpeg.

Supports `--keyframes-only` to rapidly export 3-5 PNG stills (intro, verse, chorus)
for visual QA before committing to a full 60fps video render.
"""

from __future__ import annotations

import argparse
import base64
import functools
import http.server
import json
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path


def _probe_nvenc_preset() -> str | None:
    """Return usable h264_nvenc preset style ('p' or 'legacy') or None if NVENC is unavailable."""
    for test_preset, kind in (("p3", "p"), ("fast", "legacy")):
        try:
            res = subprocess.run(
                [
                    "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.05",
                    "-c:v", "h264_nvenc", "-preset", test_preset, "-pix_fmt", "yuv420p", "-f", "null", "-",
                ],
                capture_output=True,
                timeout=6,
            )
            if res.returncode == 0:
                return kind
        except Exception:
            continue
    return None


def detect_nvenc() -> bool:
    """Return True if FFmpeg h264_nvenc is usable on an available NVIDIA GPU."""
    return _probe_nvenc_preset() is not None


def build_video_codec_args(hwaccel: str, preset: str, crf: int) -> tuple[list[str], str]:
    """Choose NVENC GPU H.264 or CPU libx264 arguments."""
    nv_kind: str | None = None
    if hwaccel == "nvenc":
        nv_kind = _probe_nvenc_preset() or "p"
    elif hwaccel == "auto":
        nv_kind = _probe_nvenc_preset()

    if nv_kind is not None:
        if nv_kind == "p":
            nv_preset = {"veryfast": "p1", "fast": "p3", "medium": "p4"}.get(preset, "p3")
        else:
            nv_preset = {"veryfast": "fast", "fast": "fast", "medium": "medium"}.get(preset, "fast")
        return ["-c:v", "h264_nvenc", "-preset", nv_preset, "-cq", str(crf)], f"h264_nvenc ({nv_preset})"
    return ["-c:v", "libx264", "-preset", preset, "-crf", str(crf)], f"libx264 ({preset})"


def start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    """Serve studio directory on an ephemeral localhost port."""
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def log_message(self, format, *args):
            pass

    server = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def main() -> int:
    parser = argparse.ArgumentParser(description="Render HTML Studio to MP4 or QA keyframes.")
    parser.add_argument("--studio-dir", type=Path, required=True, help="Directory with index.html & song_manifest.json.")
    parser.add_argument("--manifest", type=Path, required=True, help="Path to song_manifest.json.")
    parser.add_argument("--audio", type=Path, required=True, help="Path to audio file.")
    parser.add_argument("--out", type=Path, required=True, help="Output MP4 path (or directory if --keyframes-only).")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--variant", type=str, default="", help="Override visual variant via URL query.")
    parser.add_argument("--theme", type=str, default="", help="Override theme palette via URL query.")
    parser.add_argument("--max-duration", type=float, default=30.0, help="Cap render length in seconds (default 30s; 0 = uncapped).")
    parser.add_argument("--preset", type=str, default="fast", help="Encoder speed preset (veryfast/fast/medium).")
    parser.add_argument("--crf", type=int, default=18, help="Video quality CRF/CQ (default: 18).")
    parser.add_argument("--hwaccel", type=str, default="auto", choices=["auto", "nvenc", "cpu"], help="H.264 encoder backend (default: auto).")
    parser.add_argument("--jpeg-quality", type=int, default=92, help="JPEG capture quality 1-100 (default: 92).")
    parser.add_argument("--no-cdp", action="store_true", help="Disable Chromium CDP fast capture and use Playwright screenshot().")
    parser.add_argument("--keyframes-only", action="store_true", help="Only capture 5 representative PNG keyframes for QA.")
    parser.add_argument("--lossless-png", action="store_true", help="Use temp PNG files instead of fast in-memory JPEG pipe.")
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        print("[error] Playwright is required: pip install playwright && playwright install chromium", file=sys.stderr)
        return 1

    if not args.keyframes_only and not shutil.which("ffmpeg"):
        print("[error] FFmpeg binary not found on PATH.", file=sys.stderr)
        return 1

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    clip_start = float(manifest["track"].get("clip_start", 0.0))
    clip_end = float(manifest["track"].get("clip_end", manifest["track"]["duration_sec"]))
    clip_duration = max(0.5, clip_end - clip_start)
    if args.max_duration > 0:
        clip_duration = min(clip_duration, args.max_duration)

    # Copy themes.json into studio dir if theme override requested
    if args.theme:
        themes_src = Path(__file__).resolve().parent.parent / "assets" / "themes.json"
        if themes_src.exists():
            shutil.copy2(themes_src, args.studio_dir / "themes.json")

    server, port = start_static_server(args.studio_dir)
    q = ["render=1"]
    if args.variant:
        q.append(f"variant={args.variant}")
    if args.theme:
        q.append(f"theme={args.theme}")
    url = f"http://127.0.0.1:{port}/index.html?{'&'.join(q)}"

    try:
        t_start = time.perf_counter()
        with sync_playwright() as p:
            launch_args = []
            if sys.platform != "win32":
                launch_args = ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]
            browser = p.chromium.launch(headless=True, args=launch_args)
            page = browser.new_page(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_function("() => window.__LYRIC_STUDIO__ && window.__LYRIC_STUDIO__.ready === true")
            page.evaluate("() => document.fonts.ready")

            if args.keyframes_only:
                out_dir = args.out if args.out.suffix == "" else args.out.parent / "keyframes"
                out_dir.mkdir(parents=True, exist_ok=True)
                samples = [
                    ("01_scene_a", clip_start + min(1.5, clip_duration * 0.05)),
                    ("02_scene_b", clip_start + clip_duration * 0.16),
                    ("03_scene_c", clip_start + clip_duration * 0.32),
                    ("04_scene_d", clip_start + clip_duration * 0.58),
                    ("05_scene_e", clip_start + clip_duration * 0.75),
                ]
                for label, t in samples:
                    page.evaluate("t => window.__LYRIC_STUDIO__.seekTo(t)", t)
                    page.screenshot(path=str(out_dir / f"{label}.png"))
                elapsed = time.perf_counter() - t_start
                print(f"Exported {len(samples)} QA keyframes in {elapsed:.2f}s -> {out_dir}", flush=True)
                browser.close()
                return 0

            total_frames = int(round(clip_duration * args.fps))
            args.out.parent.mkdir(parents=True, exist_ok=True)
            vcodec_args, vcodec_label = build_video_codec_args(args.hwaccel, args.preset, args.crf)
            print(f"[encoder] {vcodec_label} | {total_frames} frames @ {args.width}x{args.height} {args.fps}fps", flush=True)

            if args.lossless_png:
                with tempfile.TemporaryDirectory(prefix="lyric_frames_") as tmp_dir:
                    tmp_path = Path(tmp_dir)
                    for frame_idx in range(total_frames):
                        t = clip_start + (frame_idx / args.fps)
                        page.evaluate("t => window.__LYRIC_STUDIO__.seekTo(t)", t)
                        page.screenshot(path=str(tmp_path / f"frame_{frame_idx:06d}.png"))
                        if frame_idx % max(1, args.fps) == 0:
                            pct = (frame_idx / max(1, total_frames)) * 100
                            print(f"[render] {frame_idx}/{total_frames} frames ({pct:.1f}%)", flush=True)
                    browser.close()
                    ffmpeg_cmd = [
                        "ffmpeg", "-y", "-framerate", str(args.fps),
                        "-i", str(tmp_path / "frame_%06d.png"),
                        "-ss", f"{clip_start:.3f}", "-t", f"{clip_duration:.3f}",
                        "-i", str(args.audio),
                        *vcodec_args,
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest",
                        str(args.out),
                    ]
                    subprocess.run(ffmpeg_cmd, check=True)
            else:
                cdp = None
                if not args.no_cdp:
                    try:
                        cdp = page.context.new_cdp_session(page)
                    except Exception:
                        cdp = None

                ffmpeg_cmd = [
                    "ffmpeg", "-y",
                    "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(args.fps), "-i", "-",
                    "-ss", f"{clip_start:.3f}", "-t", f"{clip_duration:.3f}",
                    "-i", str(args.audio),
                    *vcodec_args,
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    str(args.out),
                ]
                proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
                assert proc.stdin is not None
                for frame_idx in range(total_frames):
                    t = clip_start + (frame_idx / args.fps)
                    page.evaluate("t => window.__LYRIC_STUDIO__.seekTo(t)", t)
                    if cdp is not None:
                        res = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": args.jpeg_quality})
                        frame_bytes = base64.b64decode(res["data"])
                    else:
                        frame_bytes = page.screenshot(type="jpeg", quality=args.jpeg_quality)
                    proc.stdin.write(frame_bytes)
                    if frame_idx % max(1, args.fps) == 0:
                        pct = (frame_idx / max(1, total_frames)) * 100
                        print(f"[render] {frame_idx}/{total_frames} frames ({pct:.1f}%)", flush=True)
                proc.stdin.close()
                ret = proc.wait()
                browser.close()
                if ret != 0:
                    raise subprocess.CalledProcessError(ret, ffmpeg_cmd)

            elapsed = max(0.001, time.perf_counter() - t_start)
            print(f"Rendered final video ({total_frames} frames in {elapsed:.2f}s, {total_frames / elapsed:.1f} fps) -> {args.out}", flush=True)
    finally:
        server.shutdown()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
