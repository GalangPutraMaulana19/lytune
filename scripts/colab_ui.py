#!/usr/bin/env python3
"""
colab_ui.py - Dark Editorial Gradio Studio for Lytune (Gradio 4/5/6 compatible).

Clean 2-column studio workspace:
  - Left rail: Audio source (Colab sidebar /content, upload, or search), visual variant/theme, clip timing & sync
  - Right stage: Compact status bar, video preview + download strip, lyric/code editor, and 5-frame QA gallery
  - Supports automatic NVIDIA NVENC GPU encoding (h264_nvenc) and live frame-by-frame progress
"""

from __future__ import annotations

import http.client
import inspect
import json
import mimetypes
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import traceback
import urllib.parse
import urllib.request
import uuid
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
WORK = Path("/content/work") if Path("/content").exists() else ROOT / "work_ui"
WORK.mkdir(parents=True, exist_ok=True)

_VARIANTS_COUNT = len(json.loads((ROOT / "assets/variants.json").read_text(encoding="utf-8")))
ALL_VARIANTS_LABEL = f"ALL ({_VARIANTS_COUNT} Variants -> ZIP)"
FX_CHOICES = ["none", "typing-zoom", "keystroke-shake", "beat-punch", "gimbal-3d", "rec-viewfinder", "iphone-frame", "cinema-239"]

_JOB_LOCK = threading.Lock()
_ACTIVE_PROCS: set[subprocess.Popen[Any]] = set()
_CANCEL_EVENT = threading.Event()


class _JobCancelledError(RuntimeError):
    """Raised when the user stops a running pipeline job from the UI."""


def _untrack_proc(proc: subprocess.Popen[Any]) -> None:
    with _JOB_LOCK:
        _ACTIVE_PROCS.discard(proc)


def _kill_proc_tree(proc: subprocess.Popen[Any]) -> None:
    """Terminate a tracked subprocess along with any child worker processes (Chromium/FFmpeg)."""
    _untrack_proc(proc)
    if proc.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
            if proc.poll() is None:
                proc.kill()
        else:
            pgid = os.getpgid(proc.pid)
            os.killpg(pgid, signal.SIGTERM)
            try:
                proc.wait(timeout=1.5)
            except Exception:
                os.killpg(pgid, signal.SIGKILL)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def _spawn_tracked(cmd: list[str], capture_only: bool = False) -> subprocess.Popen[str]:
    """Spawn a subprocess in its own process group so Stop can cancel the whole tree instantly."""
    if _CANCEL_EVENT.is_set():
        raise _JobCancelledError("Stopped by user.")
    kwargs: dict[str, Any] = {"text": True}
    if capture_only:
        kwargs["stdout"] = subprocess.PIPE
        kwargs["stderr"] = subprocess.PIPE
    else:
        kwargs["stdout"] = subprocess.PIPE
        kwargs["stderr"] = subprocess.STDOUT
        kwargs["bufsize"] = 1
    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kwargs["start_new_session"] = True
    proc = subprocess.Popen(cmd, **kwargs)
    with _JOB_LOCK:
        _ACTIVE_PROCS.add(proc)
    if _CANCEL_EVENT.is_set():
        _kill_proc_tree(proc)
        raise _JobCancelledError("Stopped by user.")
    return proc


def stop_all_active_jobs() -> int:
    """Signal cancellation and terminate all active pipeline subprocess trees."""
    _CANCEL_EVENT.set()
    with _JOB_LOCK:
        procs = list(_ACTIVE_PROCS)
        _ACTIVE_PROCS.clear()
    for p in procs:
        _kill_proc_tree(p)
    return len(procs)


def load_catalogs() -> tuple[dict[str, Any], dict[str, Any]]:
    variants = json.loads((ROOT / "assets/variants.json").read_text(encoding="utf-8"))
    themes = json.loads((ROOT / "assets/themes.json").read_text(encoding="utf-8"))
    return variants, themes


AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac"}
SKIP_DIRS = {"lytune", "work", "work_ui", "sample_data", ".git"}


def scan_sidebar_audio(base_dir: Path | None = None) -> list[str]:
    """Scan Colab left sidebar (/content, /content/audio) or local WORK for audio files."""
    if base_dir is not None:
        roots = [base_dir]
    elif Path("/content").exists():
        roots = [Path("/content"), Path("/content/audio")]
    else:
        roots = [WORK]

    found: list[Path] = []
    seen: set[Path] = set()
    for r in roots:
        if not r.exists():
            continue
        for item in r.iterdir():
            if item.is_dir():
                if item.name in SKIP_DIRS:
                    continue
                for sub in item.rglob("*"):
                    if sub.is_file() and sub.suffix.lower() in AUDIO_EXTS and not any(part in SKIP_DIRS for part in sub.parts):
                        rp = sub.resolve()
                        if rp not in seen:
                            seen.add(rp)
                            found.append(sub)
            elif item.is_file() and item.suffix.lower() in AUDIO_EXTS:
                rp = item.resolve()
                if rp not in seen:
                    seen.add(rp)
                    found.append(item)

    found.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return [str(p) for p in found]


def detect_hardware_badge() -> tuple[str, bool]:
    """Detect GPU/NVENC capability for UI status header."""
    gpu_name = ""
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=2,
        ).strip()
        if out:
            gpu_name = out.splitlines()[0].strip()
    except Exception:
        pass

    nvenc_ok = False
    if shutil.which("ffmpeg"):
        for test_preset in ("p3", "fast"):
            try:
                res = subprocess.run(
                    [
                        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.05",
                        "-c:v", "h264_nvenc", "-preset", test_preset, "-pix_fmt", "yuv420p", "-f", "null", "-",
                    ],
                    capture_output=True,
                    timeout=5,
                )
                if res.returncode == 0:
                    nvenc_ok = True
                    break
            except Exception:
                continue

    if gpu_name and nvenc_ok:
        return f"{gpu_name} · CUDA + NVENC", True
    if gpu_name:
        return f"{gpu_name} · CUDA + libx264", True
    return "CPU · int8 + libx264", False


def calc_dimensions(aspect: str, quality: str) -> tuple[int, int]:
    is_720 = quality == "720p"
    if aspect == "9:16":
        return (720, 1280) if is_720 else (1080, 1920)
    if aspect == "16:9":
        return (1280, 720) if is_720 else (1920, 1080)
    return (720, 720) if is_720 else (1080, 1080)


def manifest_to_rows(manifest: dict[str, Any]) -> list[list[Any]]:
    c0 = float(manifest["track"].get("clip_start", 0.0))
    c1 = float(manifest["track"].get("clip_end", manifest["track"]["duration_sec"]))
    rows: list[list[Any]] = []
    for ln in manifest.get("lyrics", []):
        if float(ln["end"]) > c0 and float(ln["start"]) < c1:
            diag = ln.get("diagnostic") or {}
            rows.append([
                int(ln["index"]),
                round(float(ln["start"]), 2),
                round(float(ln.get("speak_end", ln["end"])), 2),
                ln.get("text", ""),
                ln.get("code_line", ""),
                diag.get("type", ""),
                diag.get("message", ""),
            ])
    return rows


def run_step(cmd: list[str]) -> str:
    proc = _spawn_tracked(cmd, capture_only=True)
    try:
        out, err = proc.communicate()
    except BaseException:
        _kill_proc_tree(proc)
        raise
    finally:
        if proc.poll() is None:
            _kill_proc_tree(proc)
        else:
            _untrack_proc(proc)
    if _CANCEL_EVENT.is_set():
        raise _JobCancelledError("Stopped by user.")
    if proc.returncode != 0:
        msg = (err or out or "Unknown error").strip()
        raise RuntimeError(f"Command failed ({Path(cmd[1]).name}):\n{msg[-1200:]}")
    return out.strip()


def _append_log(log_lines: list[str], line: str, limit: int = 140) -> str:
    log_lines.append(line)
    if len(log_lines) > limit:
        del log_lines[: len(log_lines) - limit]
    return "\n".join(log_lines)


def stream_step(cmd: list[str], log_lines: list[str]):
    """Run subprocess, yielding live log text blocks as stdout/stderr lines arrive."""
    proc = _spawn_tracked(cmd)
    assert proc.stdout is not None
    step_lines: list[str] = []
    last_emit = 0.0
    try:
        for raw in proc.stdout:
            if _CANCEL_EVENT.is_set():
                _kill_proc_tree(proc)
                raise _JobCancelledError("Stopped by user.")
            line = raw.rstrip("\r\n")
            if not line.strip():
                continue
            step_lines.append(line)
            txt = _append_log(log_lines, line)
            now = time.perf_counter()
            if now - last_emit >= 0.35 or any(k in line for k in ("[whisper]", "[sync]", "[warn]", "[chromium]", "[encoder]", "[mux]")):
                last_emit = now
                yield txt, step_lines
        ret = proc.wait()
        if _CANCEL_EVENT.is_set():
            raise _JobCancelledError("Stopped by user.")
        if ret != 0:
            raise RuntimeError(f"Command failed ({Path(cmd[1]).name}):\n" + "\n".join(step_lines[-20:]))
        yield "\n".join(log_lines), step_lines
    finally:
        if proc.poll() is None:
            _kill_proc_tree(proc)
        else:
            _untrack_proc(proc)


