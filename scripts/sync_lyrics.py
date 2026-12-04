#!/usr/bin/env python3
"""
sync_lyrics.py - Calibrate, audit, repace, and force-align lyrics in song_manifest.json.

Solves common audio-lyric desync causes:
  1. Global drift or 30s preview offset -> `--offset <sec>` or `--anchor-line <idx> --anchor-time <sec>`
  2. Typing dragging across instrumental pauses -> `--repace` (clamps speak_end to vocal syllable pace)
  3. Missing/inaccurate LRC -> `--whisper-align --audio <file>` (uses faster-whisper / whisper if installed)
  4. Quick timing inspection -> `--audit`
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


VOWEL_RE = re.compile(r"[aeiouyAEIOUY]+")


def estimate_syllables(word: str) -> int:
    cleaned = re.sub(r"[^a-zA-Z]", "", word)
    if not cleaned:
        return 1
    return max(1, len(VOWEL_RE.findall(cleaned)))


def shift_manifest(manifest: dict[str, Any], delta: float) -> int:
    """Shift all lyric line and word timestamps by `delta` seconds."""
    duration = float(manifest.get("track", {}).get("duration_sec", 9999.0))
    kept: list[dict[str, Any]] = []
    for line in manifest.get("lyrics", []):
        new_start = round(float(line["start"]) + delta, 3)
        new_end = round(float(line["end"]) + delta, 3)
        if new_end <= 0.05 or new_start >= duration - 0.05:
            continue
        line["start"] = max(0.0, new_start)
        line["end"] = min(duration, max(line["start"] + 0.25, new_end))
        if "speak_end" in line:
            line["speak_end"] = round(
                min(line["end"], max(line["start"] + 0.25, float(line["speak_end"]) + delta)), 3
            )
        new_words = []
        for w in line.get("words", []):
            ws = max(line["start"], round(float(w["start"]) + delta, 3))
            we = min(line["end"], max(ws + 0.06, round(float(w["end"]) + delta, 3)))
            w["start"] = ws
            w["end"] = we
            new_words.append(w)
        line["words"] = new_words
        line["index"] = len(kept)
        kept.append(line)
    manifest["lyrics"] = kept
    return len(kept)


def repace_vocals(manifest: dict[str, Any], sec_per_syllable: float = 0.24) -> None:
    """Clamp each line's speak_end and word slots to natural singing pace."""
    for line in manifest.get("lyrics", []):
        if line.get("is_instrumental"):
            continue
        start = float(line["start"])
        end = float(line["end"])
        words = line.get("words", [])
        if not words:
            tokens = (line.get("text") or "").split()
            words = [{"text": tok, "start": start, "end": end, "emphasis": False} for tok in tokens]
        syllables = [estimate_syllables(w["text"]) for w in words]
        weights = [s + 0.25 * len(w["text"]) for s, w in zip(syllables, words)]
        total_w = sum(weights) or 1.0
        natural = max(0.85, sum(syllables) * sec_per_syllable + 0.30)
        span = min(max(0.35, (end - start) * 0.90), natural)

        cursor = start
        for w, wt in zip(words, weights):
            dur = span * (wt / total_w)
            w["start"] = round(cursor, 3)
            w["end"] = round(min(end, max(cursor + 0.07, cursor + dur)), 3)
            cursor = w["end"]
        line["words"] = words
        line["speak_end"] = round(words[-1]["end"], 3) if words else round(min(end, start + span), 3)


def detect_whisper_device(requested: str = "auto") -> tuple[str, str]:
    """Select GPU (cuda/float16) automatically on Colab/CUDA machines, else cpu/int8."""
    if requested == "cpu":
        return "cpu", "int8"
    if requested == "cuda":
        return "cuda", "float16"
    try:
        import ctranslate2  # type: ignore

        if ctranslate2.get_cuda_device_count() > 0:
            return "cuda", "float16"
    except Exception:
        pass
    try:
        import torch  # type: ignore

        if torch.cuda.is_available():
            return "cuda", "float16"
    except Exception:
        pass
    return "cpu", "int8"


