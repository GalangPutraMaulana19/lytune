---
name: lyric-code-studio
description: >-
  Generate code-driven music and lyric video content (Reels/TikTok 9:16, YouTube 16:9, Square 1:1, or interactive web players) locally or on Google Colab from a local audio file (.mp3/.wav/.flac/.m4a) OR by searching for a song title and artist automatically. Supports 10 distinct code-lyric visual variants (VS Code Cinema 3D macro, Git Diff Story, Terminal CLI Stream, Split Code+Kinetic Output, Matrix CRT HUD, Jupyter Notebook Editorial, API Postman JSON, Git Commit Timeline, AI Coding Agent Stream, Liquid Glass Vinyl+Code) × 12 curated color themes, Whisper/offset vocal sync calibration, and lightweight 30-second default compilation. Make sure to use this skill whenever the user asks to create music/song content using code, coding-themed lyric videos, kinetic typography edits, audio visualizers, or wants to turn an MP3 or song title into a stylized programmed video.
---

# Lytune — Lyric Code Studio

Turn any song—from a local audio file, an auto-searched track, or user-provided lyrics—into **programmatic, vocal-synced music video content** where code aesthetics, typography, camera choreography, and colors match the song's mood and energy.

This skill is designed to be **flexible**: run it locally (Windows/macOS/Linux), in **Google Colab** (`lytune_colab.ipynb` with GPU-accelerated Whisper), or export a modular **Remotion** React project.

---

## Flexible Decision Tree

1. **Execution Environment**:
   - **Local Machine**: Run the Python CLI scripts directly (`ffmpeg` + `playwright` + `numpy`).
   - **Google Colab / Cloud Linux VM**: Use [lytune_colab.ipynb](./lytune_colab.ipynb) or run the same CLI scripts (`render_html_to_mp4.py` auto-enables `--no-sandbox` on Linux/Colab, and `sync_lyrics.py` auto-detects CUDA GPU for `faster-whisper`).

2. **Audio & Lyric Input Modes**:
   - **Local Audio (`.mp3`/`.wav`/`.m4a`/`.flac`)**: Pass `--input <file>` to `acquire_audio.py`. Optionally pass `--query "<Artist - Title>"` to fetch matching `.lrc` from LRCLIB.
   - **Auto-Search ("Dicariin")**: Pass `--query "<Artist - Title>"` to fetch synced `.lrc` via LRCLIB and audio via `yt-dlp` (with iTunes 30s preview fallback).
   - **Custom / Pasted Lyrics**: If no `.lrc` exists or the user provides custom lines, write a `.lrc` (or inject lines into `song_manifest.json`) and align with `sync_lyrics.py --whisper-align` or `--anchor-line`.

3. **Duration & Aspect Ratio**:
   - **Lightweight Default**: `--clip-duration 30` (auto-selects the highest-energy 30s chorus highlight so compiling stays fast). Pass `--clip-duration 0` for the full track, or `--clip-start` / `--clip-end` for an exact window.
   - **Aspect Ratios**: `9:16` (`1080x1920`, Reels/TikTok/Shorts), `16:9` (`1920x1080`, YouTube), `1:1` (`1080x1080`, Feed).

4. **Visual Variant × Theme Pairing (10 Variants × 12 Themes = 120 Combinations)**:
   - Mix and match freely—or customize colors/fonts/code language (`ts`, `py`, `rs`, `bash`) directly in `song_manifest.json`!
   - **10 Visual Variants (`assets/variants.json`)**:
     - `vscode-cinema` — Full-bleed VS Code workspace with 3D macro gimbal camera tracking character-by-character typing, phosphor OLED syntax glow, inline error/ok diagnostics, and zoomed-out `git push` terminal outro.
     - `git-diff-story` — Code-review PR Diff (`- old feelings` red strikethrough vs `+ new realizations` green added lines) with 3D macro camera glide.
     - `terminal-cli-stream` — Live `zsh/tmux` terminal streaming lyric commands/stdout logs with animated ASCII progress & amplitude bars.
     - `chat-compiler-split` — Dual-pane vertical split: live code typing on top + bold kinetic typography preview below.
     - `matrix-hacker-hud` — High-contrast CRT phosphor HUD with falling code rain, beat radar rings, and chromatic glitch headlines.
     - `notebook-markdown` — Jupyter-style cells alternating `In [n]:` code with editorial serif `Out [n]:` lyric cards.
     - `api-postman-response` — REST API client (`POST /api/v1/... -> 200 OK`) streaming syntax-highlighted JSON lyric payloads with live latency telemetry.
     - `git-blame-timeline` — Vertical glowing Git branch graph (`HEAD -> main`) rendering each lyric as a commit node with short SHA hash.
     - `ai-chat-prompt` — AI coding assistant thread with user prompt bubble, streaming code block, and live `tok/s` counter.
     - `spotify-code-card` — Frosted liquid glass player card with BPM-synced spinning vinyl ring, word-highlighted lyrics, and floating code pill.
   - **12 Theme Palettes (`assets/themes.json`)**:
     - Dev/IDE: `vscode-neon-tokyo`, `vscode-catppuccin`, `vscode-dracula`, `vscode-gruvbox`, `vscode-nord-frost`, `vscode-monokai-pro`, `code-terminal`.
     - Artistic Mood: `cyberpunk-glitch`, `editorial-film`, `liquid-glass`, `vaporwave-crt`, `lofi-cassette`.

---

## Step-by-Step Workflow

### Phase 1: Acquire Audio & Synced Lyrics