def stream_prepare_project(
    input_source: str,
    local_audio: str | None,
    sidebar_audio: str | None,
    query: str,
    title: str,
    artist: str,
    custom_lrc: str,
    clip_mode: str,
    clip_duration: float,
    clip_start: float,
    clip_end: float,
    variant: str,
    theme: str,
    code_lang: str,
    aspect: str,
    whisper_sync: bool,
    whisper_model: str,
    snap_beats: bool,
    progress=None,
    log_lines: list[str] | None = None,
    photo_path: str | None = None,
):
    """Generator yielding `(done, audio_out, rows, status, log_text)` updates for Prepare step."""
    logs = log_lines if log_lines is not None else []
    media_dir = WORK / "media"
    media_dir.mkdir(parents=True, exist_ok=True)

    chosen_audio: str | None = None
    chosen_query: str = ""
    if input_source == "Upload Audio":
        chosen_audio = local_audio
    elif input_source in ("Search Audio", "Auto Search"):
        chosen_query = (query or "").strip()
    else:
        if sidebar_audio and sidebar_audio.strip() and Path(sidebar_audio.strip()).exists():
            chosen_audio = sidebar_audio.strip()
        elif local_audio:
            chosen_audio = local_audio

    if not chosen_audio and not chosen_query:
        msg = "Select an audio file from /content, upload a file, or enter a search query."
        yield True, None, [], msg, _append_log(logs, f"[idle] {msg}")
        return

    if progress is not None:
        progress(0.12, desc="1/4 Acquiring audio & metadata...")
    yield False, None, [], "1/4 Acquiring audio & metadata...", _append_log(logs, "[step 1/4] Acquiring audio & metadata...")

    acq_cmd = [sys.executable, str(ROOT / "scripts/acquire_audio.py"), "--out", str(media_dir)]
    if chosen_audio:
        acq_cmd += ["--input", str(chosen_audio)]
    if chosen_query:
        acq_cmd += ["--query", chosen_query]

    for log_txt, _ in stream_step(acq_cmd, logs):
        yield False, None, [], "1/4 Acquiring audio & metadata...", log_txt

    meta = json.loads((media_dir / "acquisition_meta.json").read_text(encoding="utf-8"))
    if not meta.get("audio_path") or not Path(meta["audio_path"]).exists():
        yield True, None, [], "Failed to resolve audio file.", _append_log(logs, "[error] Failed to resolve audio file.")
        return

    audio_path = Path(meta["audio_path"])
    lrc_path = Path(meta["lrc_path"]) if meta.get("lrc_path") else None

    if custom_lrc and custom_lrc.strip():
        lrc_path = media_dir / "custom.lrc"
        lrc_path.write_text(custom_lrc.strip(), encoding="utf-8")
        _append_log(logs, "[lrc] Using Custom LRC override.")
    elif chosen_audio and Path(chosen_audio).with_suffix(".lrc").exists():
        lrc_path = Path(chosen_audio).with_suffix(".lrc")
        _append_log(logs, f"[lrc] Using sibling LRC: {lrc_path.name}")

    lyrics_json = WORK / "lyrics_tokens.json"
    if lrc_path and lrc_path.exists():
        for log_txt, _ in stream_step([sys.executable, str(ROOT / "scripts/parse_lrc.py"), "--lrc", str(lrc_path), "--out", str(lyrics_json)], logs):
            yield False, None, [], "1/4 Parsing synced LRC...", log_txt
    elif lyrics_json.exists():
        lyrics_json.unlink()

    if progress is not None:
        progress(0.32, desc="2/4 Analyzing tempo, beats & energy...")
    yield False, None, [], "2/4 Analyzing tempo, beats & energy...", _append_log(logs, "[step 2/4] Analyzing audio beats & energy...")

    manifest_path = WORK / "song_manifest.json"
    fallback_stem = Path(chosen_audio).stem if chosen_audio else audio_path.stem
    final_title = (title or meta.get("title") or fallback_stem).strip() or fallback_stem
    final_artist = (artist or meta.get("artist") or "Unknown").strip() or "Unknown"
    manifest_variant = "vscode-cinema" if variant == ALL_VARIANTS_LABEL else variant

    an_cmd = [
        sys.executable, str(ROOT / "scripts/analyze_audio.py"),
        "--audio", str(audio_path),
        "--title", final_title,
        "--artist", final_artist,
        "--theme", theme,
        "--variant", manifest_variant,
        "--aspect", aspect,
        "--out", str(manifest_path),
    ]
    if clip_mode == "Manual":
        s0 = max(0.0, float(clip_start))
        s1 = max(s0 + 1.0, float(clip_end))
        an_cmd += ["--clip-start", str(s0), "--clip-end", str(s1)]
    elif clip_mode == "Full Track":
        an_cmd += ["--clip-duration", "0"]
    else:
        an_cmd += ["--clip-duration", str(float(clip_duration))]

    if snap_beats:
        an_cmd.append("--snap-beats")
    if lyrics_json.exists():
        an_cmd += ["--lyrics", str(lyrics_json)]

    for log_txt, _ in stream_step(an_cmd, logs):
        yield False, None, [], "2/4 Analyzing tempo, beats & energy...", log_txt

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["art_direction"].setdefault("motion", {})["code_language"] = code_lang
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    sync_msg = f"3/4 Running Whisper sync ({whisper_model})..." if whisper_sync else "3/4 Calibrating lyric timing..."
    if progress is not None:
        progress(0.55, desc=sync_msg)
    yield False, None, [], sync_msg, _append_log(logs, f"[step 3/4] {sync_msg}")

    sync_cmd = [sys.executable, str(ROOT / "scripts/sync_lyrics.py"), str(manifest_path), "--repace"]
    if whisper_sync:
        sync_cmd += ["--whisper-align", "--audio", str(audio_path), "--model", whisper_model]
    sync_lines: list[str] = []
    for log_txt, sync_lines in stream_step(sync_cmd, logs):
        yield False, None, [], sync_msg, log_txt
    for log_txt, _ in stream_step([sys.executable, str(ROOT / "scripts/validate_manifest.py"), str(manifest_path)], logs):
        yield False, None, [], "4/4 Validating manifest...", log_txt

    if progress is not None:
        progress(0.92, desc="4/4 Staging HTML5 Studio...")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    studio_dir = WORK / "studio"
    studio_dir.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "assets/templates/html-studio").glob("*"):
        shutil.copy2(f, studio_dir / f.name)
    src_photo = None
    if photo_path and Path(photo_path).exists():
        src_photo = Path(photo_path)
    elif meta.get("artwork_path") and Path(str(meta["artwork_path"])).exists():
        src_photo = Path(str(meta["artwork_path"]))
    if src_photo is not None:
        ext = src_photo.suffix.lower() or ".jpg"
        staged = studio_dir / f"custom_photo{ext}"
        shutil.copy2(src_photo, staged)
        manifest["track"]["photo_file"] = staged.name
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        _append_log(logs, f"[photo] Staged cover/photo -> {staged.name}")
    shutil.copy2(manifest_path, studio_dir / "song_manifest.json")
    shutil.copy2(audio_path, studio_dir / audio_path.name)

    c0 = manifest["track"]["clip_start"]
    c1 = manifest["track"]["clip_end"]
    bpm = manifest["audio_analysis"]["bpm"]
    n_lines = len(manifest.get("lyrics", []))
    note = ""
    if n_lines == 0 and whisper_sync:
        for ln in sync_lines:
            if "[whisper]" in ln:
                note = f" | {ln.replace('[whisper]', '').strip()}"
                break
    status = (
        f"Ready: {final_artist} - {final_title} | {bpm} BPM | {n_lines} lines | "
        f"{c0:.1f}s -> {c1:.1f}s ({c1 - c0:.1f}s){note}"
    )
    yield True, str(audio_path), manifest_to_rows(manifest), status, _append_log(logs, f"[ready] {status}")


def prepare_project(
    input_source: str,
    local_audio: str | None,
    sidebar_audio: str | None,
    query: str,
    title: str,
    artist: str,
    custom_lrc: str,
    clip_mode: str,
    clip_duration: float,
    clip_start: float,
    clip_end: float,
    variant: str,
    theme: str,
    code_lang: str,
    aspect: str,
    whisper_sync: bool,
    whisper_model: str,
    snap_beats: bool,
    progress=None,
) -> tuple[str | None, list[list[Any]], str]:
    last = (True, None, [], "No output.", "")
    for ev in stream_prepare_project(
        input_source, local_audio, sidebar_audio, query, title, artist, custom_lrc,
        clip_mode, clip_duration, clip_start, clip_end, variant, theme, code_lang, aspect,
        whisper_sync, whisper_model, snap_beats, progress=progress,
    ):
        last = ev
    return last[1], last[2], last[3]


