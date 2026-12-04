# HTML5 Studio Multi-Variant Engine (90 Variants × 30 Themes × 8 FX)

The renderer in `assets/templates/html-studio/` (`index.html` + `styles.css`) renders all **90 layout variants**, **30 color themes**, and **8 universal Camera & Frame FX overlays** from a single `song_manifest.json`:

1. **URL & Manifest Overrides (`boot()`)**:
   - `?variant=<id>` (any of 90 IDs in `assets/variants.json`), `?theme=<id>` (loaded dynamically from `themes.json`), and `?fx=<mode>` (`none`, `typing-zoom`, `keystroke-shake`, `beat-punch`, `gimbal-3d`, `rec-viewfinder`, `iphone-frame`, `cinema-239`).
   - At `boot()`, inactive `.variant-host` nodes are pruned from the DOM (keeping only the active host) and Google Fonts load solely for the active theme's `primary_font` and `accent_font`.
2. **Code-Cinema & Zoom-Typing Modes** (`vscode-cinema`, `git-diff-story`, `macro-cursor-zoom-type`, `google-search-zoom`, `typewriter-carriage-zoom`, `arc-browser-url-zoom`, `sublime-minimap-zoom`):
   - Types `line.code_line` in sync with `(line.start -> line.speak_end)`, highlights syntax tokens (`s-kw`, `s-fn`, `s-id`, `s-prop`, `s-str`, `s-cmt`), and drives perspective 3D gimbal or horizontal cursor-tracking pan/zoom transforms.
   - `vscode-cinema` pulls back for an outro zoom-out while typing `git add`, `git commit`, and `git push`.
3. **Canvas, Viral Social & Universal Frame FX (`applyGlobalFx`)**:
   - Canvas-driven variants (`raytracing-wireframe-cube`, `cyber-radar-sonar`, `matrix-audio-equalizer`, `shader-audio-orb`, `ascii-donut-terminal`) and viral social frames (`iphone-imessage-typing`, `whatsapp-dark-chat`, `tiktok-live-stream`, `capcut-3d-tilt-bounce`) compose cleanly under `#fx-frame-overlay` (`rec-viewfinder`, `iphone-frame`, `cinema-239`).
4. **High-Throughput Colab & CLI Capture (`render_html_to_mp4.py`)**:
   - Probes `channel="chromium"` (`chrome-for-testing`) Vulkan GPU rasterization on NVIDIA Linux/Colab before EGL/CPU fallback, spawns parallel shard workers (`--workers`), captures in-memory CDP JPEG frames (`--jpeg-quality 86`), and encodes via `h264_nvenc` or `libx264`.

---

## Deterministic Time Control (`__LYRIC_STUDIO__`)

For headless MP4 export, `index.html` exposes:

```js
window.__LYRIC_STUDIO__ = {
  ready: true,
  seekTo(timeSeconds) { ... }
};
```

- **Interactive Browser Mode** (default): Plays `<audio>` via HTML5 Audio, updating `renderFrame(audio.currentTime)` on `requestAnimationFrame`.
- **Deterministic Render Mode** (`?render=1`): Hides play controls and pauses autoplay; `scripts/render_html_to_mp4.py` calls `seekTo(t)` frame-by-frame and pipes JPEG buffers directly into FFmpeg (`image2pipe`).

---

## Semantic Code-Lyric Authoring Tips

When editing `song_manifest.json` for `code-terminal`, populate `code_line` and optional `diagnostic` on each lyric object:

```json
{
  "index": 4,
  "start": 11.9,
  "end": 16.06,
  "text": "Kamu tak apa",
  "code_line": "  if (!ada(luka)) return kamu.takApa();",
  "diagnostic": {
    "type": "ok",
    "message": "✓ 0 errors • resolved: kamu"
  }
}
```

For painful/emotional lines, use `"type": "err"` and `"word": "pedih"` so the engine underlines the target token with a wavy red squiggle and pops an inline `! RangeError` pill once typing reaches that line.
