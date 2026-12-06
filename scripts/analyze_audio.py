#!/usr/bin/env python3
"""
analyze_audio.py - Extract tempo, beat grid, onsets, RMS energy envelope, and mood profile
from an audio file and assemble a complete `song_manifest.json`.

Uses librosa + numpy when installed, with a graceful pure-Python/ffprobe fallback
so pipelines never crash in lightweight environments.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def recommend_theme(bpm: float, energy_avg: float, centroid_hz: float) -> tuple[str, str]:
    """Map acoustic features to a matching mood label and curated theme preset."""
    if energy_avg >= 0.55 and bpm >= 118:
        if centroid_hz >= 2600:
            return "hype_electronic", "cyberpunk-glitch"
        return "intense_rock", "vscode-monokai-pro"
    if energy_avg <= 0.32 and bpm <= 95:
        if centroid_hz < 1800:
            return "melancholic_warm", "lofi-cassette"
        return "intimate_acoustic", "editorial-film"
    if 90 <= bpm <= 122 and centroid_hz >= 1900:
        return "focused_groove", "code-terminal"
    return "dreamy_modern", "liquid-glass"


def probe_duration_opt(audio_path: Path) -> float | None:
    """Determine audio duration via ffprobe, returning None if unavailable."""
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        try:
            out = subprocess.check_output(
                [
                    ffprobe,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    str(audio_path),
                ],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            if out:
                val = float(out)
                if math.isfinite(val) and val > 0:
                    return val
        except Exception:
            pass
    return None


def decode_pcm_ffmpeg(audio_path: Path, sr: int = 22050):
    """Decode audio via FFmpeg to mono float32 PCM, ignoring corrupt MP3 frame headers."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None
    import numpy as np  # type: ignore

    res = subprocess.run(
        [
            ffmpeg,
            "-v",
            "error",
            "-nostdin",
            "-threads",
            "0",
            "-err_detect",
            "ignore_err",
            "-i",
            str(audio_path),
            "-vn",
            "-sn",
            "-dn",
            "-f",
            "f32le",
            "-ac",
            "1",
            "-acodec",
            "pcm_f32le",
            "-ar",
            str(sr),
            "-",
        ],
        capture_output=True,
    )
    raw_len = len(res.stdout) - (len(res.stdout) % 4)
    if raw_len <= 0:
        return None
    raw = res.stdout[:raw_len]
    y = np.frombuffer(raw, dtype=np.float32).copy()
    if len(y) == 0:
        return None
    return np.nan_to_num(y, nan=0.0, posinf=1.0, neginf=-1.0)


def _validate_decoded_audio(audio_path: Path, y, sr: int) -> float:
    """Validate decoded samples against ffprobe duration and return canonical duration."""
    decoded_dur = float(len(y)) / float(sr)
    probed = probe_duration_opt(audio_path)
    if len(y) < 512 or (probed is not None and probed > 2.0 and decoded_dur < probed * 0.5):
        probed_str = f"{probed:.3f}s" if probed is not None else "unknown"
        raise RuntimeError(f"Truncated audio decode ({decoded_dur:.3f}s vs probed {probed_str})")
    if probed is not None and 0.0 < (probed - decoded_dur) <= 2.0:
        return max(decoded_dur, probed)
    return decoded_dur