def apply_sync_and_table(offset_sec: float, table_rows: Any) -> tuple[list[list[Any]], str]:
    manifest_path = WORK / "song_manifest.json"
    if not manifest_path.exists():
        return [], "Load an audio track first."

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    by_idx = {int(ln["index"]): ln for ln in manifest.get("lyrics", [])}

    rows_list = table_rows.values.tolist() if hasattr(table_rows, "values") else (table_rows or [])
    for r in rows_list:
        if len(r) < 7:
            continue
        try:
            idx = int(r[0])
        except Exception:
            continue
        if idx in by_idx:
            ln = by_idx[idx]
            if r[4] and str(r[4]).strip():
                ln["code_line"] = str(r[4])
            dtype = str(r[5]).strip().lower()
            dmsg = str(r[6]).strip()
            if dtype in ("ok", "err") and dmsg:
                ln["diagnostic"] = {"type": dtype, "message": dmsg}
            else:
                ln.pop("diagnostic", None)

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    if abs(float(offset_sec)) >= 0.01:
        run_step([
            sys.executable, str(ROOT / "scripts/sync_lyrics.py"),
            str(manifest_path), "--offset", str(float(offset_sec)), "--repace",
        ])

    shutil.copy2(manifest_path, WORK / "studio/song_manifest.json")
    updated = json.loads(manifest_path.read_text(encoding="utf-8"))
    return manifest_to_rows(updated), f"Saved table & offset ({offset_sec:+.2f}s)."


def _sync_studio_templates(photo_path: str | None = None) -> None:
    """Keep WORK/studio/html assets (and optional custom photo) in sync."""
    studio_dir = WORK / "studio"
    studio_dir.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "assets/templates/html-studio").glob("*"):
        if f.is_file():
            shutil.copy2(f, studio_dir / f.name)
    if photo_path and Path(photo_path).exists():
        src = Path(photo_path)
        ext = src.suffix.lower() or ".jpg"
        staged = studio_dir / f"custom_photo{ext}"
        if src.resolve() != staged.resolve():
            shutil.copy2(src, staged)
        m_path = studio_dir / "song_manifest.json"
        if m_path.exists():
            m = json.loads(m_path.read_text(encoding="utf-8"))
            m.setdefault("track", {})["photo_file"] = staged.name
            m_path.write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")


def preview_keyframes(variant: str, theme: str, aspect: str, quality: str, progress=None, fx: str = "none", photo_path: str | None = None) -> tuple[list[tuple[str, str]], str]:
    manifest_path = WORK / "studio/song_manifest.json"
    if not manifest_path.exists():
        return [], "Load an audio track first."
    _sync_studio_templates(photo_path)

    v_eff = "vscode-cinema" if variant == ALL_VARIANTS_LABEL else variant
    if progress is not None:
        progress(0.25, desc="Capturing 5 QA keyframes...")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    audio_file = WORK / "studio" / manifest["track"]["audio_file"]
    w, h = calc_dimensions(aspect, quality)
    kf_dir = WORK / "keyframes"
    if kf_dir.exists():
        shutil.rmtree(kf_dir)

    run_step([
        sys.executable, str(ROOT / "scripts/render_html_to_mp4.py"),
        "--studio-dir", str(WORK / "studio"),
        "--manifest", str(manifest_path),
        "--audio", str(audio_file),
        "--out", str(kf_dir),
        "--width", str(w), "--height", str(h),
        "--variant", v_eff, "--theme", theme, "--fx", fx,
        "--keyframes-only",
    ])
    images = [(str(p), p.stem) for p in sorted(kf_dir.glob("*.png"))]
    return images, f"5 QA keyframes ready ({v_eff} / {theme} / fx={fx} @ {w}x{h})."


def _render_single_variant_stream(
    manifest_path: Path,
    audio_file: Path,
    out_mp4: Path,
    w: int,
    h: int,
    fps: int,
    preset: str,
    variant_id: str,
    theme: str,
    dur: float,
    log_lines: list[str],
    progress=None,
    pct_offset: float = 0.0,
    pct_span: float = 1.0,
    label_prefix: str = "",
    fx: str = "none",
):
    cmd = [
        sys.executable, str(ROOT / "scripts/render_html_to_mp4.py"),
        "--studio-dir", str(WORK / "studio"),
        "--manifest", str(manifest_path),
        "--audio", str(audio_file),
        "--out", str(out_mp4),
        "--width", str(w), "--height", str(h),
        "--fps", str(int(fps)),
        "--preset", preset,
        "--hwaccel", "auto",
        "--workers", "0",
        "--max-duration", "0",
        "--variant", variant_id, "--theme", theme, "--fx", fx,
    ]
    proc = _spawn_tracked(cmd)
    assert proc.stdout is not None
    tail: list[str] = []
    enc_label = "auto"
    chrome_label = ""
    frame_re = re.compile(r"\[render\]\s+(\d+)/(\d+)\s+frames\s+\(([\d.]+)%\)")
    last_yield = 0.0
    try:
        for raw_line in proc.stdout:
            if _CANCEL_EVENT.is_set():
                _kill_proc_tree(proc)
                raise _JobCancelledError("Stopped by user.")
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                continue
            tail.append(line)
            if len(tail) > 25:
                tail.pop(0)
            log_txt = _append_log(log_lines, line)
            if line.startswith("[chromium]"):
                chrome_label = line.replace("[chromium]", "").strip()
            elif line.startswith("[encoder]"):
                enc_label = line.replace("[encoder]", "").split("|")[0].strip()
            elif line.startswith("[mux]"):
                if progress is not None:
                    progress(min(0.99, pct_offset + pct_span * 0.96), desc=f"{label_prefix}Muxing ({enc_label})...")
                yield f"{label_prefix}Muxing ({enc_label})...", log_txt, chrome_label, enc_label
                continue
            m = frame_re.search(line)
            now = time.perf_counter()
            if m:
                frac = min(0.95, max(0.02, float(m.group(3)) / 100.0))
                tag = f"{chrome_label} · {enc_label}" if chrome_label else enc_label
                st = f"{label_prefix}Rendering ({tag}) {m.group(1)}/{m.group(2)} frames ({m.group(3)}%)"
                if progress is not None:
                    progress(pct_offset + pct_span * frac, desc=st)
                if now - last_yield >= 0.45:
                    last_yield = now
                    yield st, log_txt, chrome_label, enc_label
            elif now - last_yield >= 0.45 or any(k in line for k in ("[chromium]", "[encoder]", "Rendered")):
                last_yield = now
                yield f"{label_prefix}{line}", log_txt, chrome_label, enc_label

        ret = proc.wait()
        if _CANCEL_EVENT.is_set():
            raise _JobCancelledError("Stopped by user.")
        if ret != 0:
            raise RuntimeError("Render MP4 failed:\n" + "\n".join(tail[-15:]))
        return "\n".join(log_lines), chrome_label, enc_label
    finally:
        if proc.poll() is None:
            _kill_proc_tree(proc)
        else:
            _untrack_proc(proc)


