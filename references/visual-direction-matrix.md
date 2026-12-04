# Visual Direction Matrix (Mood, Genre & BPM Mapping)

Never pick visuals arbitrarily. Use the track's acoustic signature (`bpm`, `energy_avg`, `spectral_centroid_hz`) and lyrical sentiment to select a visual grammar that feels native to the song.

---

## Master Selection Table

| Song Vibe / Genre | BPM Range | Energy | Theme ID (`assets/themes.json`) | Recommended Variants + `--fx` | Motion Physics |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lo-Fi Coding / Synth Pop / Indie Tech** | 85–122 | Medium (0.30–0.55) | `vscode-neon-tokyo`, `vscode-one-dark-pro`, `vscode-ayu-mirage` | `vscode-cinema`, `macro-cursor-zoom-type`, `cursor-ai-composer` (`--fx typing-zoom`) | Crisp cursor-tracking zoom-pan + line-number pulse |
| **EDM / Phonk / Hyperpop / Trap** | 120–170+ | High (>0.55) | `cyberpunk-glitch`, `crimson-velvet-noir`, `vscode-synthwave-84` | `kinetic-crash-zoom`, `lyrics-karaoke-glow`, `capcut-3d-tilt-bounce` (`--fx beat-punch`) | Aggressive snap (`ease-out-expo`), heavy beat crash-zoom |
| **Galau / Acoustic / Indie Folk / Ballad** | 60–95 | Low (<0.35) | `editorial-film`, `vscode-rose-pine`, `cherry-blossom-night` | `iphone-notes-confession`, `typewriter-carriage-zoom`, `cinema-pause-overlay` (`--fx cinema-239`) | Warm film paper drift, carriage pan, slow crossfade |
| **R&B / Dream Pop / Viral Chat Reels** | 85–118 | Medium | `imessage-midnight-blue`, `spotify-emerald-stage`, `liquid-glass` | `iphone-imessage-typing`, `whatsapp-dark-chat`, `instagram-close-friends` (`--fx iphone-frame`) | Smooth glass bubbles, typing indicators, elastic spring glow |
| **Rock / Punk / Alt / Breakup Diff** | 115–160 | High (>0.50) | `vscode-github-dark`, `vscode-dracula`, `amber-crt-vintage` | `git-diff-story`, `git-merge-conflict`, `google-search-zoom` (`--fx keystroke-shake`) | Stepped keystroke shake, red/green conflict diff cuts |
| **City Pop / Synthwave / Retro 80s** | 95–128 | Medium–High | `vaporwave-crt`, `sunset-miami-drive`, `amber-crt-vintage` | `handycam-rec-viewfinder`, `win95-desktop-dialog`, `vinyl-record-turntable` (`--fx rec-viewfinder`) | Optical REC zoom frame, VHS phosphor glow, vinyl spin |
| **Techno / Minimal / Deep House** | 120–135 | Medium–High | `vscode-vesper-amber`, `matrix-phosphor-green`, `arctic-aurora-borealis` | `cyber-radar-sonar`, `raytracing-wireframe-cube`, `matrix-audio-equalizer` (`--fx gimbal-3d`) | 3D perspective orbit, LED bars, rotating sonar sweep |
| **Chillhop / Jazzhop / Study Beats** | 65–92 | Low–Medium | `lofi-cassette`, `matcha-latte-zen`, `vscode-everforest` | `cassette-tape-deck`, `instagram-notes-lyric`, `instant-polaroid-frame` (`--fx none`) | Warm breathing sway synced to bar |

---

## Section-Level Dynamic Escalation

Even within a single theme, avoid flat repetition from start to finish:
- **Intro / Outro**: Lower particle density (30%), show track metadata badge (`Now Playing` / `git checkout` / cassette label), muted background glow.
- **Verse**: Clean readability priority; standard typography scale (`1.0x`), subtle word-by-word highlight.
- **Pre-Chorus**: Gradually ramp background gradient saturation and waveform amplitude as `energy_envelope` rises.
- **Chorus / Drop**: Activate full beat-pulse camera zoom (`1.00 -> 1.04`), amplify particle speed, highlight `emphasis: true` words in accent font/color, and trigger subtle shockwave rings on detected `onsets`.
- **Instrumental Bridge**: Collapse lyric focus into centered audio visualizer / spinning disc / terminal execution log (`// instrumental_solo --bpm=...`) so the screen never feels dead.

---

## Code-Themed Lyrics Syntax Styles (`code-terminal` Mode)

When generating code-aesthetic music content, vary the syntax framing based on the lyric's emotional tone:
- **Romantic / Yearning**: `const feelings = await remember("${lyric}");`
- **Melancholic / Breakup**: `// TODO: let go — "${lyric}"` or `git revert --hard "${lyric}"`
- **Motivational / Hype**: `while (alive) { push("${lyric}"); }`
- **Reflective / Indie**: `yield* thoughts("${lyric}");`
