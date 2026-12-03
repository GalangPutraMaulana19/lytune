# Visual Direction Matrix (Mood, Genre & BPM Mapping)

Never pick visuals arbitrarily. Use the track's acoustic signature (`bpm`, `energy_avg`, `spectral_centroid_hz`) and lyrical sentiment to select a visual grammar that feels native to the song.

---

## Master Selection Table

| Song Vibe / Genre | BPM Range | Energy | Theme ID | Visual Grammar & Shader FX | Motion Physics |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lo-Fi Coding / Synth Pop / Indie Tech** | 85–122 | Medium (0.30–0.55) | `code-terminal` | IDE editor window, syntax-highlighted lyrics as code statements, blinking cursor, live audio spectrum bar in footer | Crisp typewriter + beat-synced line-number pulse |
| **EDM / Phonk / Hyperpop / Trap** | 120–170+ | High (>0.55) | `cyberpunk-glitch` | Dark obsidian void, neon cyan/magenta chromatic aberration on kick, scanlines, radial shockwaves | Aggressive exponential snap (`ease-out-expo`), high beat scale (`+12%`) |
| **Galau / Acoustic / Indie Folk / Ballad** | 60–95 | Low (<0.35) | `editorial-film` | Warm charcoal/cream paper, subtle 35mm film grain, soft radial vignette, minimal progress hairline | Gentle drift (`cubic-bezier(0.22, 1, 0.36, 1)`), slow opacity crossfade |
| **R&B / Dream Pop / Modern Pop** | 85–118 | Medium | `liquid-glass` | Slow-morphing dual/tri-color mesh gradient, frosted glass lyric pills, soft ambient bloom | Elastic spring highlighting on active word |
| **Rock / Punk / Alt / Grunge** | 115–160 | High (>0.50) | `brutalist-zine` | High-contrast halftone dot overlay, raw border boxes, slight jitter on snare onsets | Stepped hard cuts, asymmetric stagger |
| **City Pop / Synthwave / Retro 80s** | 95–128 | Medium–High | `vaporwave-crt` | CRT phosphor scanlines, horizon perspective grid, magenta-to-amber sunset glow | VHS tracking shimmer on section changes |
| **Techno / Minimal / Deep House** | 120–135 | Medium–High | `minimal-swiss` | Pure monochrome + single electric accent, strict Swiss grid dividers, clip-path mask reveals | Mechanical linear/quartic precision |
| **Chillhop / Jazzhop / Study Beats** | 65–92 | Low–Medium | `lofi-cassette` | Warm amber/mocha card, rotating reel/vinyl HUD, gentle falling rain/dust particles | Breathing sine sway synced to bar |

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