def stream_render_mp4(
    variant: str,
    theme: str,
    aspect: str,
    quality: str,
    fps: int,
    preset: str = "veryfast",
    progress=None,
    log_lines: list[str] | None = None,
    fx: str = "none",
    photo_path: str | None = None,
):
    """Generator yielding `(done, vid_preview, dl_file, status, log_text)` for single or ALL variants."""
    logs = log_lines if log_lines is not None else []
    manifest_path = WORK / "studio/song_manifest.json"
    if not manifest_path.exists():
        msg = "Load an audio track first."
        yield True, None, None, msg, _append_log(logs, f"[idle] {msg}")
        return
    _sync_studio_templates(photo_path)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    audio_file = WORK / "studio" / manifest["track"]["audio_file"]
    c0 = float(manifest["track"].get("clip_start", 0.0))
    c1 = float(manifest["track"].get("clip_end", manifest["track"]["duration_sec"]))
    dur = max(1.0, c1 - c0)
    w, h = calc_dimensions(aspect, quality)

    if variant == ALL_VARIANTS_LABEL:
        variants, _ = load_catalogs()
        all_vars = list(variants.keys())
        batch_dir = WORK / "batch_all"
        if batch_dir.exists():
            shutil.rmtree(batch_dir)
        batch_dir.mkdir(parents=True, exist_ok=True)
        out_files: list[Path] = []
        last_tag = ""
        n_total = len(all_vars)
        yield False, None, None, f"Starting batch render {n_total} variants ({dur:.0f}s @ {w}x{h} {fps}fps)...", _append_log(
            logs, f"[batch] Rendering ALL {n_total} variants | theme={theme} | {dur:.1f}s @ {w}x{h} {fps}fps"
        )
        for idx, vid_id in enumerate(all_vars):
            if _CANCEL_EVENT.is_set():
                raise _JobCancelledError("Stopped by user.")
            out_mp4 = batch_dir / f"{idx + 1:02d}_{vid_id}.mp4"
            pref = f"[{idx + 1}/{n_total} {vid_id}] "
            log_txt = _append_log(logs, f"[batch {idx + 1}/{n_total}] Rendering {vid_id}...")
            yield False, None, None, f"{pref}Starting...", log_txt
            gen = _render_single_variant_stream(
                manifest_path, audio_file, out_mp4, w, h, fps, preset, vid_id, theme, dur,
                logs, progress=progress, pct_offset=idx / n_total, pct_span=1.0 / n_total, label_prefix=pref, fx=fx,
            )
            chrome_lbl, enc_lbl = "", ""
            try:
                while True:
                    st, log_txt, chrome_lbl, enc_lbl = next(gen)
                    yield False, (str(out_files[0]) if out_files else None), None, st, log_txt
            except StopIteration as stop:
                log_txt, chrome_lbl, enc_lbl = stop.value
            last_tag = f"{chrome_lbl} · {enc_lbl}" if chrome_lbl else enc_lbl
            out_files.append(out_mp4)
            yield False, str(out_files[0]), None, f"Completed {idx + 1}/{n_total}: {vid_id}", log_txt

        zip_path = WORK / f"lytune_all_{n_total}variants_{theme}_{int(round(dur))}s.zip"
        yield False, str(out_files[0]), None, "Packaging ZIP...", _append_log(logs, f"[zip] Packaging {n_total} MP4 files -> {zip_path.name}")
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
            for p in out_files:
                zf.write(p, arcname=p.name)
        size_mb = zip_path.stat().st_size / 1_000_000
        done_msg = f"Done ALL {n_total} variants ({last_tag}): {zip_path.name} ({size_mb:.2f} MB, {dur:.1f}s @ {fps}fps)"
        yield True, str(out_files[0]), str(zip_path), done_msg, _append_log(logs, f"[done] {done_msg}")
        return

    out_mp4 = WORK / f"lytune_{variant}_{theme}_{int(round(dur))}s.mp4"
    if progress is not None:
        progress(0.05, desc=f"Starting render {dur:.0f}s @ {w}x{h} {fps}fps...")
    yield False, None, None, f"Starting render {dur:.0f}s @ {w}x{h} {fps}fps...", _append_log(
        logs, f"[start] {variant} / {theme} | {dur:.1f}s @ {w}x{h} {fps}fps | preset={preset}"
    )
    gen = _render_single_variant_stream(
        manifest_path, audio_file, out_mp4, w, h, fps, preset, variant, theme, dur, logs, progress=progress, fx=fx
    )
    chrome_lbl, enc_lbl, log_txt = "", "auto", "\n".join(logs)
    try:
        while True:
            st, log_txt, chrome_lbl, enc_lbl = next(gen)
            yield False, None, None, st, log_txt
    except StopIteration as stop:
        log_txt, chrome_lbl, enc_lbl = stop.value

    size_mb = out_mp4.stat().st_size / 1_000_000
    full_tag = f"{chrome_lbl} · {enc_lbl}" if chrome_lbl else enc_lbl
    done_msg = f"Done ({full_tag}): {out_mp4.name} ({size_mb:.2f} MB, {dur:.1f}s @ {fps}fps)"
    yield True, str(out_mp4), str(out_mp4), done_msg, _append_log(logs, f"[done] {done_msg}")


def render_mp4(
    variant: str,
    theme: str,
    aspect: str,
    quality: str,
    fps: int,
    preset: str = "veryfast",
    progress=None,
    fx: str = "none",
) -> tuple[str | None, str | None, str]:
    last = (True, None, None, "No output.", "")
    for ev in stream_render_mp4(variant, theme, aspect, quality, fps, preset=preset, progress=progress, fx=fx):
        last = ev
    return last[1], last[2], last[3]


class _HttpStatusError(RuntimeError):
    def __init__(self, status: int, body: str) -> None:
        self.status = status
        super().__init__(f"HTTP {status}: {body[:200]}")


