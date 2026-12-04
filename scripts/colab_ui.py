#!/usr/bin/env python3
"""
colab_ui.py - Sleek Gradio Web Studio for Lytune (runs in Google Colab or locally).

Provides a real web UI instead of cramped ipywidgets:
  - Drag-and-drop MP3/WAV/M4A upload OR auto-search by Artist - Title
  - Flexible clip timing: Auto Peak (5-180s), Manual Start -> End seconds, or Full Track
  - 50 Visual Variants x 12 Color Themes, 720p/1080p, 9:16/16:9/1:1, 24/30/60 FPS
  - GPU Whisper vocal sync, offset calibration, anchor-line lock, & editable lyrics/code table
  - 5-frame QA gallery + native streaming MP4 video player & 1-click download
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
WORK = Path("/content/work") if Path("/content").exists() else ROOT / "work_ui"
WORK.mkdir(parents=True, exist_ok=True)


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
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        err = (res.stderr or res.stdout or "Unknown error").strip()
        raise RuntimeError(f"Command failed ({Path(cmd[1]).name}):\n{err[-1200:]}")
    return res.stdout.strip()


def prepare_project(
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
) -> tuple[str | None, list[list[Any]], str]:
    media_dir = WORK / "media"
    media_dir.mkdir(parents=True, exist_ok=True)

    chosen_audio = local_audio or (
        sidebar_audio.strip() if sidebar_audio and sidebar_audio.strip() and Path(sidebar_audio.strip()).exists() else None
    )

    acq_cmd = [sys.executable, str(ROOT / "scripts/acquire_audio.py"), "--out", str(media_dir)]
    if chosen_audio:
        acq_cmd += ["--input", str(chosen_audio)]
    if query and query.strip():
        acq_cmd += ["--query", query.strip()]
    if not chosen_audio and not (query and query.strip()):
        return None, [], "Masukkan file audio lokal, pilih file dari sidebar kiri Colab, atau isi pencarian lagu."

    run_step(acq_cmd)
    meta = json.loads((media_dir / "acquisition_meta.json").read_text(encoding="utf-8"))
    if not meta.get("audio_path") or not Path(meta["audio_path"]).exists():
        return None, [], "Audio gagal ditemukan otomatis. Coba upload atau pilih file MP3/WAV dari sidebar kiri."

    audio_path = Path(meta["audio_path"])
    lrc_path = Path(meta["lrc_path"]) if meta.get("lrc_path") else None

    if custom_lrc and custom_lrc.strip():
        lrc_path = media_dir / "custom.lrc"
        lrc_path.write_text(custom_lrc.strip(), encoding="utf-8")
    elif (not lrc_path or not lrc_path.exists()) and chosen_audio:
        sibling_lrc = Path(chosen_audio).with_suffix(".lrc")
        if sibling_lrc.exists():
            lrc_path = sibling_lrc

    lyrics_json = WORK / "lyrics_tokens.json"
    if lrc_path and lrc_path.exists():
        run_step([
            sys.executable, str(ROOT / "scripts/parse_lrc.py"),
            "--lrc", str(lrc_path), "--out", str(lyrics_json),
        ])
    elif lyrics_json.exists():
        lyrics_json.unlink()

    manifest_path = WORK / "song_manifest.json"
    fallback_stem = Path(chosen_audio).stem if chosen_audio else audio_path.stem
    final_title = (title or meta.get("title") or fallback_stem).strip() or fallback_stem
    final_artist = (artist or meta.get("artist") or "Unknown").strip() or "Unknown"

    an_cmd = [
        sys.executable, str(ROOT / "scripts/analyze_audio.py"),
        "--audio", str(audio_path),
        "--title", final_title,
        "--artist", final_artist,
        "--theme", theme,
        "--variant", variant,
        "--aspect", aspect,
        "--out", str(manifest_path),
    ]
    if clip_mode == "Manual Start -> End":
        s0 = max(0.0, float(clip_start))
        s1 = max(s0 + 1.0, float(clip_end))
        an_cmd += ["--clip-start", str(s0), "--clip-end", str(s1)]
    elif clip_mode == "Full Lagu":
        an_cmd += ["--clip-duration", "0"]
    else:
        an_cmd += ["--clip-duration", str(float(clip_duration))]

    if snap_beats:
        an_cmd.append("--snap-beats")
    if lyrics_json.exists():
        an_cmd += ["--lyrics", str(lyrics_json)]

    run_step(an_cmd)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["art_direction"].setdefault("motion", {})["code_language"] = code_lang
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    sync_cmd = [sys.executable, str(ROOT / "scripts/sync_lyrics.py"), str(manifest_path), "--repace"]
    if whisper_sync:
        sync_cmd += ["--whisper-align", "--audio", str(audio_path), "--model", whisper_model]
    run_step(sync_cmd)
    run_step([sys.executable, str(ROOT / "scripts/validate_manifest.py"), str(manifest_path)])

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    studio_dir = WORK / "studio"
    studio_dir.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "assets/templates/html-studio").glob("*"):
        shutil.copy2(f, studio_dir / f.name)
    shutil.copy2(manifest_path, studio_dir / "song_manifest.json")
    shutil.copy2(audio_path, studio_dir / audio_path.name)

    c0 = manifest["track"]["clip_start"]
    c1 = manifest["track"]["clip_end"]
    bpm = manifest["audio_analysis"]["bpm"]
    status = (
        f"Siap! {final_artist} - {final_title} | {bpm} BPM | "
        f"Klip {c0:.1f}s -> {c1:.1f}s ({c1 - c0:.1f}s) | Sumber: {meta.get('source', 'local')}"
    )
    return str(audio_path), manifest_to_rows(manifest), status


def apply_sync_and_table(offset_sec: float, table_rows: Any) -> tuple[list[list[Any]], str]:
    manifest_path = WORK / "song_manifest.json"
    if not manifest_path.exists():
        return [], "Jalankan langkah 1 (Load & Sync Audio) terlebih dahulu."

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
    return manifest_to_rows(updated), f"Perubahan tabel & offset ({offset_sec:+.2f}s) tersimpan."


def preview_keyframes(variant: str, theme: str, aspect: str, quality: str) -> tuple[list[tuple[str, str]], str]:
    manifest_path = WORK / "studio/song_manifest.json"
    if not manifest_path.exists():
        return [], "Jalankan langkah 1 (Load & Sync Audio) terlebih dahulu."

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
        "--variant", variant, "--theme", theme,
        "--keyframes-only",
    ])
    images = [(str(p), p.stem) for p in sorted(kf_dir.glob("*.png"))]
    return images, f"5 keyframe QA siap ({variant} / {theme} @ {w}x{h})."


def render_mp4(variant: str, theme: str, aspect: str, quality: str, fps: int) -> tuple[str | None, str | None, str]:
    manifest_path = WORK / "studio/song_manifest.json"
    if not manifest_path.exists():
        return None, None, "Jalankan langkah 1 (Load & Sync Audio) terlebih dahulu."

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    audio_file = WORK / "studio" / manifest["track"]["audio_file"]
    c0 = float(manifest["track"].get("clip_start", 0.0))
    c1 = float(manifest["track"].get("clip_end", manifest["track"]["duration_sec"]))
    dur = max(1.0, c1 - c0)
    w, h = calc_dimensions(aspect, quality)

    out_mp4 = WORK / f"lytune_{variant}_{theme}_{int(round(dur))}s.mp4"
    run_step([
        sys.executable, str(ROOT / "scripts/render_html_to_mp4.py"),
        "--studio-dir", str(WORK / "studio"),
        "--manifest", str(manifest_path),
        "--audio", str(audio_file),
        "--out", str(out_mp4),
        "--width", str(w), "--height", str(h),
        "--fps", str(int(fps)),
        "--max-duration", "0",
        "--variant", variant, "--theme", theme,
    ])
    size_mb = out_mp4.stat().st_size / 1_000_000
    return str(out_mp4), str(out_mp4), f"Render selesai: {out_mp4.name} ({size_mb:.2f} MB, {dur:.1f}s @ {fps}fps)."


def build_app():
    import gradio as gr  # type: ignore

    variants, themes = load_catalogs()
    variant_choices = list(variants.keys())
    theme_choices = list(themes.keys())

    css = """
    .gradio-container { max-width: 1120px !important; margin: auto !important; }
    """

    try:
        blocks_ctx = gr.Blocks(title="Lytune Studio", theme=gr.themes.Base(primary_hue="sky", neutral_hue="slate"), css=css)
    except TypeError:
        blocks_ctx = gr.Blocks(title="Lytune Studio")

    with blocks_ctx as demo:
        gr.Markdown(
            f"## Lytune Studio\nBuat video lirik berbasis kode dengan {len(variant_choices)} varian visual, "
            f"{len(theme_choices)} tema warna, durasi bebas, dan Whisper vocal sync."
        )

        with gr.Tabs():
            with gr.Tab("1. Lagu, Durasi & Gaya"):
                with gr.Row():
                    with gr.Column(scale=1):
                        local_audio = gr.Audio(label="Upload MP3 / WAV / M4A (opsional)", type="filepath")
                        with gr.Row():
                            sidebar_audio = gr.Dropdown(
                                choices=scan_sidebar_audio(),
                                value=None,
                                allow_custom_value=True,
                                label="Atau Pilih / Paste Path Audio dari Sidebar Kiri Colab (/content)",
                                info="Drag-and-drop MP3 ke panel Files (📁) di sisi kiri Colab, lalu klik Refresh atau tempel Copy path.",
                            )
                            btn_refresh_sidebar = gr.Button("↻ Refresh", scale=0, min_width=100)
                        query = gr.Textbox(label="Atau Cari Lagu Otomatis", value="Hindia - Evaluasi", placeholder="Artis - Judul Lagu")
                        with gr.Row():
                            title = gr.Textbox(label="Judul", value="Evaluasi")
                            artist = gr.Textbox(label="Artis", value="Hindia")
                        custom_lrc = gr.Textbox(label="LRC Kustom (opsional)", lines=3, placeholder="[00:01.00] Tempel lirik .lrc sendiri jika ada")

                    with gr.Column(scale=1):
                        clip_mode = gr.Radio(
                            ["Auto Peak", "Manual Start -> End", "Full Lagu"],
                            value="Auto Peak",
                            label="Mode Durasi Klip",
                        )
                        clip_duration = gr.Slider(5, 180, value=30, step=1, label="Durasi Klip Auto Peak (detik)")
                        with gr.Row():
                            clip_start = gr.Number(value=0.0, label="Mulai (detik)")
                            clip_end = gr.Number(value=30.0, label="Sampai (detik)")

                        variant = gr.Dropdown(variant_choices, value="vscode-cinema", label=f"Visual Variant ({len(variant_choices)} pilihan)")
                        theme = gr.Dropdown(theme_choices, value="vscode-neon-tokyo", label=f"Color Theme ({len(theme_choices)} pilihan)")
                        with gr.Row():
                            code_lang = gr.Dropdown(["ts", "py", "rs", "bash"], value="ts", label="Sintaks")
                            aspect = gr.Dropdown(["9:16", "16:9", "1:1"], value="9:16", label="Rasio")
                            quality = gr.Dropdown(["720p", "1080p"], value="1080p", label="Resolusi")
                            fps = gr.Dropdown([24, 30, 60], value=30, label="FPS")
                        with gr.Row():
                            whisper_sync = gr.Checkbox(value=True, label="Whisper Auto-Sync (GPU)")
                            whisper_model = gr.Dropdown(["tiny", "base", "small"], value="base", label="Model Whisper")
                            snap_beats = gr.Checkbox(value=False, label="Beat-Snap")

                btn_prepare = gr.Button("Load Audio, Analisis & Sync Lirik", variant="primary")
                prep_status = gr.Textbox(label="Status", interactive=False)
                audio_player = gr.Audio(label="Preview Audio Aktif", interactive=False)

            with gr.Tab("2. Kalibrasi Sync & Edit Kode"):
                gr.Markdown("Edit kolom `code_line` atau tambah badge diagnosa (`ok` / `err`) langsung di tabel, lalu geser offset jika perlu.")
                with gr.Row():
                    offset_slider = gr.Slider(-5.0, 5.0, value=0.0, step=0.05, label="Geser Offset Global (detik)")
                    btn_save_sync = gr.Button("Simpan Tabel & Terapkan Offset", variant="secondary")
                sync_status = gr.Textbox(label="Status Sync", interactive=False)
                lyric_table = gr.Dataframe(
                    headers=["#", "Start (s)", "Speak End (s)", "Lirik", "code_line", "Diag (ok/err)", "Pesan Diag"],
                    datatype=["number", "number", "number", "str", "str", "str", "str"],
                    interactive=True,
                    label="Timeline Lirik & Kode",
                )

            with gr.Tab("3. QA Preview & Render MP4"):
                with gr.Row():
                    btn_qa = gr.Button("Preview 5 Keyframes QA")
                    btn_render = gr.Button("Render Video MP4", variant="primary")
                render_status = gr.Textbox(label="Status Render", interactive=False)
                qa_gallery = gr.Gallery(label="QA Keyframes", columns=5, height=340)
                with gr.Row():
                    out_video = gr.Video(label="Hasil Video MP4")
                    out_file = gr.File(label="Download MP4")

        btn_refresh_sidebar.click(
            lambda: gr.update(choices=scan_sidebar_audio()),
            inputs=None,
            outputs=[sidebar_audio],
        )
        btn_prepare.click(
            prepare_project,
            inputs=[
                local_audio, sidebar_audio, query, title, artist, custom_lrc,
                clip_mode, clip_duration, clip_start, clip_end,
                variant, theme, code_lang, aspect,
                whisper_sync, whisper_model, snap_beats,
            ],
            outputs=[audio_player, lyric_table, prep_status],
        )
        btn_save_sync.click(apply_sync_and_table, inputs=[offset_slider, lyric_table], outputs=[lyric_table, sync_status])
        btn_qa.click(preview_keyframes, inputs=[variant, theme, aspect, quality], outputs=[qa_gallery, render_status])
        btn_render.click(render_mp4, inputs=[variant, theme, aspect, quality, fps], outputs=[out_video, out_file, render_status])

    return demo


if __name__ == "__main__":
    app = build_app()
    app.queue().launch(share=True, debug=False)
