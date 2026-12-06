#!/usr/bin/env python3
"""
acquire_audio.py - Acquire local or searched audio tracks and synced .lrc lyrics.

Supports:
  1. Inspecting a local audio file (.mp3, .wav, .m4a, .flac, .ogg) and fetching
     matching synced lyrics from LRCLIB (https://lrclib.net).
  2. Searching for a song by query ("Artist - Title") to fetch synced lyrics
     and download/preview audio via yt-dlp or iTunes Search API fallback.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


LRCLIB_SEARCH_URL = "https://lrclib.net/api/search"
ITUNES_SEARCH_URL = "https://itunes.apple.com/search"
USER_AGENT = "LyricCodeStudio/1.0 (https://github.com/lyric-code-studio)"


def http_get_json(url: str, timeout: int = 15) -> Any:
    """Perform a simple GET request returning decoded JSON."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: Path, timeout: int = 30) -> Path:
    """Download a binary file from URL to destination path."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp, dest.open("wb") as fh:
        shutil.copyfileobj(resp, fh)
    return dest


def fetch_lrclib_lyrics(query: str, duration_sec: float | None = None) -> dict[str, Any] | None:
    """Search LRCLIB for synced or plain lyrics matching query."""
    encoded = urllib.parse.urlencode({"q": query})
    url = f"{LRCLIB_SEARCH_URL}?{encoded}"
    try:
        results = http_get_json(url)
    except Exception as exc:
        print(f"[warn] LRCLIB lookup failed: {exc}", file=sys.stderr)
        return None

    if not isinstance(results, list) or not results:
        return None

    # Prefer entries with syncedLyrics and closest duration if provided
    def score(item: dict[str, Any]) -> tuple[int, float]:
        has_synced = 1 if item.get("syncedLyrics") else 0
        dur = item.get("duration") or 0
        diff = abs(float(dur) - duration_sec) if duration_sec else 0.0
        return (has_synced, -diff)

    best = max(results, key=score)
    return {
        "trackName": best.get("trackName"),
        "artistName": best.get("artistName"),
        "albumName": best.get("albumName"),
        "duration": best.get("duration"),
        "syncedLyrics": best.get("syncedLyrics"),
        "plainLyrics": best.get("plainLyrics"),
    }


def probe_duration_ffprobe(audio_path: Path) -> float | None:
    """Return audio duration in seconds using ffprobe if available."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ]
    try:
        out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
        return float(out) if out else None
    except Exception:
        return None