def analyze_with_librosa(audio_path: Path, envelope_hz: int = 20) -> dict[str, Any]:
    """Run full MIR analysis using librosa + numpy."""
    import librosa  # type: ignore
    import numpy as np  # type: ignore

    sr = 22050
    y = decode_pcm_ffmpeg(audio_path, sr=sr)
    if y is None:
        y, sr = librosa.load(str(audio_path), sr=sr, mono=True)
    duration = _validate_decoded_audio(audio_path, y, sr)

    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    bpm = float(np.atleast_1d(tempo)[0]) if tempo is not None else 120.0
    if bpm <= 0:
        bpm = 120.0
    beats = [round(float(t), 3) for t in librosa.frames_to_time(beat_frames, sr=sr)]

    onset_frames = librosa.onset.onset_detect(y=y, sr=sr, backtrack=False)
    onsets = [round(float(t), 3) for t in librosa.frames_to_time(onset_frames, sr=sr)]

    n_fft = 2048 if len(y) >= 2048 else max(64, 1 << max(6, len(y).bit_length() - 1))
    hop_length = min(max(256, int(sr / envelope_hz)), max(64, n_fft // 2))
    rms = librosa.feature.rms(y=y, frame_length=n_fft, hop_length=hop_length)[0]
    max_rms = float(np.max(rms)) if len(rms) and float(np.max(rms)) > 0 else 1.0
    rms_norm = rms / max_rms
    rms_times = librosa.frames_to_time(np.arange(len(rms_norm)), sr=sr, hop_length=hop_length)

    energy_envelope = [
        {"t": round(float(t), 3), "e": round(float(e), 3)}
        for t, e in zip(rms_times, rms_norm)
    ]

    centroid = librosa.feature.spectral_centroid(y=y, sr=sr, n_fft=n_fft)[0]
    centroid_hz = float(np.mean(centroid)) if len(centroid) else 2000.0
    energy_avg = float(np.mean(rms_norm)) if len(rms_norm) else 0.4

    # Detect rough sections every 16 beats or energy jumps
    sections: list[dict[str, Any]] = []
    window = max(1, len(energy_envelope) // 6)
    labels = ["intro", "verse", "pre_chorus", "chorus", "bridge", "outro"]
    for idx in range(min(6, math.ceil(len(energy_envelope) / window))):
        chunk = energy_envelope[idx * window : (idx + 1) * window]
        if not chunk:
            continue
        avg_e = sum(p["e"] for p in chunk) / len(chunk)
        sections.append(
            {
                "label": labels[idx] if idx < len(labels) else f"section_{idx + 1}",
                "start": chunk[0]["t"],
                "end": chunk[-1]["t"],
                "energy": round(avg_e, 3),
            }
        )

    return {
        "duration_sec": round(duration, 3),
        "bpm": round(bpm, 2),
        "energy_avg": round(energy_avg, 3),
        "spectral_centroid_hz": round(centroid_hz, 1),
        "beats": beats,
        "onsets": onsets,
        "energy_envelope": energy_envelope,
        "sections": sections,
        "analysis_backend": "librosa",
    }


def analyze_with_ffmpeg_numpy(audio_path: Path, envelope_hz: int = 20) -> dict[str, Any]:
    """Run real acoustic analysis using FFmpeg PCM + NumPy (no librosa needed)."""
    import numpy as np  # type: ignore

    sr = 22050
    y = decode_pcm_ffmpeg(audio_path, sr=sr)
    if y is None:
        raise RuntimeError("ffmpeg not found or audio decode returned empty stream")

    duration = _validate_decoded_audio(audio_path, y, sr)
    hop = min(max(256, int(sr / envelope_hz)), max(64, len(y) // 2))
    n_frames = max(1, (len(y) - hop) // hop)
    frames = np.lib.stride_tricks.as_strided(
        y[: n_frames * hop], shape=(n_frames, hop), strides=(hop * y.strides[0], y.strides[0])
    )
    rms = np.sqrt(np.mean(frames * frames, axis=1))
    max_rms = float(np.max(rms)) if len(rms) and float(np.max(rms)) > 0 else 1.0
    rms_norm = rms / max_rms
    times = np.arange(len(rms_norm)) * (hop / float(sr))

    # Onset flux on normalized RMS differences
    diff = np.maximum(0.0, np.diff(rms_norm, prepend=rms_norm[0]))
    thresh = float(np.mean(diff) + 1.15 * np.std(diff))
    onsets: list[float] = []
    last_onset = -1.0
    for idx, val in enumerate(diff):
        t = float(times[idx])
        if val >= thresh and (t - last_onset) >= 0.18:
            onsets.append(round(t, 3))
            last_onset = t

    # Autocorrelation BPM estimation over onset strength (70..170 BPM)
    ac = np.correlate(diff - np.mean(diff), diff - np.mean(diff), mode="full")[len(diff) - 1 :]
    min_lag = max(1, int((60.0 / 170.0) * envelope_hz))
    max_lag = min(len(ac) - 1, int((60.0 / 70.0) * envelope_hz))
    if max_lag > min_lag:
        best_lag = min_lag + int(np.argmax(ac[min_lag : max_lag + 1]))
        bpm = float(60.0 * envelope_hz / best_lag)
    else:
        bpm = 120.0

    beat_interval = 60.0 / max(40.0, bpm)
    phase = onsets[0] % beat_interval if onsets else 0.0
    beats = []
    t = phase
    while t < duration:
        beats.append(round(t, 3))
        t += beat_interval

    # Average spectral centroid via FFT chunks
    win = 2048 if len(y) >= 2048 else max(64, 1 << max(6, len(y).bit_length() - 1))
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    centroids = []
    step = max(win, len(y) // 40)
    for start in range(0, max(1, len(y) - win), step):
        mag = np.abs(np.fft.rfft(y[start : start + win] * np.hanning(win)))
        mag_sum = float(np.sum(mag))
        if mag_sum > 1e-6:
            centroids.append(float(np.sum(freqs * mag) / mag_sum))
    centroid_hz = float(np.mean(centroids)) if centroids else 2000.0

    energy_envelope = [{"t": round(float(t), 3), "e": round(float(e), 3)} for t, e in zip(times, rms_norm)]
    energy_avg = float(np.mean(rms_norm)) if len(rms_norm) else 0.45

    sections: list[dict[str, Any]] = []
    chunk_len = max(1, len(energy_envelope) // 4)
    labels = ["intro", "verse", "chorus", "outro"]
    for idx in range(min(4, math.ceil(len(energy_envelope) / chunk_len))):
        chunk = energy_envelope[idx * chunk_len : (idx + 1) * chunk_len]
        if chunk:
            sections.append(
                {
                    "label": labels[idx],
                    "start": chunk[0]["t"],
                    "end": chunk[-1]["t"],
                    "energy": round(sum(p["e"] for p in chunk) / len(chunk), 3),
                }
            )

    return {
        "duration_sec": round(duration, 3),
        "bpm": round(bpm, 2),
        "energy_avg": round(energy_avg, 3),
        "spectral_centroid_hz": round(centroid_hz, 1),
        "beats": beats,
        "onsets": onsets,
        "energy_envelope": energy_envelope,
        "sections": sections,
        "analysis_backend": "ffmpeg_numpy",
    }


def probe_duration_fallback(audio_path: Path) -> float:
    """Determine audio duration via ffprobe or default 180s."""
    probed = probe_duration_opt(audio_path)
    return probed if probed is not None else 180.0


def analyze_fallback(audio_path: Path, bpm_hint: float = 110.0) -> dict[str, Any]:
    """Synthetic beat grid & smooth energy fallback when librosa is unavailable."""
    duration = probe_duration_fallback(audio_path)
    beat_interval = 60.0 / bpm_hint
    beats = []
    t = 0.0
    while t < duration:
        beats.append(round(t, 3))
        t += beat_interval

    envelope = []
    step = 0.1
    t = 0.0
    while t <= duration:
        pulse = 0.38 + 0.22 * abs(math.sin(math.pi * t / beat_interval))
        envelope.append({"t": round(t, 3), "e": round(pulse, 3)})
        t += step

    return {
        "duration_sec": round(duration, 3),
        "bpm": bpm_hint,
        "energy_avg": 0.48,
        "spectral_centroid_hz": 2000.0,
        "beats": beats,
        "onsets": beats[::2],
        "energy_envelope": envelope,
        "sections": [
            {"label": "intro", "start": 0.0, "end": round(duration * 0.15, 3), "energy": 0.35},
            {"label": "main", "start": round(duration * 0.15, 3), "end": round(duration * 0.85, 3), "energy": 0.55},
            {"label": "outro", "start": round(duration * 0.85, 3), "end": round(duration, 3), "energy": 0.3},
        ],
        "analysis_backend": "fallback_synthetic",
    }


def snap_lyrics_to_beats(lines: list[dict[str, Any]], beats: list[float], tolerance: float = 0.09) -> list[dict[str, Any]]:
    """Nudge lyric line starts toward nearby beat timestamps within tolerance."""
    if not beats:
        return lines
    import bisect

    for line in lines:
        start = line["start"]
        idx = bisect.bisect_left(beats, start)
        candidates = []
        if idx < len(beats):
            candidates.append(beats[idx])
        if idx > 0:
            candidates.append(beats[idx - 1])
        best = min(candidates, key=lambda b: abs(b - start), default=None)
        if best is not None and abs(best - start) <= tolerance:
            delta = best - start
            line["start"] = round(best, 3)
            line["beat_snapped"] = True
            for word in line.get("words", []):
                word["start"] = round(max(0.0, word["start"] + delta), 3)
                word["end"] = round(max(word["start"] + 0.08, word["end"] + delta), 3)
        else:
            line["beat_snapped"] = False
    return lines


def load_theme_preset(theme_id: str, themes_file: Path) -> dict[str, Any]:
    """Load art_direction preset from assets/themes.json if available."""
    if themes_file.exists():
        themes = json.loads(themes_file.read_text(encoding="utf-8"))
        if theme_id in themes:
            return themes[theme_id]
    return {
        "theme": theme_id,
        "palette": {"bg": "#0d1117", "surface": "#161b22", "text": "#e6edf3", "accent": "#58a6ff", "muted": "#8b949e"},
        "typography": {"primary_font": "JetBrains Mono", "accent_font": "Space Grotesk", "weight": 700},
        "motion": {"curve": "cubic-bezier(0.22, 1, 0.36, 1)", "beat_pulse": 0.08, "particles": "matrix_rain"},
    }


def find_best_clip_window(envelope: list[dict[str, float]], duration: float, clip_duration: float = 30.0) -> tuple[float, float]:
    """Select the highest-energy window of length `clip_duration` (default 30s) in O(N) time."""
    if clip_duration <= 0 or duration <= clip_duration + 0.5:
        return 0.0, round(duration, 3)
    if not envelope:
        start = max(0.0, (duration - clip_duration) * 0.35)
        return round(start, 3), round(min(duration, start + clip_duration), 3)

    n = len(envelope)
    pts = envelope if all(envelope[i]["t"] <= envelope[i + 1]["t"] for i in range(n - 1)) else sorted(envelope, key=lambda p: p["t"])
    prefix = [0.0] * (n + 1)
    for i, p in enumerate(pts):
        prefix[i + 1] = prefix[i] + p["e"]

    best_start = 0.0
    best_score = -1.0
    lo = 0
    hi = 0
    t = 0.0
    while t + clip_duration <= duration:
        end_t = t + clip_duration
        while lo < n and pts[lo]["t"] < t:
            lo += 1
        while hi < n and pts[hi]["t"] <= end_t:
            hi += 1
        cnt = hi - lo
        score = ((prefix[hi] - prefix[lo]) / cnt) if cnt > 0 else 0.0
        if score > best_score:
            best_score = score
            best_start = t
        t += 1.0
    return round(best_start, 3), round(min(duration, best_start + clip_duration), 3)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze audio and assemble song_manifest.json.")
    parser.add_argument("--audio", type=Path, required=True, help="Audio file path.")
    parser.add_argument("--lyrics", type=Path, help="Parsed lyrics_tokens.json path.")
    parser.add_argument("--title", type=str, default="Untitled Track")
    parser.add_argument("--artist", type=str, default="Unknown Artist")
    parser.add_argument("--theme", type=str, help="Override auto-selected theme ID.")
    parser.add_argument("--variant", type=str, help="Visual layout variant (e.g. vscode-cinema, git-diff-story, matrix-hacker-hud).")
    parser.add_argument("--aspect", type=str, default="9:16", choices=["9:16", "16:9", "1:1"])
    parser.add_argument("--clip-start", type=float, default=-1.0, help="Manual clip start in seconds (-1 = auto peak window).")
    parser.add_argument("--clip-end", type=float, default=0.0, help="Manual clip end in seconds (0 = use --clip-duration).")
    parser.add_argument("--clip-duration", type=float, default=30.0, help="Default lightweight clip length in seconds (0 = full track).")
    parser.add_argument("--snap-beats", action="store_true", help="Optionally nudge lyric starts to nearest beat (off by default to preserve vocal sync).")
    parser.add_argument("--photo", type=Path, default=None, help="Optional portrait/cover photo path for photo-Wrapped variants.")
    parser.add_argument("--out", type=Path, required=True, help="Output song_manifest.json path.")
    args = parser.parse_args()

    if not args.audio.exists():
        print(f"[error] Audio file not found: {args.audio}", file=sys.stderr)
        return 1

    try:
        audio_features = analyze_with_librosa(args.audio)
    except Exception:
        try:
            audio_features = analyze_with_ffmpeg_numpy(args.audio)
        except Exception as exc:
            print(f"[warn] Acoustic analysis unavailable ({exc}); using fallback grid.", file=sys.stderr)
            audio_features = analyze_fallback(args.audio)

    lyrics_lines: list[dict[str, Any]] = []
    if args.lyrics and args.lyrics.exists():
        lyric_payload = json.loads(args.lyrics.read_text(encoding="utf-8"))
        lyrics_lines = lyric_payload.get("lines", [])
        if args.snap_beats:
            lyrics_lines = snap_lyrics_to_beats(lyrics_lines, audio_features["beats"])

    mood, auto_theme = recommend_theme(
        audio_features["bpm"],
        audio_features["energy_avg"],
        audio_features["spectral_centroid_hz"],
    )
    chosen_theme = args.theme or auto_theme
    themes_path = Path(__file__).resolve().parent.parent / "assets" / "themes.json"
    art_direction = load_theme_preset(chosen_theme, themes_path)
    art_direction["mood"] = mood
    art_direction["aspect_ratio"] = args.aspect
    art_direction["variant"] = args.variant or art_direction.get("default_variant", "vscode-cinema")

    duration = round(max(0.5, float(audio_features["duration_sec"])), 3)
    audio_features["duration_sec"] = duration
    if args.clip_start >= 0:
        clip_start = max(0.0, min(float(args.clip_start), max(0.0, duration - 0.5)))
        raw_end = (
            float(args.clip_end)
            if args.clip_end > args.clip_start
            else (clip_start + float(args.clip_duration) if args.clip_duration > 0 else duration)
        )
        clip_end = min(duration, max(clip_start + min(0.5, duration - clip_start), raw_end))
    else:
        clip_start, clip_end = find_best_clip_window(
            audio_features.get("energy_envelope", []),
            duration,
            args.clip_duration,
        )
        clip_start = max(0.0, min(float(clip_start), max(0.0, duration - 0.5)))
        clip_end = min(duration, max(clip_start + min(0.5, duration - clip_start), float(clip_end)))

    clip_start = round(clip_start, 3)
    clip_end = round(clip_end, 3)
    if clip_end <= clip_start:
        clip_start = 0.0
        clip_end = duration

    track_obj: dict[str, Any] = {
        "title": args.title,
        "artist": args.artist,
        "audio_file": args.audio.name,
        "duration_sec": duration,
        "clip_start": clip_start,
        "clip_end": clip_end,
    }
    if args.photo and args.photo.exists():
        track_obj["photo_file"] = args.photo.name

    manifest = {
        "schema_version": "1.0.0",
        "track": track_obj,
        "audio_analysis": audio_features,
        "art_direction": art_direction,
        "lyrics": lyrics_lines,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Manifest generated ({chosen_theme} / {art_direction['variant']}, {audio_features['bpm']} BPM, clip {clip_start:.1f}s-{clip_end:.1f}s) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
