# Typography Pairing & Kinetic Choreography Guide

Great lyric videos succeed or fail on **typography hierarchy**, **pacing**, and **legibility under motion**.

---

## Curated Font Pairings (Google Fonts)

| Theme ID (`assets/themes.json`) | Primary Monospace Font | Accent / Display Font | Aesthetic Effect |
| :--- | :--- | :--- | :--- |
| `vscode-neon-tokyo` / `code-terminal` | `JetBrains Mono` (600) | `Space Grotesk` (700) | Crisp developer IDE precision with bold modern hook contrast |
| `cyberpunk-glitch` / `crimson-velvet-noir` | `Space Mono` / `JetBrains Mono` | `Syne` (700) | Wide, futuristic display headlines paired with HUD telemetry |
| `editorial-film` / `vscode-rose-pine` | `Courier Prime` / `JetBrains Mono` | `Instrument Serif` (italic) | Poetic cinema subtitles with clean metadata captioning |
| `liquid-glass` / `spotify-emerald-stage` | `JetBrains Mono` (700) | `Plus Jakarta Sans` (700) | Apple Music / Spotify-inspired smooth geometric warmth |
| `amber-crt-vintage` | `IBM Plex Mono` (700) | `Oswald` (700) | Tall, punchy retro BIOS & thermal receipt typography |
| `vaporwave-crt` / `vscode-synthwave-84` | `Space Mono` / `JetBrains Mono` | `Orbitron` (700) | Retro-futuristic chrome arcade + phosphor terminal |
| `vscode-github-dark` / `imessage-midnight-blue` | `JetBrains Mono` (600) | `Inter` (700) | Crisp iOS / GitHub UI clarity and tight tracking |
| `lofi-cassette` / `vscode-everforest` | `Courier Prime` / `IBM Plex Mono` | `Fraunces` (600) | Warm, slightly nostalgic serif paired with typewriter labels |

---

## Safe Zones & Sizing Rules

### 1. Vertical Video (`1080x1920`, 9:16 — TikTok / Reels / Shorts)
Platform UI covers the right edge (like/comment/share buttons) and bottom 20% (caption/audio ticker).
- **Safe Text Box**: `padding: 180px 110px 300px 72px`
- **Primary Lyric Font Size**: `56px–72px` (never exceed 5–6 words per visual line; wrap cleanly).
- **Line Height**: `1.18–1.28` for display sans; `1.35` for monospace code blocks.

### 2. Widescreen (`1920x1080`, 16:9 — YouTube / Desktop)
- **Safe Text Box**: `padding: 100px 180px`
- **Primary Lyric Font Size**: `64px–88px`
- Use multi-line Apple Music scroll mode (previous dimmed line above, active glowing line center, upcoming dimmed line below) or full-width terminal editor window.

### 3. Square (`1080x1080`, 1:1 — Feed / Canvas)
- **Safe Text Box**: `padding: 110px 96px`
- **Primary Lyric Font Size**: `50px–64px`

---

## Kinetic Word Choreography Rules

1. **Contrast Through Emphasis**: Mark 1–2 emotionally heavy words per line (`emphasis: true`). Render them with:
   - Accent color (`palette.accent`), AND
   - Either italic serif swap (`editorial-film`), scale pop (`1.12x`), underline highlight, or glowing text-shadow.
2. **Staggered Entrance**: Words should enter within `40ms–80ms` of their spoken timestamp, never all at once unless it is a sharp beat drop.
3. **Readability Floor**: Active lines must maintain WCAG AA contrast (`>= 4.5:1`) against the animated background; always place a subtle radial scrim behind text over bright gradients/particles.
4. **Prevent Orphan Words**: Avoid leaving a single 2–3 letter word alone on the final line; balance line breaks symmetrically when lines exceed 28 characters.