def extract_embedded_cover(audio_path: Path, out_dir: Path) -> Path | None:
    """Extract embedded ID3/MP4 album cover art to cover.jpg via FFmpeg if present."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not audio_path.exists():
        return None
    cover_path = out_dir / "cover.jpg"
    try:
        subprocess.run(
            [ffmpeg, "-y", "-v", "error", "-nostdin", "-i", str(audio_path), "-an", "-vcodec", "mjpeg", "-frames:v", "1", str(cover_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=10,
        )
        if cover_path.exists() and cover_path.stat().st_size > 512:
            return cover_path
    except Exception:
        pass
    return None


def download_via_ytdlp(query: str, out_dir: Path) -> Path | None:
    """Attempt audio download via yt-dlp CLI if installed."""
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        return None

    output_tpl = str(out_dir / "audio.%(ext)s")
    cmd = [
        ytdlp,
        f"ytsearch1:{query} audio",
        "-x",
        "--audio-format",
        "mp3",
        "--audio-quality",
        "0",
        "--no-playlist",
        "-o",
        output_tpl,
    ]
    try:
        subprocess.run(cmd, check=True)
        mp3_path = out_dir / "audio.mp3"
        return mp3_path if mp3_path.exists() else None
    except subprocess.CalledProcessError as exc:
        print(f"[warn] yt-dlp failed ({exc.returncode}); trying fallback.", file=sys.stderr)
        return None


def download_itunes_preview(query: str, out_dir: Path) -> tuple[Path | None, dict[str, Any]]:
    """Fallback: fetch 30-second AAC preview and artwork URL from iTunes Search API."""
    encoded = urllib.parse.urlencode({"term": query, "media": "music", "limit": "1"})
    url = f"{ITUNES_SEARCH_URL}?{encoded}"
    try:
        data = http_get_json(url)
        results = data.get("results", [])
        if not results:
            return None, {}
        item = results[0]
        preview_url = item.get("previewUrl")
        meta = {
            "title": item.get("trackName"),
            "artist": item.get("artistName"),
            "album": item.get("collectionName"),
            "artwork_url": (item.get("artworkUrl100") or "").replace("100x100", "600x600"),
            "source": "itunes_preview_30s",
        }
        if not preview_url:
            return None, meta
        m4a_path = out_dir / "audio_preview.m4a"
        download_file(preview_url, m4a_path)
        return m4a_path, meta
    except Exception as exc:
        print(f"[warn] iTunes preview lookup failed: {exc}", file=sys.stderr)
        return None, {}


def main() -> int:
    parser = argparse.ArgumentParser(description="Acquire audio & synced lyrics for Lyric Code Studio.")
    parser.add_argument("--input", type=Path, help="Path to local audio file (.mp3/.wav/.m4a/.flac).")
    parser.add_argument("--query", type=str, help="Song search query, e.g. 'Hindia - Evaluasi'.")
    parser.add_argument("--out", type=Path, default=Path("./workspace/media"), help="Output directory.")
    parser.add_argument("--preview-only", action="store_true", help="Force 30s iTunes preview instead of yt-dlp.")
    args = parser.parse_args()

    if not args.input and not args.query:
        parser.error("Provide at least --input or --query.")

    args.out.mkdir(parents=True, exist_ok=True)
    result_meta: dict[str, Any] = {"audio_path": None, "lrc_path": None, "plain_lyrics_path": None}

    audio_path: Path | None = None
    if args.input:
        if not args.input.exists():
            print(f"[error] Input audio not found: {args.input}", file=sys.stderr)
            return 1
        dest = args.out / f"audio{args.input.suffix.lower()}"
        if args.input.resolve() != dest.resolve():
            shutil.copy2(args.input, dest)
        audio_path = dest
        result_meta["source"] = "local_file"
    elif args.query:
        if not args.preview_only:
            audio_path = download_via_ytdlp(args.query, args.out)
            if audio_path:
                result_meta["source"] = "yt-dlp"
        if not audio_path:
            audio_path, itunes_meta = download_itunes_preview(args.query, args.out)
            result_meta.update(itunes_meta)

    if audio_path and audio_path.exists():
        result_meta["audio_path"] = str(audio_path)
        result_meta["duration_sec"] = probe_duration_ffprobe(audio_path)
        cover_path = extract_embedded_cover(audio_path, args.out)
        if cover_path:
            result_meta["artwork_path"] = str(cover_path)
        elif result_meta.get("artwork_url"):
            try:
                dl_cover = args.out / "cover.jpg"
                download_file(str(result_meta["artwork_url"]), dl_cover)
                if dl_cover.exists() and dl_cover.stat().st_size > 512:
                    result_meta["artwork_path"] = str(dl_cover)
            except Exception:
                pass

    search_query = args.query or (args.input.stem.replace("_", " ").replace("-", " ") if args.input else "")
    if search_query:
        lrc_data = fetch_lrclib_lyrics(search_query, result_meta.get("duration_sec"))
        if lrc_data:
            result_meta.setdefault("title", lrc_data.get("trackName"))
            result_meta.setdefault("artist", lrc_data.get("artistName"))
            result_meta.setdefault("album", lrc_data.get("albumName"))

            if lrc_data.get("syncedLyrics"):
                lrc_path = args.out / "lyrics.lrc"
                lrc_path.write_text(lrc_data["syncedLyrics"], encoding="utf-8")
                result_meta["lrc_path"] = str(lrc_path)
            if lrc_data.get("plainLyrics"):
                plain_path = args.out / "lyrics_plain.txt"
                plain_path.write_text(lrc_data["plainLyrics"], encoding="utf-8")
                result_meta["plain_lyrics_path"] = str(plain_path)

    meta_path = args.out / "acquisition_meta.json"
    meta_path.write_text(json.dumps(result_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result_meta, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
