# HTML5 Studio & VS Code Cinema Engine

The default renderer in `assets/templates/html-studio/` provides two distinct visual modes driven by `song_manifest.json`:

1. **VS Code Cinema Mode (`art_direction.theme === "code-terminal"`)**:
   - Renders a full-bleed dark-room VS Code workspace (`1120x1320` virtual canvas) inside a 3D perspective camera rig (`.vscode-camera`).
   - Types each `line.code_line` **character-by-character** in sync with the vocal window `(line.start -> line.end)`.
   - Applies phosphor OLED neon syntax highlighting (`s-kw`, `s-fn`, `s-id`, `s-prop`, `s-str`, `s-cmt`), git diff gutter bars (`added` / `modified`), and inline VS Code diagnostic pills (`diagnostic: { type: "err" | "ok", word, message }`).
   - Uses smooth gimbal interpolation (`camTargetFor()`) so the macro camera follows the typing cursor across 3D angles, then executes a full **zoom-out** during the final 2.6 seconds while the integrated terminal types `git add`, `git commit`, and `git push`.

2. **Non-Code Kinetic Stage (`cyberpunk-glitch`, `editorial-film`, `liquid-glass`, etc.)**:
   - Displays bold kinetic typography with beat-synced scale pulses and a live bottom Canvas audio spectrum.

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
