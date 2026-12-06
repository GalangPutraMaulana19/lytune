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
import os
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


def resolve_worker_count(requested: int, total_frames: int) -> int:
    """Choose safe parallel Chromium worker count."""
    if total_frames < 90:
        return 1
    if requested > 0:
        return min(requested, max(1, total_frames // 30))
    cpus = os.cpu_count() or 2
    if cpus >= 6 and total_frames >= 600:
        return min(6, cpus)
    return max(2, min(4, cpus))


def _launch_chromium(playwright_obj: Any, launch_args: list[str], channel: str = "") -> Any:
    """Launch Chromium preferring exact channel (e.g. 'chromium' full binary) with safe fallbacks."""
    trials = [channel] if channel else ["", "chromium", "chrome"]
    last_err: Exception | None = None
    for ch in trials:
        try:
            kwargs: dict[str, Any] = {"headless": True, "args": launch_args}
            if ch:
                kwargs["channel"] = ch
            return playwright_obj.chromium.launch(**kwargs)
        except Exception as exc:
            last_err = exc
    raise last_err if last_err is not None else RuntimeError("Failed to launch Chromium.")


def select_chromium_launch_args(playwright_obj: Any, gl_pref: str = "auto") -> tuple[list[str], str, str]:
    """Probe headless Chromium GPU Vulkan/EGL rasterization on Linux NVIDIA hosts with safe CPU fallback."""
    base_args: list[str] = []
    if sys.platform != "win32":
        base_args = ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]

    if gl_pref == "cpu" or sys.platform == "win32" or not shutil.which("nvidia-smi"):
        return base_args, "cpu-raster", ""

    if sys.platform.startswith("linux"):
        if Path("/usr/lib64-nvidia").exists():
            ld_cur = os.environ.get("LD_LIBRARY_PATH", "")
            if "/usr/lib64-nvidia" not in ld_cur.split(":"):
                os.environ["LD_LIBRARY_PATH"] = f"/usr/lib64-nvidia:{ld_cur}" if ld_cur else "/usr/lib64-nvidia"
        if "VK_ICD_FILENAMES" not in os.environ:
            try:
                colab_lib = Path("/usr/lib64-nvidia/libGLX_nvidia.so.0")
                if (
                    colab_lib.exists()
                    and not Path("/usr/share/vulkan/icd.d/nvidia_icd.json").exists()
                    and not Path("/etc/vulkan/icd.d/nvidia_icd.json").exists()
                ):
                    icd_path = Path("/tmp/lytune_nvidia_icd.json")
                    icd_path.write_text(
                        json.dumps(
                            {
                                "file_format_version": "1.0.0",
                                "ICD": {
                                    "library_path": str(colab_lib),
                                    "api_version": "1.3",
                                },
                            }
                        ),
                        encoding="utf-8",
                    )
                    os.environ["VK_ICD_FILENAMES"] = str(icd_path)
            except Exception:
                pass

    vulkan_cands = [
        ("gpu-vulkan", ["--use-gl=angle", "--use-angle=vulkan", "--enable-features=Vulkan", "--enable-webgl", "--enable-gpu-rasterization", "--ignore-gpu-blocklist"]),
        ("gpu-vulkan", ["--use-gl=vulkan", "--enable-features=Vulkan", "--enable-webgl", "--enable-gpu-rasterization", "--ignore-gpu-blocklist"]),
    ]
    egl_cands = [
        ("gpu-egl", ["--use-gl=angle", "--use-angle=gl-egl", "--enable-webgl", "--enable-gpu-rasterization", "--ignore-gpu-blocklist"]),
        ("gpu-egl", ["--use-gl=egl", "--enable-webgl", "--enable-gpu-rasterization", "--ignore-gpu-blocklist"]),
    ]
    if gl_pref == "vulkan":
        gpu_candidates = vulkan_cands
    elif gl_pref == "egl":
        gpu_candidates = egl_cands
    else:
        gpu_candidates = vulkan_cands + egl_cands

    for tag, cand in gpu_candidates:
        probe_args = base_args + cand
        for ch in ("chromium", ""):
            browser = None
            try:
                browser = _launch_chromium(playwright_obj, probe_args, channel=ch)
                page = browser.new_page(viewport={"width": 128, "height": 128})
                page.set_content("<canvas id='c' width='64' height='64'></canvas>")
                renderer = page.evaluate(
                    """() => {
                        const c = document.getElementById('c');
                        const gl = c.getContext('webgl2') || c.getContext('webgl');
                        if (!gl) return '';
                        const dbg = gl.getExtension('WEBGL_debug_renderer_info');
                        return dbg ? String(gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) || '') : String(gl.getParameter(gl.RENDERER) || '');
                    }"""
                )
                shot = page.screenshot(type="jpeg", quality=60)
                browser.close()
                browser = None
                low = (renderer or "").lower()
                is_sw = any(k in low for k in ("swiftshader", "llvmpipe", "softpipe", "microsoft basic"))
                if renderer and not is_sw and len(shot) > 100:
                    ch_lbl = f" [{ch or 'headless-shell'}]"
                    return probe_args, f"{tag} ({renderer[:42]}){ch_lbl}", ch
            except Exception:
                if browser is not None:
                    try:
                        browser.close()
                    except Exception:
                        pass
    return base_args, "cpu-raster", ""


def _render_frame_slice(
    playwright_obj: Any,
    url: str,
    width: int,
    height: int,
    fps: int,
    clip_start: float,
    start_frame: int,
    end_frame: int,
    ffmpeg_cmd: list[str],
    launch_args: list[str],
    jpeg_quality: int,
    no_cdp: bool,
    progress_cb: Any = None,
    chrome_channel: str = "",
) -> None:
    """Render frames [start_frame, end_frame) in a single Chromium instance piped to FFmpeg."""
    browser = _launch_chromium(playwright_obj, launch_args, channel=chrome_channel)
    try:
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_function("() => window.__LYRIC_STUDIO__ && window.__LYRIC_STUDIO__.ready === true")
        page.evaluate("() => document.fonts.ready")

        cdp = None
        if not no_cdp:
            try:
                cdp = page.context.new_cdp_session(page)
            except Exception:
                cdp = None

        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None
        tick_every = max(1, min(fps, 15))
        since_tick = 0
        for frame_idx in range(start_frame, end_frame):
            t = clip_start + (frame_idx / fps)
            page.evaluate("t => window.__LYRIC_STUDIO__.seekTo(t)", t)
            if cdp is not None:
                res = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": jpeg_quality})
                frame_bytes = base64.b64decode(res["data"])
            else:
                frame_bytes = page.screenshot(type="jpeg", quality=jpeg_quality)
            proc.stdin.write(frame_bytes)
            since_tick += 1
            if since_tick >= tick_every:
                if progress_cb is not None:
                    progress_cb(since_tick)
                since_tick = 0
        if since_tick > 0 and progress_cb is not None:
            progress_cb(since_tick)
        proc.stdin.close()
        err_bytes = proc.stderr.read() if proc.stderr is not None else b""
        ret = proc.wait()
        if ret != 0:
            err_txt = err_bytes.decode("utf-8", errors="ignore").strip()
            raise RuntimeError(f"FFmpeg pipe failed ({ret}): {err_txt[-500:]}")
    finally:
        browser.close()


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
    parser.add_argument("--jpeg-quality", type=int, default=86, help="JPEG capture quality 1-100 (default: 86).")
    parser.add_argument("--chromium-gl", type=str, default="auto", choices=["auto", "vulkan", "egl", "cpu"], help="Chromium GPU raster backend probe (default: auto).")
    parser.add_argument("--fx", type=str, default="none", choices=["none", "typing-zoom", "keystroke-shake", "beat-punch", "gimbal-3d", "rec-viewfinder", "iphone-frame", "cinema-239"], help="Universal camera zoom/motion or frame overlay FX.")
    parser.add_argument("--photo", type=Path, default=None, help="Optional photo/cover image path for photo-Wrapped variants.")
    parser.add_argument("--no-cdp", action="store_true", help="Disable Chromium CDP fast capture and use Playwright screenshot().")
    parser.add_argument("--keyframes-only", action="store_true", help="Only capture 5 representative PNG keyframes for QA.")
    parser.add_argument("--lossless-png", action="store_true", help="Use temp PNG files instead of fast in-memory JPEG pipe.")
    parser.add_argument("--workers", type=int, default=0, help="Parallel Chromium worker processes (0 = auto).")
    parser.add_argument("--shard-url", type=str, default="", help=argparse.SUPPRESS)
    parser.add_argument("--shard-start", type=int, default=-1, help=argparse.SUPPRESS)
    parser.add_argument("--shard-end", type=int, default=-1, help=argparse.SUPPRESS)
    parser.add_argument("--shard-out", type=Path, default=None, help=argparse.SUPPRESS)
    parser.add_argument("--shard-clip-start", type=float, default=0.0, help=argparse.SUPPRESS)
    parser.add_argument("--chrome-args-json", type=str, default="", help=argparse.SUPPRESS)
    parser.add_argument("--chrome-channel", type=str, default="", help=argparse.SUPPRESS)
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        print("[error] Playwright is required: pip install playwright && playwright install chromium", file=sys.stderr)
        return 1

    if args.shard_out is not None and args.shard_url:
        launch_args = json.loads(args.chrome_args_json) if args.chrome_args_json else []
        shard_ff_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(args.fps), "-i", "-",
            "-c:v", "copy", str(args.shard_out),
        ]
        with sync_playwright() as p:
            _render_frame_slice(
                p,
                args.shard_url,
                args.width,
                args.height,
                args.fps,
                args.shard_clip_start,
                args.shard_start,
                args.shard_end,
                shard_ff_cmd,
                launch_args,
                args.jpeg_quality,
                args.no_cdp,
                progress_cb=lambda n: print(f"[tick] {n}", flush=True),
                chrome_channel=args.chrome_channel,
            )
        return 0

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
    if args.fx and args.fx != "none":
        q.append(f"fx={args.fx}")
    if args.photo and args.photo.exists():
        ext = args.photo.suffix.lower() or ".jpg"
        staged_photo = args.studio_dir / f"custom_photo{ext}"
        if args.photo.resolve() != staged_photo.resolve():
            shutil.copy2(args.photo, staged_photo)
        q.append(f"photo={staged_photo.name}")
    url = f"http://127.0.0.1:{port}/index.html?{'&'.join(q)}"

    try:
        t_start = time.perf_counter()
        with sync_playwright() as p:
            launch_args, chrome_mode, chrome_channel = select_chromium_launch_args(p, args.chromium_gl)

            if args.keyframes_only:
                browser = _launch_chromium(p, launch_args, channel=chrome_channel)
                page = browser.new_page(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_function("() => window.__LYRIC_STUDIO__ && window.__LYRIC_STUDIO__.ready === true")
                page.evaluate("() => document.fonts.ready")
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
            workers = 1 if args.lossless_png else resolve_worker_count(args.workers, total_frames)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            vcodec_args, vcodec_label = build_video_codec_args(args.hwaccel, args.preset, args.crf)
            print(f"[chromium] {chrome_mode} | workers={workers}", flush=True)
            print(f"[encoder] {vcodec_label} | {total_frames} frames @ {args.width}x{args.height} {args.fps}fps", flush=True)

            if args.lossless_png:
                browser = _launch_chromium(p, launch_args, channel=chrome_channel)
                page = browser.new_page(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_function("() => window.__LYRIC_STUDIO__ && window.__LYRIC_STUDIO__.ready === true")
                page.evaluate("() => document.fonts.ready")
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
            elif workers <= 1:
                ffmpeg_cmd = [
                    "ffmpeg", "-y",
                    "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(args.fps), "-i", "-",
                    "-ss", f"{clip_start:.3f}", "-t", f"{clip_duration:.3f}",
                    "-i", str(args.audio),
                    *vcodec_args,
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    str(args.out),
                ]
                done_state = [0]

                def _single_tick(delta: int) -> None:
                    done_state[0] += delta
                    pct = (done_state[0] / max(1, total_frames)) * 100
                    print(f"[render] {done_state[0]}/{total_frames} frames ({pct:.1f}%)", flush=True)

                _render_frame_slice(
                    p,
                    url,
                    args.width,
                    args.height,
                    args.fps,
                    clip_start,
                    0,
                    total_frames,
                    ffmpeg_cmd,
                    launch_args,
                    args.jpeg_quality,
                    args.no_cdp,
                    progress_cb=_single_tick,
                    chrome_channel=chrome_channel,
                )
            else:
                with tempfile.TemporaryDirectory(prefix="lytune_shards_") as shard_dir:
                    shard_root = Path(shard_dir)
                    chunk = (total_frames + workers - 1) // workers
                    shard_specs: list[tuple[int, int, int, Path]] = []
                    for sid in range(workers):
                        s0 = sid * chunk
                        s1 = min(total_frames, s0 + chunk)
                        if s0 < s1:
                            shard_specs.append((sid, s0, s1, shard_root / f"shard_{sid:02d}.mp4"))

                    chrome_json = json.dumps(launch_args)
                    procs: list[tuple[int, subprocess.Popen[str]]] = []
                    for sid, s0, s1, s_out in shard_specs:
                        w_cmd = [
                            sys.executable, str(Path(__file__).resolve()),
                            "--studio-dir", str(args.studio_dir),
                            "--manifest", str(args.manifest),
                            "--audio", str(args.audio),
                            "--out", str(args.out),
                            "--width", str(args.width),
                            "--height", str(args.height),
                            "--fps", str(args.fps),
                            "--jpeg-quality", str(args.jpeg_quality),
                            "--shard-url", url,
                            "--shard-clip-start", f"{clip_start:.6f}",
                            "--shard-start", str(s0),
                            "--shard-end", str(s1),
                            "--shard-out", str(s_out),
                            "--chrome-args-json", chrome_json,
                            "--chrome-channel", chrome_channel,
                        ]
                        if args.no_cdp:
                            w_cmd.append("--no-cdp")
                        procs.append((
                            sid,
                            subprocess.Popen(w_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1),
                        ))

                    lock = threading.Lock()
                    done_count = [0]
                    last_report = [0.0]

                    def _pump(pr: subprocess.Popen[str]) -> None:
                        assert pr.stdout is not None
                        for raw in pr.stdout:
                            line = raw.strip()
                            if line.startswith("[tick]"):
                                try:
                                    n = int(line.split()[1])
                                except Exception:
                                    n = 1
                                with lock:
                                    done_count[0] += n
                                    now = time.perf_counter()
                                    if now - last_report[0] >= 0.7 or done_count[0] >= total_frames:
                                        last_report[0] = now
                                        pct = (done_count[0] / max(1, total_frames)) * 100
                                        print(f"[render] {done_count[0]}/{total_frames} frames ({pct:.1f}%)", flush=True)

                    threads = [threading.Thread(target=_pump, args=(pr,), daemon=True) for _, pr in procs]
                    for th in threads:
                        th.start()
                    failed: list[str] = []
                    for sid, pr in procs:
                        err_txt = pr.stderr.read() if pr.stderr is not None else ""
                        rc = pr.wait()
                        if rc != 0:
                            failed.append(f"shard {sid} (exit {rc}): {err_txt.strip()[-400:]}")
                    for th in threads:
                        th.join(timeout=2)
                    if failed:
                        raise RuntimeError("Parallel render worker failed:\n" + "\n".join(failed))

                    concat_file = shard_root / "concat.txt"
                    concat_file.write_text(
                        "\n".join(f"file '{s_out.as_posix()}'" for _, _, _, s_out in shard_specs),
                        encoding="utf-8",
                    )
                    print(f"[mux] Encoding {vcodec_label} from {len(shard_specs)} shards...", flush=True)
                    mux_cmd = [
                        "ffmpeg", "-y",
                        "-f", "concat", "-safe", "0", "-i", str(concat_file),
                        "-ss", f"{clip_start:.3f}", "-t", f"{clip_duration:.3f}",
                        "-i", str(args.audio),
                        "-r", str(args.fps),
                        *vcodec_args,
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest",
                        str(args.out),
                    ]
                    mux_res = subprocess.run(mux_cmd, capture_output=True, text=True)
                    if mux_res.returncode != 0:
                        raise RuntimeError(f"Final NVENC/H264 mux failed:\n{mux_res.stderr[-800:]}")

            elapsed = max(0.001, time.perf_counter() - t_start)
            print(f"Rendered final video ({total_frames} frames in {elapsed:.2f}s, {total_frames / elapsed:.1f} fps) -> {args.out}", flush=True)
    finally:
        server.shutdown()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