def _decode_audio_16k(audio_path: Path):
    """Decode audio via FFmpeg to 16kHz mono float32 array, bypassing PyAV metadata_errors issues."""
    if not shutil.which("ffmpeg"):
        return str(audio_path)
    import numpy as np  # type: ignore

    res = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-nostdin", "-threads", "0",
            "-err_detect", "ignore_err", "-i", str(audio_path),
            "-vn", "-sn", "-dn", "-f", "f32le", "-ac", "1", "-acodec", "pcm_f32le", "-ar", "16000", "-",
        ],
        capture_output=True,
    )
    raw_len = len(res.stdout) - (len(res.stdout) % 4)
    raw = res.stdout[:raw_len] if raw_len > 0 else b""
    if not raw or (res.returncode != 0 and raw_len < 16000 * 4 * 2):
        err = (res.stderr or b"").decode("utf-8", errors="ignore").strip()
        raise RuntimeError(f"FFmpeg 16kHz decode failed: {err[-300:]}")
    y = np.frombuffer(raw, dtype=np.float32).copy()
    return np.nan_to_num(y, nan=0.0, posinf=1.0, neginf=-1.0)


_TRAILING_JOINERS = {
    "a", "an", "and", "at", "but", "by", "for", "from", "in", "into",
    "my", "of", "on", "or", "our", "the", "to", "with", "your",
}
_CLAUSE_STARTERS = {"and", "but", "so", "when", "while", "until", "cause", "'cause", "because"}


def _split_words_into_phrases(
    seg_words: list[dict[str, Any]],
    max_words: int = 7,
    max_chars: int = 42,
) -> list[dict[str, Any]]:
    """Split a long Whisper word list into natural 4-7 word vocal phrases."""
    if not seg_words:
        return []
    phrases: list[dict[str, Any]] = []
    chunk: list[dict[str, Any]] = []
    char_len = 0

    for idx, w in enumerate(seg_words):
        txt = str(w.get("text", "")).strip()
        if not txt:
            continue
        chunk.append(w)
        char_len += (1 if len(chunk) > 1 else 0) + len(txt)

        if idx + 1 >= len(seg_words):
            break
        nxt = seg_words[idx + 1]
        nxt_txt = str(nxt.get("text", "")).strip()
        gap = float(nxt["start"]) - float(w["end"])
        cur_clean = re.sub(r"[^\w']", "", txt).lower()
        nxt_clean = re.sub(r"[^\w']", "", nxt_txt)
        nxt_low = nxt_clean.lower()

        punct_break = len(chunk) >= 3 and bool(re.search(r"[.!?,;:]$", txt))
        pause_break = len(chunk) >= 2 and gap >= 0.28
        cap_break = (
            len(chunk) >= 4
            and bool(nxt_clean)
            and nxt_clean[0].isupper()
            and nxt_clean not in ("I", "I'm", "I'll", "I've", "I'd")
            and cur_clean not in _TRAILING_JOINERS
        )
        conj_break = len(chunk) >= 5 and nxt_low in _CLAUSE_STARTERS
        cap_len_break = len(chunk) >= max_words or (len(chunk) >= 3 and (char_len + 1 + len(nxt_txt)) > max_chars)

        if punct_break or pause_break or cap_break or conj_break or cap_len_break:
            st = round(float(chunk[0]["start"]), 3)
            sp_end = round(max(st + 0.35, float(chunk[-1]["end"])), 3)
            phrases.append({
                "start": st,
                "end": sp_end,
                "speak_end": sp_end,
                "text": " ".join(str(x["text"]).strip() for x in chunk),
                "words": chunk,
            })
            chunk = []
            char_len = 0

    if chunk:
        st = round(float(chunk[0]["start"]), 3)
        sp_end = round(max(st + 0.35, float(chunk[-1]["end"])), 3)
        phrases.append({
            "start": st,
            "end": sp_end,
            "speak_end": sp_end,
            "text": " ".join(str(x["text"]).strip() for x in chunk),
            "words": chunk,
        })
    return phrases


