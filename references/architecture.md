# Architecture & `song_manifest.json` Specification

Lyric Code Studio separates **Audio Analysis**, **Art Direction**, and **Visual Rendering** using a single declarative contract: `song_manifest.json`. Because every renderer (HTML5 Canvas Studio, Remotion React, or custom scripts) reads this exact manifest, you can swap visual themes or aspect ratios in seconds without re-analyzing audio or re-timing lyrics.

---

## Pipeline Data Flow

```text
[Local MP3 or "Artist - Title"]
        │
        ▼  scripts/acquire_audio.py
  audio.mp3 + lyrics.lrc + acquisition_meta.json
        │
        ▼  scripts/parse_lrc.py
  lyrics_tokens.json  (word-level syllable timing + emphasis flags)
        │
        ▼  scripts/analyze_audio.py
  song_manifest.json  (track + beats + energy_envelope + art_direction + lyrics)
        │
        ▼  scripts/sync_lyrics.py (--repace / --whisper-align CUDA / --offset)
  Calibrated Manifest
        │
        ▼  scripts/validate_manifest.py
  Verified Manifest
        ├──► HTML5 Studio (index.html + styles.css + ?fx=...) ──► Playwright (Vulkan/CDP) + FFmpeg (NVENC) ──► .mp4
        ├──► Colab Gradio Studio (scripts/colab_ui.py) ──► Single MP4 or ALL (90 Variants -> ZIP)
        ├──► GitHub Pages Browser Studio (docs/) ──► Canvas2D + WebAudio + MediaRecorder ──► PNG / MP4
        └──► Remotion Starter (Root.tsx + LyricVideo.tsx) ──► npx remotion render ──► .mp4
```

---

## Key Sections of `song_manifest.json`

1. **`track`**:
   - `title`, `artist`, `audio_file`: Display metadata & relative audio filename.
   - `duration_sec`: Total track length.
   - `clip_start`, `clip_end`: Active render window. Use this to slice a 30–60s chorus highlight for Reels/TikTok without trimming the source MP3 manually.

2. **`audio_analysis`**:
   - `bpm`: Detected tempo (used for pulse decay & transition speed).
   - `beats`: Array of beat timestamps in seconds. Renderers compute `nearestBeatDelta(t)` to trigger kick-synced scale pulses or flash borders.
   - `onsets`: Percussive transient hits (snares, claps, vocal attacks).
   - `energy_envelope`: Downsampled RMS amplitude points `[{ "t": 0.05, "e": 0.42 }, ...]` normalized to `[0.0, 1.0]`. Linearly interpolated at render time (`60fps`) to drive glow radius, waveform bar heights, and particle velocity.
   - `sections`: Macro structure (`intro`, `verse`, `pre_chorus`, `chorus`, `bridge`, `outro`) so background intensity can escalate during choruses.

3. **`art_direction`**:
   - `theme`: One of the **30** preset IDs from `assets/themes.json`.
   - `variant`: One of the **90** layout variant IDs from `assets/variants.json` (`vscode-cinema`, `macro-cursor-zoom-type`, `iphone-imessage-typing`, etc.).
   - `fx` *(optional)*: One of the **8** universal camera/frame FX modes (`none`, `typing-zoom`, `keystroke-shake`, `beat-punch`, `gimbal-3d`, `rec-viewfinder`, `iphone-frame`, `cinema-239`).
   - `mood`: Semantic mood tag (`hype_electronic`, `melancholic_warm`, `focused_groove`, etc.).
   - `aspect_ratio`: `"9:16"`, `"16:9"`, or `"1:1"`.
   - `palette`: `bg`, `surface`, `text`, `accent`, `muted`, `secondary_accent`, and `syntax`.
   - `typography`: `primary_font`, `accent_font`, `weight`, `letter_spacing`, `line_height`.
   - `motion`: `curve`, `beat_pulse`, `particles`, `code_language` (`ts`, `py`, `rs`, `bash`).

4. **`lyrics`**:
   - Array of line objects with `index`, `start`, `end`, `speak_end`, `text`, `code_line`, optional `diff_old` & `diagnostic`, `is_instrumental`, `beat_snapped`, and `words[]`.
   - Each word object includes `text`, `start`, `end`, and `emphasis` (`true` triggers accent styling, italic/serif swap, or kinetic pop).
