# Typography Pairing & Kinetic Choreography Guide

Great lyric videos succeed or fail on **typography hierarchy**, **pacing**, and **legibility under motion**.

---

## Curated Font Pairings (Google Fonts)

| Theme ID | Primary Lyric Font | Accent / Emphasis / HUD Font | Aesthetic Effect |
| :--- | :--- | :--- | :--- |
| `code-terminal` | `JetBrains Mono` (500/700) | `Space Grotesk` (700) | Crisp developer IDE precision with bold modern hook contrast |
| `cyberpunk-glitch` | `Syne` (700/800) | `Space Mono` (400/700) | Wide, futuristic display headlines paired with HUD telemetry |
| `editorial-film` | `Instrument Serif` (400 italic) | `Inter` (400/600) | Poetic cinema subtitles with clean metadata captioning |
| `liquid-glass` | `Plus Jakarta Sans` (700/800) | `DM Sans` (500) | Apple Music-inspired smooth geometric warmth |
| `brutalist-zine` | `Oswald` (700) | `IBM Plex Mono` (500) | Tall, punchy poster typography with technical stamps |
| `vaporwave-crt` | `Orbitron` (700/900) | `VT323` (400) | Retro-futuristic chrome arcade + phosphor terminal |
| `minimal-swiss` | `Inter` (700/800) | `JetBrains Mono` (400) | Swiss International Style clarity and tight tracking |
| `lofi-cassette` | `Fraunces` (600) | `Courier Prime` (400/700) | Warm, slightly nostalgic serif paired with typewriter labels |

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