def _python_stream_multipart(
    url: str,
    fields: dict[str, str],
    file_field: str,
    file_path: Path,
    timeout: int = 300,
) -> str:
    """Stream multipart/form-data upload in 256 KB chunks via stdlib http.client (zero full-file RAM buffer)."""
    parsed = urllib.parse.urlsplit(url)
    boundary = f"----LytuneBoundary{uuid.uuid4().hex}"
    pre_chunks: list[bytes] = []
    for k, v in fields.items():
        pre_chunks.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8")
        )
    ctype = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    file_header = (
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"{file_field}\"; filename=\"{file_path.name}\"\r\n"
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode("utf-8")
    tail = f"\r\n--{boundary}--\r\n".encode("utf-8")

    prefix = b"".join(pre_chunks) + file_header
    total_len = len(prefix) + file_path.stat().st_size + len(tail)
    path_q = parsed.path or "/"
    if parsed.query:
        path_q = f"{path_q}?{parsed.query}"

    conn: http.client.HTTPConnection = (
        http.client.HTTPSConnection(parsed.netloc, timeout=timeout)
        if parsed.scheme == "https"
        else http.client.HTTPConnection(parsed.netloc, timeout=timeout)
    )
    try:
        conn.putrequest("POST", path_q)
        conn.putheader("Content-Type", f"multipart/form-data; boundary={boundary}")
        conn.putheader("Content-Length", str(total_len))
        conn.putheader("User-Agent", "LytuneStudio/1.0 (+https://github.com/josskixg/lytune)")
        conn.endheaders()
        conn.send(prefix)
        with file_path.open("rb") as fh:
            while True:
                buf = fh.read(262144)
                if not buf:
                    break
                conn.send(buf)
        conn.send(tail)
        resp = conn.getresponse()
        body = resp.read().decode("utf-8", errors="replace").strip()
        if resp.status >= 400:
            raise _HttpStatusError(resp.status, body)
        return body
    finally:
        conn.close()


def _multipart_upload(
    url: str,
    fields: dict[str, str],
    file_field: str,
    file_path: Path,
    timeout: int = 300,
) -> str:
    """Stream multipart upload via curl when available (zero RAM bloat), else stdlib chunked http.client."""
    curl_bin = shutil.which("curl")
    if curl_bin:
        cmd = [
            curl_bin, "-sS", "-L", "--max-time", str(timeout),
            "-w", "\n%{http_code}",
            "-A", "LytuneStudio/1.0 (+https://github.com/josskixg/lytune)",
        ]
        for k, v in fields.items():
            cmd += ["-F", f"{k}={v}"]
        cmd += ["-F", f"{file_field}=@{str(file_path)}", url]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            lines = res.stdout.rstrip().rsplit("\n", 1)
            body = lines[0].strip() if len(lines) == 2 else res.stdout.strip()
            try:
                code = int(lines[1].strip()) if len(lines) == 2 else 200
            except ValueError:
                code = 200
            if code >= 400:
                raise _HttpStatusError(code, body)
            return body
    return _python_stream_multipart(url, fields, file_field, file_path, timeout=timeout)


def upload_to_temp_filebox(
    file_path: str | Path | None,
    expiry: str = "24h",
    endpoints: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Upload rendered MP4/ZIP to a temporary public file host with 413-aware routing (Litterbox / Gofile / tmpfiles / 0x0.st)."""
    if not file_path:
        return "", "No rendered MP4 yet. Render a video first."
    p = Path(file_path)
    if not p.exists():
        return "", f"File not found: {p}"

    valid_expiry = expiry if expiry in {"1h", "12h", "24h", "72h"} else "24h"
    size_mb = p.stat().st_size / (1024 * 1024)
    eps = {
        "litterbox": "https://litterbox.catbox.moe/resources/internals/api.php",
        "gofile": "https://upload.gofile.io/uploadfile",
        "tmpfiles": "https://tmpfiles.org/api/v1/upload",
        "0x0": "https://0x0.st",
        **(endpoints or {}),
    }
    errors: list[str] = []

    def _note_err(host: str, exc: Exception) -> None:
        if isinstance(exc, _HttpStatusError) and exc.status == 413:
            print(f"[warn] {host} returned HTTP 413 (file too large); switching host...", flush=True)
        errors.append(f"{host}: {exc}")

    # 1. Litterbox (up to ~1 GB temporary box)
    if size_mb <= 990:
        try:
            out = _multipart_upload(eps["litterbox"], {"reqtype": "fileupload", "time": valid_expiry}, "fileToUpload", p)
            if out.startswith("https://") or out.startswith("http://"):
                return out, f"Uploaded to Litterbox ({valid_expiry}, {size_mb:.1f} MB): {out}"
            errors.append(f"litterbox: {out[:120]}")
        except Exception as exc:
            _note_err("litterbox", exc)

    # 2. Gofile (unlimited size temp file box)
    try:
        raw = _multipart_upload(eps["gofile"], {}, "file", p, timeout=600)
        payload = json.loads(raw)
        url = str((payload.get("data") or {}).get("downloadPage") or "").strip()
        if url.startswith("http"):
            return url, f"Uploaded to Gofile ({size_mb:.1f} MB): {url}"
        errors.append(f"gofile: {raw[:120]}")
    except Exception as exc:
        _note_err("gofile", exc)

    # 3. tmpfiles.org fallback (100 MB cap)
    if size_mb <= 95:
        try:
            raw = _multipart_upload(eps["tmpfiles"], {}, "file", p)
            payload = json.loads(raw)
            url = str((payload.get("data") or {}).get("url") or "").strip()
            if url.startswith("http"):
                direct = url.replace("tmpfiles.org/", "tmpfiles.org/dl/", 1)
                return direct, f"Uploaded to tmpfiles.org: {direct}"
            errors.append(f"tmpfiles: {raw[:120]}")
        except Exception as exc:
            _note_err("tmpfiles", exc)

    # 4. 0x0.st fallback (512 MiB cap)
    if size_mb <= 480:
        try:
            out = _multipart_upload(eps["0x0"], {"expires": "24"}, "file", p)
            if out.startswith("http"):
                return out, f"Uploaded to 0x0.st: {out}"
            errors.append(f"0x0.st: {out[:120]}")
        except Exception as exc:
            _note_err("0x0.st", exc)

    raise RuntimeError("Temp File Box upload failed (" + "; ".join(errors) + ")")


def search_audio_preview(query: str) -> tuple[str | None, str, str, str]:
    """Quickly search audio + LRC metadata via acquire_audio.py for preview before rendering."""
    q = (query or "").strip()
    if not q:
        return None, "", "", "Enter a search query like 'Hindia - Evaluasi'."
    media_dir = WORK / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    run_step([sys.executable, str(ROOT / "scripts/acquire_audio.py"), "--out", str(media_dir), "--query", q])
    meta = json.loads((media_dir / "acquisition_meta.json").read_text(encoding="utf-8"))
    audio_p = meta.get("audio_path")
    found_title = (meta.get("title") or "").strip()
    found_artist = (meta.get("artist") or "").strip()
    has_lrc = bool(meta.get("lrc_path") and Path(meta["lrc_path"]).exists())
    src = meta.get("source") or "search"
    if not audio_p or not Path(audio_p).exists():
        return None, found_title, found_artist, f"No downloadable audio found for '{q}'."
    lrc_note = "LRC found" if has_lrc else "no LRC (Whisper will transcribe)"
    return str(audio_p), found_title, found_artist, f"Found ({src}, {lrc_note}): {found_artist or 'Unknown'} - {found_title or q}"


def one_click_load_and_render(
    input_source: str,
    local_audio: str | None,
    sidebar_audio: str | None,
    query: str,
    title: str,
    artist: str,
    custom_lrc: str,
    clip_mode: str,
    clip_duration: float,
    clip_start: float,
    clip_end: float,
    variant: str,
    theme: str,
    code_lang: str,
    aspect: str,
    quality: str,
    fps: int,
    preset: str,
    whisper_sync: bool,
    whisper_model: str,
    snap_beats: bool,
    progress=None,
) -> tuple[str | None, list[list[Any]], str, str | None, str | None]:
    audio_out, rows, prep_msg = prepare_project(
        input_source, local_audio, sidebar_audio, query, title, artist, custom_lrc,
        clip_mode, clip_duration, clip_start, clip_end, variant, theme, code_lang, aspect,
        whisper_sync, whisper_model, snap_beats, progress=progress,
    )
    if not audio_out:
        return None, rows, prep_msg, None, None
    vid, dl, ren_msg = render_mp4(variant, theme, aspect, quality, fps, preset=preset, progress=progress)
    return audio_out, rows, f"{prep_msg}  |  {ren_msg}", vid, dl


STUDIO_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700&family=IBM+Plex+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root, body, .gradio-container {
  background: #070a0f !important;
  color: #e2e8f0 !important;
  font-family: "IBM Plex Sans", system-ui, sans-serif !important;
}
.gradio-container {
  max-width: 1320px !important;
  margin: 0 auto !important;
  padding: 16px 24px 28px !important;
}

/* Top studio header bar */
.lyt-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 18px;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 12px;
  background: #0c1119;
  margin-bottom: 16px;
}
.lyt-brand { display: flex; align-items: center; gap: 12px; }
.lyt-brand svg { width: 28px; height: 28px; flex-shrink: 0; }
.lyt-title {
  font-family: "Bricolage Grotesque", system-ui, sans-serif;
  font-size: 18px; font-weight: 700; color: #f8fafc; letter-spacing: -0.02em;
}
.lyt-meta { font-family: "JetBrains Mono", monospace; font-size: 11.5px; color: #94a3b8; }
.lyt-hw {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 12px; border-radius: 999px;
  background: #111824; border: 1px solid rgba(148, 163, 184, 0.22);
  font-family: "JetBrains Mono", monospace; font-size: 11.5px; color: #cbd5e1;
}
.lyt-dot { width: 7px; height: 7px; border-radius: 50%; background: #38bdf8; }
.lyt-dot.gpu { background: #4ade80; }

/* Two seamless studio rails (strip nested Gradio box clutter) */
.lyt-rail {
  background: #0c1119 !important;
  border: 1px solid rgba(148, 163, 184, 0.16) !important;
  border-radius: 14px !important;
  padding: 18px !important;
  gap: 12px !important;
}
.lyt-rail .form,
.lyt-rail .block:not(.lyt-keep-box),
.lyt-rail .gr-box {
  border: none !important;
  background: transparent !important;
  box-shadow: none !important;
}
.lyt-rail .block { padding: 2px 0 !important; }
.lyt-rail .wrap,
.lyt-rail .wrap-inner,
.lyt-rail .secondary-wrap,
.lyt-rail input:not([type="radio"]):not([type="checkbox"]),
.lyt-rail select,
.lyt-rail textarea {
  background: #101723 !important;
  border-color: rgba(148, 163, 184, 0.24) !important;
  color: #f1f5f9 !important;
  border-radius: 9px !important;
  transition: border-color 0.16s ease, box-shadow 0.16s ease, background 0.16s ease !important;
}
.lyt-rail .wrap:focus-within,
.lyt-rail input:not([type="radio"]):not([type="checkbox"]):focus,
.lyt-rail select:focus,
.lyt-rail textarea:focus {
  border-color: #38bdf8 !important;
  box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.22) !important;
}
.lyt-rail ul.options {
  background: #0c121c !important;
  border: 1px solid rgba(56, 189, 248, 0.28) !important;
  border-radius: 10px !important;
  box-shadow: 0 18px 42px rgba(0, 0, 0, 0.68) !important;
  padding: 4px !important;
  scrollbar-width: thin;
  scrollbar-color: #334155 #0b1118;
}
.lyt-rail ul.options li.item {
  border-radius: 7px !important;
  color: #cbd5e1 !important;
  font-size: 13px !important;
  padding: 7px 10px !important;
}
.lyt-rail ul.options li.item:hover,
.lyt-rail ul.options li.item.selected {
  background: rgba(56, 189, 248, 0.16) !important;
  color: #f8fafc !important;
}
.lyt-rail input[type="radio"],
.lyt-rail input[type="checkbox"] {
  accent-color: #38bdf8 !important;
  width: 15px !important;
  height: 15px !important;
  cursor: pointer;
}
.lyt-rail [data-testid="block-info"],
.lyt-rail label:not(:has(input)) > span,
.lyt-rail .label-wrap span {
  font-family: "JetBrains Mono", monospace !important;
  font-size: 11px !important;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #94a3b8 !important;
  background: transparent !important;
  border: none !important;
  padding-left: 0 !important;
}
.lyt-rail label:has(input[type="radio"]),
.lyt-rail label:has(input[type="checkbox"]) {
  background: #111824 !important;
  border: 1px solid rgba(148, 163, 184, 0.22) !important;
  border-radius: 8px !important;
  padding: 7px 11px !important;
  gap: 8px !important;
  cursor: pointer;
}
.lyt-rail label:has(input:checked) {
  background: rgba(56, 189, 248, 0.14) !important;
  border-color: #38bdf8 !important;
}
.lyt-rail label:has(input) > span {
  font-family: "IBM Plex Sans", system-ui, sans-serif !important;
  font-size: 12.5px !important;
  text-transform: none !important;
  letter-spacing: 0 !important;
  color: #cbd5e1 !important;
  white-space: nowrap !important;
}
.lyt-rail label:has(input:checked) > span {
  color: #f8fafc !important;
  font-weight: 500 !important;
}

/* Section headers with clean SVG icons */
.lyt-sec {
  display: flex; align-items: center; gap: 8px;
  padding-top: 6px; padding-bottom: 4px;
  border-top: 1px solid rgba(148, 163, 184, 0.14);
  font-family: "JetBrains Mono", monospace;
  font-size: 11.5px; font-weight: 600; letter-spacing: 0.08em;
  text-transform: uppercase; color: #7dd3fc;
}
.lyt-sec.first { border-top: none; padding-top: 0; }
.lyt-sec svg { width: 15px; height: 15px; stroke: currentColor; fill: none; stroke-width: 2; }

/* Buttons */
.lyt-actions { align-items: flex-end !important; }
.lyt-actions button { white-space: nowrap !important; min-height: 40px !important; border-radius: 9px !important; font-weight: 600 !important; }
button.lyt-primary,
.lyt-primary button { background: #f8fafc !important; color: #06090e !important; border: 1px solid #f8fafc !important; }
button.lyt-primary:hover,
.lyt-primary button:hover { background: #7dd3fc !important; border-color: #7dd3fc !important; }
button.lyt-stop,
button.lyt-stop:focus,
.lyt-stop button,
.lyt-stop button:focus { background: rgba(239, 68, 68, 0.16) !important; color: #fca5a5 !important; border: 1px solid rgba(239, 68, 68, 0.48) !important; }
button.lyt-stop:hover,
button.lyt-stop:active,
.lyt-stop button:hover,
.lyt-stop button:active { background: #dc2626 !important; color: #ffffff !important; border-color: #ef4444 !important; }
.lyt-status textarea {
  font-family: "JetBrains Mono", monospace !important;
  font-size: 12px !important;
  background: #070a0f !important;
  border: 1px solid rgba(148, 163, 184, 0.18) !important;
  color: #cbd5e1 !important;
  border-radius: 8px !important;
  padding: 10px 12px !important;
}
.lyt-log textarea {
  font-family: "JetBrains Mono", monospace !important;
  font-size: 11.5px !important;
  line-height: 1.45 !important;
  background: #05080d !important;
  border: 1px solid rgba(56, 189, 248, 0.18) !important;
  color: #93c5fd !important;
  border-radius: 8px !important;
  padding: 10px 12px !important;
}
.lyt-media {
  background: #070a0f !important;
  border: 1px solid rgba(148, 163, 184, 0.16) !important;
  border-radius: 10px !important;
  padding: 6px !important;
}
.lyt-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  min-height: 360px;
  padding: 28px 24px;
  background: radial-gradient(circle at 50% 25%, rgba(56, 189, 248, 0.08), #070a0f 70%);
  border: 1px dashed rgba(148, 163, 184, 0.26);
  border-radius: 12px;
  gap: 10px;
}
.lyt-stage svg {
  width: 34px; height: 34px; stroke: #38bdf8; fill: none; stroke-width: 1.6; opacity: 0.9;
}
.lyt-stage-title {
  font-family: "Bricolage Grotesque", system-ui, sans-serif;
  font-size: 16px; font-weight: 600; color: #f8fafc;
}
.lyt-stage-sub {
  font-size: 13px; color: #94a3b8; max-width: 420px; line-height: 1.5;
}
.lyt-stage-steps {
  display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 8px;
}
.lyt-stage-pill {
  font-family: "JetBrains Mono", monospace; font-size: 11px; color: #cbd5e1;
  background: #111824; border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 999px; padding: 5px 10px;
}
footer { display: none !important; }
"""


def get_studio_theme():
    import gradio as gr  # type: ignore

    return gr.themes.Base(
        primary_hue="sky",
        neutral_hue="slate",
    ).set(
        body_background_fill="#070a0f",
        body_text_color="#e2e8f0",
        block_background_fill="#0c1119",
        block_border_width="0px",
        block_label_background_fill="#0c1119",
        block_label_text_color="#94a3b8",
        input_background_fill="#111824",
        input_border_color="rgba(148, 163, 184, 0.22)",
        button_primary_background_fill="#f8fafc",
        button_primary_background_fill_hover="#7dd3fc",
        button_primary_text_color="#06090e",
        button_secondary_background_fill="#111824",
        button_secondary_text_color="#e2e8f0",
    )


def _brand_svg() -> str:
    svg_path = ROOT / "docs/brand/lytune-mark.svg"
    if svg_path.exists():
        return svg_path.read_text(encoding="utf-8")
    return ""


def build_app():
    import gradio as gr  # type: ignore

    variants, themes = load_catalogs()
    variant_choices = list(variants.keys())
    theme_choices = list(themes.keys())
    sidebar_choices = scan_sidebar_audio()
    default_sidebar = sidebar_choices[0] if sidebar_choices else None
    hw_label, has_gpu = detect_hardware_badge()

    launch_params = inspect.signature(gr.Blocks.launch).parameters
    blocks_kwargs: dict[str, Any] = {"title": "Lytune Studio"}
    if "theme" not in launch_params:
        blocks_kwargs["theme"] = get_studio_theme()
        blocks_kwargs["css"] = STUDIO_CSS

    with gr.Blocks(**blocks_kwargs) as demo:
        gr.HTML(
            f"""
            <div class="lyt-topbar">
              <div class="lyt-brand">
                {_brand_svg()}
                <div>
                  <div class="lyt-title">Lytune Studio</div>
                  <div class="lyt-meta">{len(variant_choices)} variants · {len(theme_choices)} themes · code-lyric renderer</div>
                </div>
              </div>
              <div class="lyt-hw">
                <span class="lyt-dot {'gpu' if has_gpu else ''}"></span>
                <span>{hw_label}</span>
              </div>
            </div>
            """
        )

        with gr.Row(equal_height=False):
            # LEFT RAIL: Controls
            with gr.Column(scale=5, elem_classes=["lyt-rail"]):
                gr.HTML(
                    """
                    <div class="lyt-sec first">
                      <svg viewBox="0 0 24 24"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>
                      <span>01 · Audio &amp; Track Info</span>
                    </div>
                    """
                )
                input_source = gr.Radio(
                    ["Sidebar (/content)", "Upload Audio", "Search Audio"],
                    value="Sidebar (/content)",
                    show_label=False,
                )
                with gr.Row(visible=True, elem_classes=["lyt-actions"]) as row_sidebar:
                    sidebar_audio = gr.Dropdown(
                        choices=sidebar_choices,
                        value=default_sidebar,
                        allow_custom_value=True,
                        label="Colab /content path",
                        scale=4,
                    )
                    btn_refresh_sidebar = gr.Button("Refresh", scale=1, min_width=92)

                local_audio = gr.Audio(
                    label="Upload MP3 / WAV / M4A (>50 MB? Use Sidebar /content to bypass gradio.live proxy 413)",
                    type="filepath",
                    visible=False,
                )
                with gr.Row(visible=False, elem_classes=["lyt-actions"]) as row_search:
                    query = gr.Textbox(label="Search Song (Artist - Title)", value="Hindia - Evaluasi", scale=4)
                    btn_search_audio = gr.Button("Search", scale=1, min_width=92)

                with gr.Row():
                    title = gr.Textbox(label="Track Title (auto if blank)", value="", placeholder="e.g. Evaluasi / GMHX")
                    artist = gr.Textbox(label="Artist Name (auto if blank)", value="", placeholder="e.g. Hindia")

                with gr.Accordion("Photo / Cover Art & Custom LRC (optional — Wrapped, Lockscreen, Magazine, Vinyl)", open=False):
                    photo_input = gr.Image(
                        label="Upload Photo / Cover Art (leave blank to auto-use MP3 cover or aura gradient)",
                        type="filepath",
                        height=136,
                    )
                    custom_lrc = gr.Textbox(label="Paste Timed LRC", lines=3, placeholder="[00:01.00] Paste synced lyrics")

                gr.HTML(
                    """
                    <div class="lyt-sec">
                      <svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18"/><path d="M9 12h12"/></svg>
                      <span>02 · Visual &amp; Timing</span>
                    </div>
                    """
                )
                with gr.Row():
                    variant = gr.Dropdown([ALL_VARIANTS_LABEL] + variant_choices, value="vscode-cinema", label="Variant")
                    theme = gr.Dropdown(theme_choices, value="vscode-neon-tokyo", label="Theme")
                fx = gr.Dropdown(FX_CHOICES, value="none", label="Camera & Frame FX")

                clip_mode = gr.Radio(
                    ["Auto Peak", "Manual", "Full Track"],
                    value="Auto Peak",
                    label="Clip Mode",
                )
                clip_duration = gr.Slider(5, 180, value=30, step=5, label="Clip Duration (sec)", visible=True)
                with gr.Row(visible=False) as row_manual_clip:
                    clip_start = gr.Number(value=0.0, label="Start (s)")
                    clip_end = gr.Number(value=30.0, label="End (s)")

                with gr.Row():
                    code_lang = gr.Dropdown(["ts", "py", "rs", "bash"], value="ts", label="Syntax", min_width=95)
                    aspect = gr.Dropdown(["9:16", "16:9", "1:1"], value="9:16", label="Aspect", min_width=95)
                    quality = gr.Dropdown(["720p", "1080p"], value="720p", label="Quality", min_width=95)
                with gr.Row():
                    fps = gr.Dropdown([24, 30, 60], value=30, label="FPS", min_width=95)
                    preset = gr.Dropdown(["veryfast", "fast", "medium"], value="veryfast", label="Speed", min_width=95)
                    whisper_model = gr.Dropdown(["tiny", "base", "small"], value="tiny", label="Whisper", min_width=95)
                with gr.Row():
                    whisper_sync = gr.Checkbox(value=True, label="Whisper Sync")
                    snap_beats = gr.Checkbox(value=False, label="Beat-Snap")
                    auto_temp_box = gr.Checkbox(value=False, label="Temp File Box")

                gr.HTML(
                    """
                    <div class="lyt-sec">
                      <svg viewBox="0 0 24 24"><polygon points="5 3 19 12 5 21 5 3"/></svg>
                      <span>03 · Execute</span>
                    </div>
                    """
                )
                with gr.Row(elem_classes=["lyt-actions"]):
                    btn_one_click = gr.Button("Load & Render MP4", variant="primary", scale=3, elem_classes=["lyt-primary"])
                    btn_prepare = gr.Button("Load Lyrics", variant="secondary", scale=2)
                    btn_stop = gr.Button("■ Stop", variant="secondary", scale=1, min_width=86, elem_classes=["lyt-stop"])

            # RIGHT RAIL: Studio Monitor & Inspector
            with gr.Column(scale=7, elem_classes=["lyt-rail"]):
                status_box = gr.Textbox(
                    label="Pipeline Status",
                    value="Idle — select audio on the left and click Load & Render MP4.",
                    lines=1,
                    interactive=False,
                    elem_classes=["lyt-status"],
                )

                with gr.Tabs():
                    with gr.Tab("Video Preview"):
                        stage_empty = gr.HTML(
                            """
                            <div class="lyt-stage">
                              <svg viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="14" rx="2"/><polygon points="10 8 15 11 10 14 10 8"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="18" x2="12" y2="21"/></svg>
                              <div class="lyt-stage-title">Preview Monitor Ready</div>
                              <div class="lyt-stage-sub">Select an audio file on the left rail, pick a visual variant and theme, then click Load &amp; Render MP4.</div>
                              <div class="lyt-stage-steps">
                                <span class="lyt-stage-pill">1. Sidebar / Upload Audio</span>
                                <span class="lyt-stage-pill">2. Auto Peak or Full Track</span>
                                <span class="lyt-stage-pill">3. Load &amp; Render MP4</span>
                              </div>
                            </div>
                            """,
                            visible=True,
                        )
                        out_video = gr.Video(
                            label="Rendered Output",
                            show_label=False,
                            height=400,
                            visible=False,
                            elem_classes=["lyt-media"],
                        )
                        with gr.Row(elem_classes=["lyt-actions"]):
                            btn_render = gr.Button("Re-render MP4", variant="secondary", scale=2)
                            btn_qa = gr.Button("Capture 5 QA Frames", variant="secondary", scale=2)
                            btn_stop_stage = gr.Button("■ Stop Render", variant="secondary", scale=1, min_width=118, elem_classes=["lyt-stop"])
                        out_file = gr.File(label="Download Output (MP4 / ZIP)", visible=False, elem_classes=["lyt-media"])
                        with gr.Row(visible=False, elem_classes=["lyt-actions"]) as row_temp_box:
                            temp_expiry = gr.Dropdown(["1h", "12h", "24h", "72h"], value="24h", label="Retention", scale=1, min_width=95)
                            temp_url_box = gr.Textbox(label="Temp File Box URL (Litterbox / fallback)", value="", interactive=False, scale=3, placeholder="Click Send to Temp File Box after render...")
                            btn_upload_temp = gr.Button("Send to Temp File Box", variant="secondary", scale=1, min_width=155)
                        temp_link_html = gr.HTML("", visible=False)
                        audio_player = gr.Audio(label="Active Audio", interactive=False, visible=False, elem_classes=["lyt-media"])
                        last_mp4_state = gr.State(value=None)

                    with gr.Tab("Lyrics & Code"):
                        with gr.Row(elem_classes=["lyt-actions"]):
                            offset_slider = gr.Slider(-5.0, 5.0, value=0.0, step=0.05, label="Global Offset (sec)", scale=3)
                            btn_save_sync = gr.Button("Save Table & Offset", variant="secondary", scale=1)
                        lyric_table = gr.Dataframe(
                            headers=["#", "Start (s)", "Speak End (s)", "Lyric", "code_line", "Diag (ok/err)", "Diag Message"],
                            datatype=["number", "number", "number", "str", "str", "str", "str"],
                            interactive=True,
                            label="Lyric & Code Timeline",
                        )

                    with gr.Tab("QA Keyframes"):
                        qa_gallery = gr.Gallery(label="5 Representative Frames", columns=5, height=440)

                log_box = gr.Textbox(
                    label="Live Pipeline & GPU Log",
                    value="[ready] Waiting for job — [chromium], [encoder], and [whisper] hardware logs appear here live.",
                    lines=7,
                    max_lines=10,
                    interactive=False,
                    elem_classes=["lyt-log"],
                )

        def toggle_source(src: str):
            return (
                gr.update(visible=(src == "Sidebar (/content)")),
                gr.update(visible=(src == "Upload Audio")),
                gr.update(visible=(src in ("Search Audio", "Auto Search"))),
            )

        def toggle_clip(mode: str):
            return (
                gr.update(visible=(mode == "Auto Peak")),
                gr.update(visible=(mode == "Manual")),
            )

        def refresh_sidebar():
            choices = scan_sidebar_audio()
            return gr.update(choices=choices, value=(choices[0] if choices else None))

        input_source.change(toggle_source, inputs=[input_source], outputs=[row_sidebar, local_audio, row_search])
        clip_mode.change(toggle_clip, inputs=[clip_mode], outputs=[clip_duration, row_manual_clip])
        btn_refresh_sidebar.click(refresh_sidebar, inputs=None, outputs=[sidebar_audio])

        def _format_temp_html(url: str) -> str:
            if not url:
                return ""
            return (
                f'<div class="lyt-hw" style="margin-top:4px;width:100%;justify-content:space-between;">'
                f'<span style="color:#4ade80;">Temp File Box Ready</span>'
                f'<a href="{url}" target="_blank" rel="noopener" style="color:#7dd3fc;text-decoration:underline;">{url}</a>'
                f"</div>"
            )

        def ui_search_audio(q: str, cur_title: str, cur_artist: str):
            try:
                audio_p, ft, fa, msg = search_audio_preview(q)
                return (
                    gr.update(value=audio_p, visible=bool(audio_p)),
                    (cur_title.strip() or ft),
                    (cur_artist.strip() or fa),
                    msg,
                )
            except Exception as exc:
                import traceback
                traceback.print_exc()
                return gr.update(), gr.update(), gr.update(), f"Error: {exc}"

        def ui_prepare(*args, progress=gr.Progress()):
            _CANCEL_EVENT.clear()
            logs: list[str] = []
            try:
                prep_args = args[:-1]
                photo_v = args[-1]
                for done, audio_out, rows, msg, log_txt in stream_prepare_project(*prep_args, progress=progress, log_lines=logs, photo_path=photo_v):
                    if done:
                        yield gr.update(value=audio_out, visible=bool(audio_out)), rows, msg, log_txt
                    else:
                        yield gr.update(), gr.update(), msg, log_txt
            except _JobCancelledError:
                yield gr.update(), gr.update(), "Stopped by user.", _append_log(logs, "[stopped] Cancelled by user.")
            except Exception as exc:
                traceback.print_exc()
                err_txt = _append_log(logs, f"[error] {exc}")
                yield gr.update(), gr.update(), f"Error: {exc}", err_txt

        def ui_render(variant_v, theme_v, fx_v, aspect_v, quality_v, fps_v, preset_v, do_temp, expiry_v, photo_v, progress=gr.Progress()):
            _CANCEL_EVENT.clear()
            logs: list[str] = []
            try:
                final_vid, final_dl, final_msg, final_log = None, None, "", ""
                for done, vid, dl, msg, log_txt in stream_render_mp4(
                    variant_v, theme_v, aspect_v, quality_v, fps_v, preset=preset_v, progress=progress, log_lines=logs, fx=fx_v, photo_path=photo_v
                ):
                    if not done:
                        if vid:
                            yield gr.update(value=vid, visible=True), gr.update(), gr.update(visible=False), gr.update(), gr.update(), gr.update(), gr.update(), msg, log_txt
                        else:
                            yield gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), msg, log_txt
                    else:
                        final_vid, final_dl, final_msg, final_log = vid, dl, msg, log_txt

                has_out = bool(final_dl or final_vid)
                t_url = ""
                target_upload = final_dl or final_vid
                if has_out and do_temp and target_upload:
                    if progress is not None:
                        progress(0.98, desc="Uploading output to Temp File Box...")
                    final_log = _append_log(logs, f"[upload] Sending {Path(target_upload).name} to Temp File Box ({expiry_v})...")
                    yield gr.update(value=final_vid, visible=bool(final_vid)), gr.update(value=final_dl, visible=bool(final_dl)), gr.update(visible=not bool(final_vid)), gr.update(visible=has_out), "", gr.update(visible=False), target_upload, "Uploading to Temp File Box...", final_log
                    try:
                        t_url, t_msg = upload_to_temp_filebox(target_upload, expiry_v)
                        final_msg = f"{final_msg}  |  {t_msg}"
                        final_log = _append_log(logs, f"[upload] {t_msg}")
                    except Exception as up_exc:
                        final_msg = f"{final_msg}  |  Temp upload skipped ({up_exc})"
                        final_log = _append_log(logs, f"[warn] Temp upload skipped: {up_exc}")
                yield (
                    gr.update(value=final_vid, visible=bool(final_vid)),
                    gr.update(value=final_dl, visible=bool(final_dl)),
                    gr.update(visible=not bool(final_vid)),
                    gr.update(visible=has_out),
                    t_url,
                    gr.update(value=_format_temp_html(t_url), visible=bool(t_url)),
                    target_upload,
                    final_msg,
                    final_log,
                )
            except _JobCancelledError:
                yield gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), "Stopped by user.", _append_log(logs, "[stopped] Render cancelled by user.")
            except Exception as exc:
                traceback.print_exc()
                err_txt = _append_log(logs, f"[error] {exc}")
                yield gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), f"Error: {exc}", err_txt

        def ui_one_click(
            input_src_v, local_aud_v, side_aud_v, query_v, title_v, artist_v, custom_lrc_v,
            clip_mode_v, clip_dur_v, clip_s_v, clip_e_v,
            variant_v, theme_v, fx_v, code_lang_v, aspect_v, quality_v, fps_v, preset_v,
            whisper_sync_v, whisper_model_v, snap_beats_v, do_temp, expiry_v, photo_v,
            progress=gr.Progress(),
        ):
            _CANCEL_EVENT.clear()
            logs: list[str] = []
            try:
                audio_out, rows, prep_msg, log_txt = None, [], "", ""
                for done, ao, rw, pm, lt in stream_prepare_project(
                    input_src_v, local_aud_v, side_aud_v, query_v, title_v, artist_v, custom_lrc_v,
                    clip_mode_v, clip_dur_v, clip_s_v, clip_e_v,
                    variant_v, theme_v, code_lang_v, aspect_v,
                    whisper_sync_v, whisper_model_v, snap_beats_v, progress=progress, log_lines=logs, photo_path=photo_v,
                ):
                    if not done:
                        yield gr.update(), gr.update(), pm, gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), lt
                    else:
                        audio_out, rows, prep_msg, log_txt = ao, rw, pm, lt

                if not audio_out:
                    yield gr.update(), rows, prep_msg, gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), log_txt
                    return

                yield gr.update(value=audio_out, visible=True), rows, prep_msg, gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), log_txt

                final_vid, final_dl, ren_msg = None, None, ""
                for done, vid, dl, rm, lt in stream_render_mp4(
                    variant_v, theme_v, aspect_v, quality_v, fps_v, preset=preset_v, progress=progress, log_lines=logs, fx=fx_v, photo_path=photo_v
                ):
                    log_txt = lt
                    if not done:
                        yield (
                            gr.update(), gr.update(), f"{prep_msg}  |  {rm}",
                            gr.update(value=vid, visible=bool(vid)) if vid else gr.update(),
                            gr.update(), gr.update(visible=False) if vid else gr.update(),
                            gr.update(), gr.update(), gr.update(), gr.update(), lt,
                        )
                    else:
                        final_vid, final_dl, ren_msg = vid, dl, rm

                full_msg = f"{prep_msg}  |  {ren_msg}"
                has_out = bool(final_dl or final_vid)
                t_url = ""
                target_upload = final_dl or final_vid
                if has_out and do_temp and target_upload:
                    if progress is not None:
                        progress(0.98, desc="Uploading output to Temp File Box...")
                    log_txt = _append_log(logs, f"[upload] Sending {Path(target_upload).name} to Temp File Box ({expiry_v})...")
                    yield (
                        gr.update(), gr.update(), "Uploading to Temp File Box...",
                        gr.update(value=final_vid, visible=bool(final_vid)),
                        gr.update(value=final_dl, visible=bool(final_dl)),
                        gr.update(visible=not bool(final_vid)), gr.update(visible=has_out),
                        "", gr.update(visible=False), target_upload, log_txt,
                    )
                    try:
                        t_url, t_msg = upload_to_temp_filebox(target_upload, expiry_v)
                        full_msg = f"{full_msg}  |  {t_msg}"
                        log_txt = _append_log(logs, f"[upload] {t_msg}")
                    except Exception as up_exc:
                        full_msg = f"{full_msg}  |  Temp upload skipped ({up_exc})"
                        log_txt = _append_log(logs, f"[warn] Temp upload skipped: {up_exc}")
                yield (
                    gr.update(value=audio_out, visible=True),
                    rows,
                    full_msg,
                    gr.update(value=final_vid, visible=bool(final_vid)),
                    gr.update(value=final_dl, visible=bool(final_dl)),
                    gr.update(visible=not bool(final_vid)),
                    gr.update(visible=has_out),
                    t_url,
                    gr.update(value=_format_temp_html(t_url), visible=bool(t_url)),
                    target_upload,
                    log_txt,
                )
            except _JobCancelledError:
                yield gr.update(), gr.update(), "Stopped by user.", gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), _append_log(logs, "[stopped] Pipeline stopped by user.")
            except Exception as exc:
                traceback.print_exc()
                err_txt = _append_log(logs, f"[error] {exc}")
                yield gr.update(), gr.update(), f"Error: {exc}", gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), err_txt

        def ui_upload_temp(mp4_path_v, expiry_v, cur_log: str):
            logs = cur_log.splitlines() if cur_log else []
            try:
                url, msg = upload_to_temp_filebox(mp4_path_v, expiry_v)
                return url, gr.update(value=_format_temp_html(url), visible=bool(url)), msg, _append_log(logs, f"[upload] {msg}")
            except Exception as exc:
                traceback.print_exc()
                return gr.update(), gr.update(), f"Error: {exc}", _append_log(logs, f"[error] Temp upload: {exc}")

        def ui_save_sync(offset_val, table_val, cur_log: str):
            logs = cur_log.splitlines() if cur_log else []
            try:
                rows, msg = apply_sync_and_table(offset_val, table_val)
                return rows, msg, _append_log(logs, f"[sync] {msg}")
            except Exception as exc:
                traceback.print_exc()
                return gr.update(), f"Error: {exc}", _append_log(logs, f"[error] {exc}")

        def ui_qa(variant_v, theme_v, fx_v, aspect_v, quality_v, photo_v, cur_log: str):
            _CANCEL_EVENT.clear()
            logs = cur_log.splitlines() if cur_log else []
            try:
                imgs, msg = preview_keyframes(variant_v, theme_v, aspect_v, quality_v, fx=fx_v, photo_path=photo_v)
                return imgs, msg, _append_log(logs, f"[qa] {msg}")
            except _JobCancelledError:
                return gr.update(), "Stopped by user.", _append_log(logs, "[stopped] QA capture cancelled by user.")
            except Exception as exc:
                traceback.print_exc()
                return gr.update(), f"Error: {exc}", _append_log(logs, f"[error] QA: {exc}")

        def ui_stop(cur_log: str):
            logs = cur_log.splitlines() if cur_log else []
            killed = stop_all_active_jobs()
            msg = f"Stopped {killed} active process group(s)." if killed else "Stopped — no active subprocesses running."
            return msg, _append_log(logs, f"[stopped] {msg}")

        btn_search_audio.click(
            ui_search_audio,
            inputs=[query, title, artist],
            outputs=[audio_player, title, artist, status_box],
        )
        ev_prepare = btn_prepare.click(
            ui_prepare,
            inputs=[
                input_source, local_audio, sidebar_audio, query, title, artist, custom_lrc,
                clip_mode, clip_duration, clip_start, clip_end,
                variant, theme, code_lang, aspect,
                whisper_sync, whisper_model, snap_beats, photo_input,
            ],
            outputs=[audio_player, lyric_table, status_box, log_box],
        )
        ev_render = btn_render.click(
            ui_render,
            inputs=[variant, theme, fx, aspect, quality, fps, preset, auto_temp_box, temp_expiry, photo_input],
            outputs=[out_video, out_file, stage_empty, row_temp_box, temp_url_box, temp_link_html, last_mp4_state, status_box, log_box],
        )
        ev_one_click = btn_one_click.click(
            ui_one_click,
            inputs=[
                input_source, local_audio, sidebar_audio, query, title, artist, custom_lrc,
                clip_mode, clip_duration, clip_start, clip_end,
                variant, theme, fx, code_lang, aspect, quality, fps, preset,
                whisper_sync, whisper_model, snap_beats, auto_temp_box, temp_expiry, photo_input,
            ],
            outputs=[audio_player, lyric_table, status_box, out_video, out_file, stage_empty, row_temp_box, temp_url_box, temp_link_html, last_mp4_state, log_box],
        )
        btn_upload_temp.click(
            ui_upload_temp,
            inputs=[last_mp4_state, temp_expiry, log_box],
            outputs=[temp_url_box, temp_link_html, status_box, log_box],
        )
        btn_save_sync.click(ui_save_sync, inputs=[offset_slider, lyric_table, log_box], outputs=[lyric_table, status_box, log_box])
        ev_qa = btn_qa.click(ui_qa, inputs=[variant, theme, fx, aspect, quality, photo_input, log_box], outputs=[qa_gallery, status_box, log_box])

        stop_kwargs: dict[str, Any] = {
            "inputs": [log_box],
            "outputs": [status_box, log_box],
            "cancels": [ev_one_click, ev_render, ev_prepare, ev_qa],
        }
        if "queue" in inspect.signature(btn_stop.click).parameters:
            stop_kwargs["queue"] = False
        btn_stop.click(ui_stop, **stop_kwargs)
        btn_stop_stage.click(ui_stop, **stop_kwargs)

    return demo


def launch_app(**kwargs: Any):
    """Launch Gradio app with Gradio 4/5/6-safe theme & css injection."""
    app = build_app()
    launch_params = inspect.signature(app.launch).parameters
    if "theme" in launch_params:
        kwargs.setdefault("theme", get_studio_theme())
    if "css" in launch_params:
        kwargs.setdefault("css", STUDIO_CSS)
    if "allowed_paths" in launch_params:
        paths = [str(WORK)]
        if Path("/content").exists():
            paths.append("/content")
        kwargs.setdefault("allowed_paths", paths)
    if "max_file_size" in launch_params:
        kwargs.setdefault("max_file_size", "2gb")
    return app.queue().launch(**kwargs)


if __name__ == "__main__":
    launch_app(share=True, debug=False)