```bash
# Auto-search song + synced .lrc
python scripts/acquire_audio.py --query "Hindia - Evaluasi" --out ./workspace/media

# Or use local MP3 + lookup matching .lrc
python scripts/acquire_audio.py --input "./lagu.mp3" --query "Hindia - Evaluasi" --out ./workspace/media
```

### Phase 2: Analyze Audio, Build Manifest & Calibrate Vocal Sync

```bash
# 1. Parse .lrc into word-level tokens with natural vocal `speak_end`
python scripts/parse_lrc.py --lrc ./workspace/media/lyrics.lrc --out ./workspace/lyrics_tokens.json

# 2. Extract BPM, beats, energy envelope & auto-pick best 30s chorus window
python scripts/analyze_audio.py \
  --audio ./workspace/media/audio.mp3 \
  --lyrics ./workspace/lyrics_tokens.json \
  --title "Evaluasi" --artist "Hindia" \
  --theme vscode-neon-tokyo --variant vscode-cinema \
  --aspect 9:16 --clip-duration 30 \
  --out ./workspace/song_manifest.json

# 3. Calibrate & verify audio-lyric sync (CRITICAL: prevents drift & slow typing across pauses)
python scripts/sync_lyrics.py ./workspace/song_manifest.json --repace --audit

# Optional: fix intro/preview offset OR force-align vocals via faster-whisper (auto GPU on Colab)
# python scripts/sync_lyrics.py ./workspace/song_manifest.json --anchor-line 0 --anchor-time 2.20 --repace
# python scripts/sync_lyrics.py ./workspace/song_manifest.json --whisper-align --audio ./workspace/media/audio.mp3 --repace

# 4. Validate schema & WCAG contrast
python scripts/validate_manifest.py ./workspace/song_manifest.json
```

**Why sync calibration matters**:
- Online `.lrc` files frequently drift `0.5s–3.0s` against YouTube/album masters or iTunes 30s previews.
- `--repace` clamps each line's `speak_end` to natural syllable duration so code finishes typing right when the singer finishes the phrase instead of stretching slowly across silent pauses.
- Beat-snapping (`--snap-beats`) is **off by default** so vocal timing is never distorted onto noisy beats.

### Phase 3: Semantic Code-Lyric Authoring

For code-driven variants (`vscode-cinema`, `git-diff-story`, `terminal-cli-stream`, `notebook-markdown`), elevate the output by writing poetic `code_line` entries (and optional `diff_old` + `diagnostic`) inside `song_manifest.json` instead of generic `console.log("...")`:
- `"aku masih rindu"` → `  await aku.masih("rindu");`
- `"walau pedih kali ini"` → `  walau.pedih("kali ini").bersama(kamu);` + `diagnostic: { "type": "err", "word": "pedih", "message": "! RangeError: \"pedih\"" }`
- `"kamu tak apa"` → `  if (!ada(luka)) return kamu.takApa();` + `diagnostic: { "type": "ok", "message": "✓ 0 errors • resolved: kamu" }`

### Phase 4: Visual QA & Render (Single or Multi-Variant Batch)

Copy `assets/templates/html-studio/*`, `song_manifest.json`, and the audio file into `./workspace/studio/`, then run QA keyframes before rendering MP4:

```bash
# Quick 5-keyframe visual QA
python scripts/render_html_to_mp4.py \
  --studio-dir ./workspace/studio \
  --manifest ./workspace/studio/song_manifest.json \
  --audio ./workspace/studio/audio.mp3 \
  --out ./workspace/keyframes --keyframes-only

# Render single 30s MP4 (fast in-memory JPEG image2pipe -> H.264 + AAC)
python scripts/render_html_to_mp4.py \
  --studio-dir ./workspace/studio \
  --manifest ./workspace/studio/song_manifest.json \
  --audio ./workspace/studio/audio.mp3 \
  --out ./workspace/final_30s.mp4 \
  --width 1080 --height 1920 --fps 30 --max-duration 30

# Or batch-compile multiple 30s variant:theme combos at once
python scripts/render_variants.py \
  --studio-dir ./workspace/studio \
  --manifest ./workspace/studio/song_manifest.json \
  --audio ./workspace/studio/audio.mp3 \
  --out-dir ./workspace/variants_30s --fps 30 --max-duration 30
```

For React/TypeScript video codebases instead of HTML5 Studio, use `assets/templates/remotion-starter/` and read [references/engine-remotion.md](./references/engine-remotion.md).

---

## Reference & Asset Map

| Resource | Purpose |
| :--- | :--- |
| [lytune_colab.ipynb](./lytune_colab.ipynb) | Ready-to-run Google Colab notebook (T4 GPU Whisper + 30s MP4 export) |
| [references/architecture.md](./references/architecture.md) | `song_manifest.json` contract & pipeline architecture |
| [references/visual-direction-matrix.md](./references/visual-direction-matrix.md) | Mapping song mood/BPM/genre to variants & palettes |
| [references/typography-pairing.md](./references/typography-pairing.md) | Font pairings, sizing, and 9:16 / 16:9 safe zones |
| [references/engine-html-canvas.md](./references/engine-html-canvas.md) | Customizing the 6-variant HTML Studio renderer |
| [references/engine-remotion.md](./references/engine-remotion.md) | Building modular Remotion React compositions |
| [references/troubleshooting.md](./references/troubleshooting.md) | Fixing sync drift, Colab/Linux sandbox flags, fonts, or clipping |
| `assets/variants.json` & `assets/themes.json` | Catalog of 6 visual variants & 12 curated color themes |
| `assets/manifest.schema.json` | JSON Schema validated by `scripts/validate_manifest.py` |
| `examples/sample-manifest-code-lofi.json` | Reference manifest with `code_line` & `diagnostic` fields |