def _transcribe_with_faster_whisper(audio_path: Path, model_size: str, dev: str, ctype: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    from faster_whisper import WhisperModel  # type: ignore

    print(f"[whisper] Using faster-whisper ({model_size}) on {dev} ({ctype})...", flush=True)
    audio_input = _decode_audio_16k(audio_path)
    model = WhisperModel(model_size, device=dev, compute_type=ctype)
    segments, _ = model.transcribe(audio_input, word_timestamps=True)
    spoken_words: list[dict[str, Any]] = []
    seg_lines: list[dict[str, Any]] = []
    for seg in segments:
        seg_words = []
        for w in getattr(seg, "words", []) or []:
            wt = w.word.strip()
            if not wt:
                continue
            ws = max(0.0, round(float(w.start), 3))
            we = max(ws + 0.02, round(float(w.end), 3))
            item = {"word": wt.lower(), "text": wt, "start": ws, "end": we}
            spoken_words.append(item)
            seg_words.append({"text": wt, "start": ws, "end": we, "emphasis": len(wt) >= 6})
        txt = getattr(seg, "text", "").strip()
        if txt and not seg_words:
            toks = txt.split()
            st = max(0.0, round(float(getattr(seg, "start", 0.0)), 3))
            en = max(st + 0.35, round(float(getattr(seg, "end", st + 0.5)), 3))
            step = (en - st) / max(1, len(toks))
            for i, tok in enumerate(toks):
                ws = round(st + i * step, 3)
                we = round(max(ws + 0.05, st + (i + 1) * step), 3)
                spoken_words.append({"word": tok.lower(), "text": tok, "start": ws, "end": we})
                seg_words.append({"text": tok, "start": ws, "end": we, "emphasis": len(tok) >= 6})
        if txt and seg_words:
            seg_lines.extend(_split_words_into_phrases(seg_words))
    return spoken_words, seg_lines


def _cuda_env() -> dict[str, str]:
    """Build subprocess env with pip-bundled nvidia/*/lib paths in LD_LIBRARY_PATH on Linux."""
    env = os.environ.copy()
    if sys.platform.startswith("linux"):
        extra: list[str] = []
        for sp in sys.path:
            if not sp:
                continue
            nv_root = Path(sp) / "nvidia"
            if nv_root.is_dir():
                for lib_dir in nv_root.glob("*/lib"):
                    if lib_dir.is_dir():
                        extra.append(str(lib_dir))
        if extra:
            prev = env.get("LD_LIBRARY_PATH", "")
            env["LD_LIBRARY_PATH"] = ":".join(extra + ([prev] if prev else []))
    return env


def _transcribe_cuda_isolated(audio_path: Path, model_size: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Run CUDA faster-whisper in a child process so C++ cuDNN SIGABRT never crashes sync_lyrics.py."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        out_json = Path(tf.name)
    try:
        res = subprocess.run(
            [
                sys.executable, str(Path(__file__).resolve()),
                "__worker_noop__",
                "--cuda-worker-audio", str(audio_path),
                "--model", model_size,
                "--cuda-worker-out", str(out_json),
            ],
            capture_output=True,
            text=True,
            env=_cuda_env(),
        )
        if res.returncode != 0 or not out_json.exists():
            err = (res.stderr or res.stdout or f"exit code {res.returncode}").strip()
            raise RuntimeError(f"CUDA worker failed ({res.returncode}): {err[-400:]}")
        if res.stdout and res.stdout.strip():
            print(res.stdout.strip(), flush=True)
        payload = json.loads(out_json.read_text(encoding="utf-8"))
        return payload["spoken_words"], payload["seg_lines"]
    finally:
        if out_json.exists():
            out_json.unlink()


def _ensure_manifest_duration(manifest: dict[str, Any], lines: list[dict[str, Any]]) -> float:
    """Keep track/analysis duration >= latest spoken line end and guarantee clip_end > clip_start."""
    track = manifest.setdefault("track", {})
    cur_dur = float(track.get("duration_sec", 30.0) or 30.0)
    max_spoken = max(
        (float(line.get("speak_end", line.get("end", 0.0))) for line in lines),
        default=0.0,
    )
    duration = round(max(cur_dur, max_spoken + 0.25 if max_spoken > 0 else 0.0, 0.5), 3)
    track["duration_sec"] = duration
    analysis = manifest.get("audio_analysis")
    if isinstance(analysis, dict) and float(analysis.get("duration_sec", 0.0) or 0.0) < duration:
        analysis["duration_sec"] = duration
    c_start = max(0.0, float(track.get("clip_start", 0.0) or 0.0))
    c_end = float(track.get("clip_end", duration) or duration)
    if c_start >= duration - 0.5:
        c_start = max(0.0, round(duration - 30.0, 3))
    c_end = min(duration, max(round(c_start + min(0.5, duration - c_start), 3), round(c_end, 3)))
    if c_end <= c_start:
        c_start, c_end = 0.0, duration
    track["clip_start"] = round(c_start, 3)
    track["clip_end"] = round(c_end, 3)
    return duration


def whisper_align(manifest: dict[str, Any], audio_path: Path, model_size: str = "base", device_pref: str = "auto") -> bool:
    """Align manifest lyrics (or auto-transcribe if empty) using faster-whisper or openai-whisper."""
    spoken_words: list[dict[str, Any]] = []
    seg_lines: list[dict[str, Any]] = []
    try:
        dev, ctype = detect_whisper_device(device_pref)
        try:
            if dev == "cuda":
                import faster_whisper  # type: ignore  # noqa: F401
                spoken_words, seg_lines = _transcribe_cuda_isolated(audio_path, model_size)
            else:
                spoken_words, seg_lines = _transcribe_with_faster_whisper(audio_path, model_size, dev, ctype)
        except ImportError:
            raise
        except Exception as exc:
            if dev == "cuda":
                print(f"[warn] Whisper CUDA failed ({exc}); retrying on CPU (int8)...", file=sys.stderr, flush=True)
                try:
                    spoken_words, seg_lines = _transcribe_with_faster_whisper(audio_path, model_size, "cpu", "int8")
                except Exception as cpu_exc:
                    print(f"[warn] faster-whisper CPU fallback failed ({cpu_exc}); skipping Whisper sync.", file=sys.stderr, flush=True)
                    return False
            else:
                print(f"[warn] faster-whisper failed ({exc}); skipping Whisper sync.", file=sys.stderr, flush=True)
                return False
    except ImportError:
        try:
            import whisper  # type: ignore

            model = whisper.load_model(model_size)
            res = model.transcribe(str(audio_path), word_timestamps=True)
            for seg in res.get("segments", []):
                seg_words = []
                for w in seg.get("words", []):
                    wt = w["word"].strip()
                    if not wt:
                        continue
                    spoken_words.append({"word": wt.lower(), "text": wt, "start": float(w["start"]), "end": float(w["end"])})
                    seg_words.append({"text": wt, "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3), "emphasis": len(wt) >= 6})
                txt = str(seg.get("text", "")).strip()
                if txt and seg_words:
                    seg_lines.extend(_split_words_into_phrases(seg_words))
        except ImportError:
            print("[warn] Whisper not installed; skipping Whisper sync.", file=sys.stderr)
            return False

    if not spoken_words:
        print("[warn] Whisper returned no spoken words (instrumental or silent); keeping existing lyrics.", file=sys.stderr)
        return False

    # If manifest has no LRC lyrics yet, populate from Whisper segments automatically
    if not manifest.get("lyrics") and seg_lines:
        duration = _ensure_manifest_duration(manifest, seg_lines)
        for idx, line in enumerate(seg_lines):
            line["index"] = idx
            next_start = seg_lines[idx + 1]["start"] if idx + 1 < len(seg_lines) else duration
            line["end"] = round(min(duration, max(line["start"] + 0.35, next_start)), 3)
        manifest["lyrics"] = seg_lines
        print(f"[whisper] Auto-transcribed {len(seg_lines)} lyric lines from audio.", flush=True)
        return True

    clean = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    spoken_norm = [clean(w["word"]) for w in spoken_words]
    search_cursor = 0

    for line in manifest.get("lyrics", []):
        tokens = [clean(w["text"]) for w in line.get("words", []) if clean(w["text"])]
        if not tokens:
            continue
        best_i = -1
        best_score = 0.0
        win_len = len(tokens)
        limit = min(len(spoken_norm), search_cursor + 45)
        for i in range(search_cursor, max(search_cursor + 1, limit - win_len + 1)):
            cand = " ".join(spoken_norm[i : i + win_len])
            ref = " ".join(tokens)
            score = difflib.SequenceMatcher(None, ref, cand).ratio()
            if score > best_score:
                best_score = score
                best_i = i
        if best_i >= 0 and best_score >= 0.45:
            matched_slice = spoken_words[best_i : min(len(spoken_words), best_i + win_len)]
            line["start"] = round(matched_slice[0]["start"], 3)
            line["speak_end"] = round(matched_slice[-1]["end"], 3)
            search_cursor = best_i + max(1, win_len // 2)

    # Fix end timestamps sequentially and repace words inside matched [start, speak_end]
    lines = manifest.get("lyrics", [])
    duration = _ensure_manifest_duration(manifest, lines)
    for i, line in enumerate(lines):
        next_start = lines[i + 1]["start"] if i + 1 < len(lines) else duration
        line["end"] = round(min(duration, max(line["start"] + 0.35, next_start)), 3)
    repace_vocals(manifest)
    return True


def audit_manifest(manifest: dict[str, Any]) -> None:
    """Print human-readable timing table and highlight potential sync issues."""
    track = manifest.get("track", {})
    c_start = float(track.get("clip_start", 0.0))
    c_end = float(track.get("clip_end", track.get("duration_sec", 0.0)))
    print(f"Track: {track.get('artist')} - {track.get('title')} | Window: {c_start:.2f}s -> {c_end:.2f}s")
    print("-" * 86)
    for line in manifest.get("lyrics", []):
        st = float(line["start"])
        se = float(line.get("speak_end", line["end"]))
        en = float(line["end"])
        in_win = "IN " if (en > c_start and st < c_end) else "OUT"
        flag = ""
        if (en - st) > 6.0 and (se - st) > 5.0:
            flag = " [WARN: slow typing span -> run --repace]"
        elif (en - st) < 0.4:
            flag = " [WARN: very short line]"
        print(f"#{line['index']:02d} [{in_win}] {st:6.2f}s -> {se:6.2f}s (hold {en:6.2f}s) | {line['text']}{flag}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit, shift, repace, or Whisper-align song_manifest.json lyrics.")
    parser.add_argument("manifest", type=Path, help="Path to song_manifest.json.")
    parser.add_argument("--audit", action="store_true", help="Print timing audit table.")
    parser.add_argument("--offset", type=float, default=0.0, help="Global shift in seconds (+ delays, - advances).")
    parser.add_argument("--anchor-line", type=int, help="Line index to lock onto --anchor-time.")
    parser.add_argument("--anchor-time", type=float, help="Target timestamp in seconds for --anchor-line.")
    parser.add_argument("--repace", action="store_true", help="Clamp speak_end and word timings to natural vocal pace.")
    parser.add_argument("--whisper-align", action="store_true", help="Force-align lyrics using faster-whisper/whisper.")
    parser.add_argument("--audio", type=Path, help="Audio path (required with --whisper-align).")
    parser.add_argument("--model", type=str, default="base", help="Whisper model size (tiny/base/small).")
    parser.add_argument("--device", type=str, default="auto", choices=["auto", "cpu", "cuda"], help="Whisper compute device.")
    parser.add_argument("--out", type=Path, help="Output manifest path (defaults to in-place overwrite).")
    parser.add_argument("--cuda-worker-audio", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--cuda-worker-out", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.cuda_worker_audio and args.cuda_worker_out:
        sw, sl = _transcribe_with_faster_whisper(args.cuda_worker_audio, args.model, "cuda", "float16")
        args.cuda_worker_out.write_text(
            json.dumps({"spoken_words": sw, "seg_lines": sl}, ensure_ascii=False),
            encoding="utf-8",
        )
        return 0

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    modified = False

    if args.anchor_line is not None and args.anchor_time is not None:
        lines = manifest.get("lyrics", [])
        if 0 <= args.anchor_line < len(lines):
            delta = args.anchor_time - float(lines[args.anchor_line]["start"])
            kept = shift_manifest(manifest, delta)
            print(f"[sync] Anchored line #{args.anchor_line} -> {args.anchor_time:.2f}s (delta {delta:+.3f}s, {kept} lines kept)")
            modified = True
        else:
            print(f"[error] --anchor-line {args.anchor_line} out of range (0..{len(lines)-1})", file=sys.stderr)
            return 1

    if args.offset != 0.0:
        kept = shift_manifest(manifest, args.offset)
        print(f"[sync] Shifted all lyrics by {args.offset:+.3f}s ({kept} lines kept)")
        modified = True

    if args.whisper_align:
        if not args.audio or not args.audio.exists():
            print("[error] Provide valid --audio path for --whisper-align.", file=sys.stderr)
            return 1
        if whisper_align(manifest, args.audio, model_size=args.model, device_pref=args.device):
            print("[sync] Whisper forced alignment completed.")
            modified = True
        else:
            print("[whisper] Skipped or no vocals detected; keeping existing timings.")

    if args.repace:
        repace_vocals(manifest)
        print("[sync] Repaced vocal speak_end & word slots.")
        modified = True

    if modified:
        out_path = args.out or args.manifest
        out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[saved] {out_path}")

    if args.audit or not modified:
        audit_manifest(manifest)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
