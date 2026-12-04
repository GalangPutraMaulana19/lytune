# Remotion (React + TypeScript) Engine Guide

Use the Remotion starter in `assets/templates/remotion-starter/` when the user wants a modular React codebase they can edit in VS Code, preview in Remotion Studio, or render via `npx remotion render`.

---

## Setup & Preview

```bash
cd remotion-project
npm install
# Copy generated files into public/
cp ../song_manifest.json public/song_manifest.json
cp ../audio.mp3 public/audio.mp3

# Launch interactive preview studio
npx remotion studio

# Render 9:16 Reels/TikTok MP4
npx remotion render src/index.ts LyricReels out/video.mp4

# Colab T4 / L4 GPU Render Flags (Vulkan raster + NVENC hardware encode)
npx remotion render src/index.ts LyricReels out/video.mp4 --chrome-mode=chrome-for-testing --gl=vulkan --hardware-acceleration=if-possible --image-format=jpeg
```

---

## Architecture Inside `src/LyricVideo.tsx`

- **Frame-to-Seconds Mapping**:
  `const t = clipStart + frame / fps;` — all animations derive deterministically from `t` (never `Date.now()` or CSS `@keyframes`).
- **Beat Impulse Helper**:
  Finds the most recent beat `b <= t` from `manifest.audio_analysis.beats` and computes an exponential decay `Math.exp(-(t - b) * 9)` so kick hits produce crisp, physical camera zoom or glow bursts.
- **Energy Envelope Lookup**:
  Binary-searches or linearly interpolates `manifest.audio_analysis.energy_envelope` to drive visualizer bar heights continuously.
- **Word-Level Spring Entrance**:
  Uses Remotion's `spring({ frame: frame - wordStartFrame, fps, config: { damping: 14, stiffness: 180 } })` for snappy, overshoot-free kinetic typography.

---

## Registered Compositions (`src/Root.tsx`)

- `LyricReels`: `1080x1920` @ 60fps (Vertical TikTok/Reels/Shorts)
- `LyricWide`: `1920x1080` @ 60fps (YouTube 16:9)
- `LyricSquare`: `1080x1080` @ 60fps (Instagram Feed / Album Teaser)
