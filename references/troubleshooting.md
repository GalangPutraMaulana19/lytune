# Troubleshooting Guide

## 1. Browser Preview Shows Blank Screen / `fetch` Error
- **Cause**: Opening `index.html` directly via `file://` blocks `fetch('./song_manifest.json')` due to browser CORS policy.
- **Fix**: Always serve the studio folder over HTTP:
  ```bash
  cd workspace/studio
  python -m http.server 8080
  # Open http://127.0.0.1:8080
  ```

## 2. Lyrics Out of Sync With Audio
- **Cause A**: LRC file matches a radio edit while MP3 is an album/live version (or has a silent intro).
- **Fix**: Check the first vocal entrance in the audio and adjust `[offset:ms]` in `.lrc` (or shift all `start`/`end` values in `song_manifest.json` by a constant offset).
- **Cause B**: Rendering a clip (`clip_start > 0`) without seeking audio in FFmpeg.
- **Fix**: `render_html_to_mp4.py` automatically passes `-ss {clip_start} -t {clip_duration}` before `-i audio.mp3`. Never trim manually unless re-encoding.

## 3. Google Fonts Don't Appear in Headless MP4 Render
- **Cause**: Offline environment or font still downloading when screenshot fires.
- **Fix**: `render_html_to_mp4.py` awaits `document.fonts.ready`. If rendering completely offline, download `.woff2` font files into `studio/fonts/` and add `@font-face` rules in `styles.css`.

## 4. `librosa` Fails to Load `.mp3` on Windows
- **Cause**: Missing `ffmpeg` on PATH or `audioread` backend missing.
- **Fix**: Install FFmpeg and add its `bin/` folder to PATH, or convert `.mp3` to `.wav` first:
  ```bash
  ffmpeg -i audio.mp3 audio.wav
  ```

## 5. Text Clips on Mobile / 9:16 Edge
- **Cause**: Long unbreakable words or excessive font size.
- **Fix**: Lower font size in `styles.css` or break lines > 28 characters in `song_manifest.json` while preserving `words[]` timestamps.

## 6. Running on Google Colab / Linux Root Containers (GPU & UI)
- **Chromium Sandbox & Vulkan GPU on T4/L4**: `render_html_to_mp4.py` automatically passes `--no-sandbox`, probes `channel="chromium"` (`chrome-for-testing`) with Vulkan + `VK_ICD_FILENAMES=/tmp/lytune_nvidia_icd.json` (`--chromium-gl auto`), and uses `h264_nvenc` (`--hwaccel auto`). Avoid installing `libnvidia-gl-*` via `apt-get` inside Colab containers (it can break `nvidia-smi`).
- **Whisper CUDA & PyAV `metadata_errors`**: Switch Colab runtime to **T4 / L4 GPU**; `sync_lyrics.py --whisper-align` decodes audio via FFmpeg 16kHz PCM (`float32`), bypassing PyAV `metadata_errors`, and runs `faster-whisper` on CUDA `float16`.
- **Slow Typing Across Pauses**: Always run `python scripts/sync_lyrics.py song_manifest.json --repace --audit` so `speak_end` matches actual singing speed instead of stretching into instrumental gaps.
- **Gradio `413 File Too Large` on Upload or Temp Link**: `scripts/colab_ui.py` configures `max_file_size="2gb"` and streams Temp File Box uploads chunk-by-chunk with automatic **HTTP 413 -> Gofile (unlimited)** fallback; for very large MP3/WAV inputs (>50 MB), upload via Colab's left **Files (`📁`)** panel into `/content/audio` and pick **Sidebar (`/content`)**.
