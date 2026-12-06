---
name: lyric-code-studio
description: >-
  Generate code-driven music and lyric video content (Reels/TikTok 9:16, YouTube 16:9, Square 1:1, or interactive web players) locally or on Google Colab from a local audio file (.mp3/.wav/.flac/.m4a) OR by searching for a song title and artist automatically. Supports 110 distinct code-lyric visual variants × 40 curated color themes × 8 camera/frame FX (4,400 base combinations), CDP-accelerated rendering, Whisper/offset vocal sync calibration, and lightweight 30-second default compilation. Make sure to use this skill whenever the user asks to create music/song content using code, coding-themed lyric videos, kinetic typography edits, audio visualizers, or wants to turn an MP3 or song title into a stylized programmed video.
---

# Lytune — Lyric Code Studio

Turn any song—from a local audio file, an auto-searched track, or user-provided lyrics—into **programmatic, vocal-synced music video content** where code aesthetics, typography, camera choreography, and colors match the song's mood and energy.

This skill is designed to be **flexible**: run it locally (Windows/macOS/Linux), in **Google Colab** (`lytune_colab.ipynb` with GPU-accelerated Whisper), or export a modular **Remotion** React project.

---

## Agent Self-Install & Auto-Update Protocol (No Manual Clone Needed)

If the user asks you to **install** or **update** Lytune (or pasted `https://raw.githubusercontent.com/josskixg/lytune/main/SKILL.md` for you to follow), handle installation/update yourself without asking the user to run manual terminal commands:

1. **Locate Skill Directory**: Check existing folders in order (`~/.agents/skills/lyric-code-studio`, `~/.claude/skills/lyric-code-studio`, `~/.config/opencode/skills/lyric-code-studio`, `~/.gemini/config/skills/lyric-code-studio`, or workspace `.agents/skills/lyric-code-studio`). If none exists yet, default to `~/.agents/skills/lyric-code-studio` (or the active agent's skill root).
2. **Install or Update Automatically**:
   - **If `<skill_dir>/.git` exists**: run `git -C "<skill_dir>" pull --ff-only origin main`.
   - **Else if `git` is installed and `<skill_dir>` is missing**: run `git clone --depth 1 https://github.com/josskixg/lytune.git "<skill_dir>"`.
   - **Zero-Git Python Fallback** (works even without `git` installed): download `https://github.com/josskixg/lytune/archive/refs/heads/main.zip` with `urllib.request` + `zipfile` and extract/overwrite `lytune-main/*` directly into `<skill_dir>`.
3. **Verify & Confirm**: Inspect `<skill_dir>/assets/variants.json` and `<skill_dir>/assets/themes.json` to confirm the installed variant/theme counts (currently 110 variants × 40 themes × 8 FX), check `python` / `ffmpeg` availability if the user wants to render locally, and confirm ready status.
- **Google Colab (`lytune_colab.ipynb`)**: **Step 1** automatically pulls updates from GitHub (`git -C /content/lytune pull origin main`).
- **Repo Maintainer Sync**: When adding presets directly in this repository, run `python scripts/validate_manifest.py --sync-skill-md --check-catalogs` to auto-refresh `SKILL.md` and validate parity.

---

## Flexible Decision Tree

1. **Execution Environment**:
   - **Local Machine**: Run the Python CLI scripts directly (`ffmpeg` + `playwright` + `numpy`) with parallel Chromium sharding (`--workers`), hardware NVENC/libx264, and `--fx` camera/frame overlays.
   - **Google Colab / Cloud Linux VM**: Use [lytune_colab.ipynb](./lytune_colab.ipynb) or [scripts/colab_ui.py](./scripts/colab_ui.py) (Gradio Web Studio). Auto-enables `--no-sandbox` on Linux/Colab, locks `channel="chromium"` (`chrome-for-testing`) + `VK_ICD_FILENAMES` Vulkan GPU rasterization on T4/L4, detects CUDA GPU (`float16`) for `faster-whisper`, encodes with `h264_nvenc`, streams `ALL (90 Variants -> ZIP)` batch builds, shows a live GPU/pipeline log, and handles large MP4/ZIP uploads (`max_file_size="2gb"` + streaming Gofile fallback fixing HTTP `413 File Too Large`).
   - **Zero-Install Browser Studio**: Use `docs/index.html` (GitHub Pages) for pure client-side `Canvas2D` + WebAudio + `MediaRecorder` rendering to PNG frames and MP4/WebM videos using the user's own GPU/CPU.
   - **Modular React Video Codebase**: Copy and render `assets/templates/remotion-starter/` via Remotion.

2. **Audio & Lyric Input Modes**:
   - **Local Audio (`.mp3`/`.wav`/`.m4a`/`.flac`)**: Pass `--input <file>` to `acquire_audio.py`. Optionally pass `--query "<Artist - Title>"` to fetch matching `.lrc` from LRCLIB.
   - **Auto-Search ("Dicariin")**: Pass `--query "<Artist - Title>"` to fetch synced `.lrc` via LRCLIB and audio via `yt-dlp` (with iTunes 30s preview fallback).
   - **Custom / Pasted Lyrics**: If no `.lrc` exists or the user provides custom lines, write a `.lrc` (or inject lines into `song_manifest.json`) and align with `sync_lyrics.py --whisper-align` or `--anchor-line`.
   - **Photo & Cover Art Mode (`--photo`)**: Pass `--photo <image>` to `analyze_audio.py`, `render_html_to_mp4.py`, or `render_variants.py` (or upload in Colab UI / Browser Studio) for photo-first Wrapped, Lockscreen, Magazine, Polaroid, Vinyl, and VHS layouts. If omitted, `acquire_audio.py` auto-extracts embedded MP3 cover art (`cover.jpg`) or falls back to a procedural aura gradient.

3. **Duration & Aspect Ratio**:
   - **Lightweight Default**: `--clip-duration 30` (auto-selects the highest-energy 30s chorus highlight so compiling stays fast). Pass `--clip-duration 0` for the full track, or `--clip-start` / `--clip-end` for an exact window.
   - **Aspect Ratios**: `9:16` (`1080x1920`, Reels/TikTok/Shorts), `16:9` (`1920x1080`, YouTube), `1:1` (`1080x1080`, Feed).

<!-- AUTO-CATALOG:START -->
4. **Visual Variant × Theme × Camera/Frame FX Pairing (110 Variants × 40 Themes × 8 FX = 4,400 Base Combos)**:
   - Mix and match freely—or combine any variant with `--fx` (`none`, `typing-zoom`, `keystroke-shake`, `beat-punch`, `gimbal-3d`, `rec-viewfinder`, `iphone-frame`, `cinema-239`)!
   - **110 Visual Variants (`assets/variants.json`)**:
     - `vscode-cinema` — Full-bleed VS Code workspace with 3D macro gimbal camera tracking the live typing cursor, phosphor OLED syntax glow, inline error/ok diagnostics, git gutter bars, and zoomed-out git push terminal outro.
     - `git-diff-story` — Code-review diff view contrasting previous emotions (- red removed lines) against new realizations (+ green added lines), complete with commit hash header, diff counters, and 3D macro camera glide.
     - `terminal-cli-stream` — Full-screen zsh/tmux developer terminal streaming live commands, lyric stdout logs, animated ASCII progress bars, and real-time audio spectrum telemetry.
     - `chat-compiler-split` — Dual-pane vertical layout: top pane types poetic syntax-highlighted code in real time while the bottom live-preview pane renders bold kinetic display typography synced to every word and beat.
     - `matrix-hacker-hud` — High-contrast CRT phosphor terminal with falling code rain, concentric beat-reactive radar rings, chromatic glitch bursts on kicks, and oversized monospace lyric statements.
     - `notebook-markdown` — Jupyter-inspired notebook alternating compact code cells (In [n]:) with warm editorial serif/markdown rendered output cards (Out [n]:) that glide into focus smoothly.
     - `api-postman-response` — REST API client UI (POST /api/v1/feelings -> 200 OK) streaming live syntax-highlighted JSON lyric payloads, HTTP status badges, and beat-reactive latency telemetry.
     - `git-blame-timeline` — Vertical glowing Git branch graph (HEAD -> main) where each lyric lands as a timestamped commit node with short SHA hash, conventional tag, and smooth vertical scroll.
     - `ai-chat-prompt` — Modern AI assistant thread pairing a concise lyric prompt with a streaming syntax-highlighted code block, live token-speed indicator, and animated cursor.
     - `spotify-code-card` — Frosted glass music player card with BPM-synced rotating vinyl ring, bold word-highlighted lyrics, audio visualizer bars, and a translucent floating poetic code pill.
     - `vim-neovim-zen` — Minimalist distraction-free Neovim buffer with relative line numbers, block modal cursor, floating lyric banner, and two-row lualine status bar.
     - `docker-ci-pipeline` — GitHub Actions / Docker multi-stage build runner with 4-step live pipeline stepper, streaming timestamped build logs, and progress telemetry.
     - `sql-database-query` — Database client executing a live-typed SELECT query over feelings and rendering an interactive result grid with active row highlight and energy meter.
     - `debugger-stacktrace` — IDE step-debugger paused on active lyric breakpoints with live watch expression state, memory telemetry, and synchronized call-stack frames.
     - `macos-spotlight-cmd` — Frosted-glass Spotlight/Raycast command palette modal featuring word-highlighted lyric search queries, live-typing action code, and shortcut hints.
     - `bsod-kernel-panic` — Theme-adaptive fatal exception crash screen with oversized chromatic glitch lyric statements, fault-address code registers, and core-dump progress.
     - `slack-dev-thread` — Engineering team channel thread where each lyric arrives as a live message with avatar badge, embedded code block, beat-reactive reactions, and typing indicator.
     - `audio-oscilloscope-ide` — Dual-trace harmonic audio oscilloscope and 32-band spectrum canvas paired with bold word-highlighted lyrics and a live-coding TidalCycles/TS deck.
     - `kanban-sprint-board` — Editorial sprint tracker displaying each lyric as an active ticket card with priority badge, live-typed implementation snippet, and 3-lane sprint flow.
     - `retro-bios-boot` — Double-bordered CRT Award BIOS POST screen with hardware diagnostics, [ OK ] / [LOAD] boot log lines, block cursor, and function-key footer.
     - `chrome-devtools-network` — Browser Network Inspector streaming POST /lyric requests with staggered waterfall timing bars, HTTP status telemetry, and live JSON/code response preview.
     - `kubernetes-pod-monitor` — k9s cluster dashboard tracking live pod health, CPU/MEM beat pulses, and streaming kubectl logs paired with syntax-highlighted lyric code.
     - `figma-design-inspect` — Interactive design canvas featuring corner selection handles, redline bounding dimensions, word-highlighted lyric typography, and a Dev Mode CSS/code drawer.
     - `regex-live-matcher` — Live regular expression debugger highlighting matched lyric tokens in glowing accent pills alongside captured groups and executable code statements.
     - `htop-system-monitor` — ASCII system resource monitor with 4 beat-reactive telemetry meters (CPU0, CPU1, BEAT, SYNC), active lyric banner, and live process table.
     - `github-contrib-heatmap` — Developer profile heatmap with a deterministic 16x7 beat-reactive contribution grid, streak telemetry, and a pinned lyric commit card.
     - `markdown-docs-preview` — Dual-pane documentation editor pairing raw MDX markdown & fenced code above with warm rendered serif editorial typography and a hairline progress bar below.
     - `apple-music-code-stage` — Full-bleed focus lyric stage with softly faded previous/next lines framing oversized word-by-word highlighted lyrics and a minimalist floating code ticker.
     - `hex-memory-dumper` — Low-level memory inspector decoding active lyric characters into live hex offsets, byte pairs, ASCII columns, and assembly/code instructions.
     - `circuit-pcb-trace` — Deterministic 45-degree copper trace and via network animated with beat signal pulses around a central microchip displaying lyrics and embedded code.
     - `npm-package-installer` — CLI dependency resolver rendering each lyric phrase as an installed package node in an ASCII tree with live spinner, package card, and timing stats.
     - `websocket-packet-sniffer` — Real-time bidirectional socket inspector alternating outgoing/incoming lyric frames with expanded payload telemetry and live typing code.
     - `swagger-openapi-spec` — Interactive GraphQL query editor typing structured lyric queries on top while streaming glowing JSON + display lyric responses below.
     - `cassette-tape-deck` — Warm retro cassette deck with dual BPM-synced spinning reels, printed track label, 16-bar VU meter, and floating code ticker strip.
     - `shader-audio-orb` — Concentric wireframe audio orb with radial beat-reactive spikes on canvas paired with centered word-highlighted lyrics and a floating code pill.
     - `redis-cache-monitor` — In-memory Redis server monitor displaying hit-rate telemetry, active key/TTL inspection, and streaming MONITOR lyric commands.
     - `terraform-plan-diff` — Infrastructure-as-code plan view rendering each lyric as a live-typed HCL resource block with resource change summary and apply progress.
     - `blender-node-graph` — Visual shader node network with glowing cubic Bezier wires and beat signal pulses connecting Audio Input, Lyric Shader, and Code Output nodes.
     - `ascii-donut-terminal` — Real-time deterministic 3D ASCII donut rotating to the track's BPM and energy alongside bold lyric readouts and syntax-highlighted code.
     - `polaroid-exif-frame` — Darkroom matte frame pairing warm editorial serif lyrics with camera EXIF exposure telemetry, film frame counter, and poetic code strip.
     - `drum-machine-sequencer` — Hardware drum machine grid with a 4x16 beat-synced step matrix, sweeping playhead, LCD lyric screen, and live code bar.
     - `stock-ticker-bloomberg` — Financial quant dashboard with live energy/beat area sparkline chart, order-book tick feed, headline lyric, and code formula.
     - `macos-notification-stack` — Lockscreen clock header with stacked frosted-glass notification cards expanding the active lyric and embedded syntax-highlighted code.
     - `github-pr-checks` — Pull Request merge card tracking 4 live CI status checks, active lyric PR title, typing implementation snippet, and merge readiness badge.
     - `gameboy-pixel-hud` — Handheld RPG battle HUD with HP/MP energy bars, classic dialogue box featuring word-highlighted lyrics, and an [EQUIP CODE] panel.
     - `ssh-server-motd` — Clean remote SSH login banner with system MOTD telemetry strip, featured lyric quote card, and live typing shell prompt.
     - `piano-roll-midi` — Digital audio workstation piano roll scrolling deterministic MIDI notes across a glowing playhead paired with bold lyrics and live code.
     - `qr-matrix-badge` — Futuristic digital pass card featuring a deterministic 11x11 data-matrix grid hashed from each lyric line alongside code barcode telemetry.
     - `browser-console-repl` — Live browser console REPL alternating evaluated code inputs and lyric string outputs with energy diagnostic badges.
     - `zen-typewriter-minimal` — Generous-whitespace editorial Swiss layout with thin timestamp header, centered word-highlighted lyric, hairline progress, and quiet code line.
     - `wireshark-packet-trace` — Live network protocol dissector table with color-coded frame rows, hex/ASCII payload pane, and streaming lyric TCP segments.
     - `grafana-metrics-panel` — Dark observability dashboard with live latency/BPM stat cards, beat-reactive time-series area graph, and PromQL lyric annotations.
     - `win95-desktop-dialog` — Nostalgic beveled pixel OS dialog box over teal desktop grid featuring classic title bar, warning/lyric message, and live code textbox.
     - `cinema-letterbox-sub` — 2.39:1 matte letterbox film stage with subtle vignette grain, serif widescreen subtitles, camera timecode, and minimalist bottom code bar.
     - `leetcode-judge-pass` — Competitive programming judge UI executing syntax-highlighted lyric solutions against beat testcases with glowing Accepted (0ms) verdict pills.
     - `raytracing-wireframe-cube` — Real-time 3D perspective wireframe cube rotating smoothly to BPM and beat energy inside a sci-fi viewport with kinetic lyrics and code.
     - `vinyl-record-turntable` — Realistic rotating vinyl platter with concentric grooves, angled tonearm tracking progress, word-synced lyrics, and compact code tag.
     - `git-merge-conflict` — Interactive merge conflict block contrasting <<<<<<< HEAD emotion with >>>>>>> main lyric resolution and glowing Accept Both action strip.
     - `docker-compose-stack` — Multi-container orchestration feed streaming healthy service containers, live stdout lyric logs, and compose YAML snippets.
     - `neofetch-system-card` — Classic terminal system summary with glowing ASCII art badge, key-value track/BPM stats, palette color blocks, and lyric shell prompt.
     - `notion-minimal-doc` — Clean knowledge-base page card with cover accent bar, callout quote block for word-synced lyrics, and inline syntax-highlighted code block.
     - `cyber-radar-sonar` — Rotating green/cyan tactical radar sweep on canvas pinging deterministic beat targets alongside bold HUD lyrics and code telemetry.
     - `storybook-component-doc` — Frontend component workshop showcasing a live-rendered LyricCard preview canvas paired with interactive props table and JSX code snippet.
     - `matrix-audio-equalizer` — 24-band segmented vintage LED graphic equalizer with falling peak-hold caps driving kinetic lyrics and live DSP code.
     - `cyber-receipt-thermal` — Stylized perforated digital receipt printing itemized lyric timestamps, beat subtotal, checksum barcode, and monospace code footer.
     - `iphone-imessage-typing` — Authentic iOS midnight message thread with glowing outgoing bubbles, animated 3-dot typing indicator, Delivered timestamp, and bottom code reaction bar.
     - `instagram-notes-lyric` — Floating frosted-glass thought bubble hovering above a glowing avatar ring with live equalizer bars, bold centered lyric, and subtle code footer.
     - `cursor-ai-composer` — Modern AI IDE Composer card pairing agent thought chips, glowing green diff patches, Accept All pill, and kinetic lyric headline.
     - `lyrics-karaoke-glow` — Oversized centered kinetic word-by-word typography highlighting each spoken word in a glowing accent pill with a quiet code bar below.
     - `iphone-notes-confession` — Minimalist dark iOS Notes editor stamped Today at 02:17 AM typing raw midnight confessions with blinking yellow cursor and code comment strip.
     - `macro-cursor-zoom-type` — Macro 3D camera zooming 1.48x and panning left-to-right tracking every typed character and neon block caret before pulling back cleanly.
     - `google-search-zoom` — Close-up panning across a glowing search bar typing out each lyric with live autocomplete suggestion chips and code query.
     - `typewriter-carriage-zoom` — Warm editorial paper sheet gliding horizontally like a vintage mechanical typewriter carriage with ink-stamp bounce and monospace footnote.
     - `whatsapp-dark-chat` — Dark WhatsApp conversation with mengetik indicator, beat-reactive voice-note waveform pill, outgoing green bubble with blue ticks, and code bar.
     - `capcut-3d-tilt-bounce` — Floating glossy 3D lyric card swinging through perspective rotateX/rotateY angles with beat-synced zoom punch and layered glow.
     - `tiktok-live-stream` — Vertical LIVE stream frame with viewer counter pill, scrolling translucent comments, zoomed pinned lyric box, and floating hearts.
     - `arc-browser-url-zoom` — Floating browser command bar zooming in and panning across https://lytune.dev/ slugs as lyrics type above a glass stage card.
     - `handycam-rec-viewfinder` — Retro optical viewfinder with corner focus brackets, blinking red REC dot, battery HUD, dynamic 1.0x-2.4x zoom slider, and lyric subtitle.
     - `instagram-close-friends` — Multi-segment IG Story progress bars, green Close Friends star badge, tilted frosted lyric sticker with word-pop, and code reply bar.
     - `spotify-wrapped-poster` — Vibrant dual-gradient aura orb backdrop with stacked bold poster typography, TOP 0.01% TRACK badge, and monospace code receipt strip.
     - `discord-cyber-dm` — Dark Discord channel pairing a live Listening to Track Rich Presence embed card with typing indicator and syntax-highlighted code block.
     - `sublime-minimap-zoom` — Close-up zoomed editor panning smoothly with the glowing caret alongside a live scrolling code minimap rail on the right.
     - `kinetic-crash-zoom` — High-impact chorus frame with rhythmic focal-length zoom punches, RAW 60FPS corner crop marks, and slammed bold lyric typography.
     - `cinema-pause-overlay` — Darkened cinematic streaming pause overlay with S01:E07 title badge, warm yellow italic film subtitle, red scrub bar, and code line.
     - `waveform-seekbar-zoom` — Dense 36-bar interactive audio waveform lighting up cleanly across a center playhead above bold synced lyrics and live code.
     - `sniper-hud-reticle` — Contracting tactical reticle brackets locking and zooming onto each new lyric line with live ZOOM 2.8x telemetry and coordinates.
     - `figma-infinite-canvas` — Dotted design canvas with 164% zoom badge smoothly panning onto an active selection artboard frame paired with JSX lyric code.
     - `ai-slash-command-zoom` — Dark editor zooming closely onto a typed /lyrics slash command chip expanding an AI sparkle output card and syntax-highlighted code.
     - `instant-polaroid-frame` — Softly swaying instant-film frame featuring a developing gradient exposure window, bold handwritten-style lyric caption, and EXIF code stamp.
     - `spatial-vision-glass` — Frosted spatial glass window floating in 3D perspective above a glowing bottom grabber bar and angled background code terminal.
     - `wrapped-aura-photo` — Spotify Wrapped-inspired photo stage with #1 TOP SONG pill, neon aura photo frame, bold stacked kinetic lyrics, and listener percentile footer.
     - `wrapped-artist-persona` — Vibrant personality card pairing a glowing circular aura portrait, SOUND ERA badge, word-pop synced lyrics, and 4-bar audio stats.
     - `ios-lockscreen-player` — Authentic iOS lockscreen pairing a 02:17 clock over a custom portrait wallpaper, glowing lyric notification card, and frosted Now Playing dock.
     - `apple-music-sing-cover` — Lush blurred photo backdrop with floating square cover art, animated track bar, and oversized word-by-word glowing Apple Music Sing lyrics.
     - `vogue-magazine-cover` — High-fashion magazine front cover (LYTUNE ISSUE 09) layering high-contrast serif headlines and synced lyrics over a framed portrait photo + barcode.
     - `kpop-hologram-photocard` — Collectors rounded photocard tilting smoothly in 3D perspective with rainbow holographic foil shimmer sweep, star deco, and synced lyric badge.
     - `y2k-cyber-digicam` — Nostalgic 2000s digital camera LCD viewfinder with green AF focus brackets, FINE 5.0MP readout, orange date stamp over photo, and subtitle lyrics.
     - `kodak-film-contact` — Perforated analog film strip roll featuring dual photo exposures with frame numbers, light-leak glow, and warm cinema subtitle lyrics.
     - `scrapbook-ransom-collage` — Tactile indie scrapbook collage pairing a masking-taped tilted photo print, cutout highlight lyric tiles, and inked artist stamp.
     - `newspaper-front-headline` — Editorial newspaper front page (THE MIDNIGHT CHRONICLE) displaying a framed feature photo, bold serif lyric headline, and edition metadata.
     - `vinyl-gatefold-sleeve` — Square photo album sleeve with a grooved vinyl disc sliding halfway out and spinning smoothly to BPM above warm synced liner lyrics.
     - `museum-gallery-plaque` — Spotlighted gallery wall showcasing a matted museum photo frame above a crisp exhibition placard with serif synced lyrics and track provenance.
     - `spotify-canvas-loop` — Full-bleed 9:16 photo Canvas with smooth Ken Burns zoom, deep vignette gradient, bold floating synced lyrics, and bottom scrub bar.
     - `polaroid-clothesline-drop` — Swaying instant-film photo clipped to a warm string line with handwritten-feel caption lyrics and golden-hour ambient glow.
     - `couple-chat-wallpaper` — Dimmed custom photo wallpaper behind frosted-glass midnight chat bubbles exchanging word-synced lyrics and live voice waveform.
     - `festival-tour-poster` — Bold Swiss music-festival poster framing the central photo with WORLD TOUR banner, oversized chorus headline lyrics, and ticket barcode.
     - `vhs-camcorder-memory` — Retro VHS tape playback HUD (PLAY ▶, SLP, DEC 06 1998) with subtle tracking scanlines over your photo and classic yellow broadcast subtitles.
     - `cd-jewel-case-insert` — Transparent polycarbonate CD jewel case with ridged left spine hinge framing cover photo, spinning mini disc badge, and liner-note lyrics.
     - `pinterest-moodboard-grid` — Curated vertical bento moodboard pairing a tall portrait photo tile, palette swatch chip, BPM telemetry card, and bold lyric block.
     - `cinema-imax-poster` — IMAX theatrical film poster framing a dramatic portrait photo with top critic laurels, italic widescreen lyric tagline, and billing block.
   - **8 Universal Camera & Frame FX (`--fx` / `art_direction.fx`)**:
     - `none` — Clean native variant camera without extra global FX.
     - `typing-zoom` — Macro zoom-in (`~1.26x`) + horizontal cursor-tracking pan while typing each line.
     - `keystroke-shake` — Crisp micro camera shake synced to character keystrokes and beat energy.
     - `beat-punch` — Rhythmic CapCut-style beat crash-zoom punch + subtle tilt.
     - `gimbal-3d` — Smooth 3D perspective orbit (`rotateX` / `rotateY`).
     - `rec-viewfinder` — Camcorder `[● REC]` HUD overlay with corner focus brackets and live ISO/zoom readout.
     - `iphone-frame` — Rounded smartphone bezel overlay + Dynamic Island live audio pill + bottom home indicator.
     - `cinema-239` — 2.39:1 anamorphic top/bottom letterbox mattes with SMPTE timecode.
   - **40 Theme Palettes (`assets/themes.json`)**:
     - Dev/IDE (16): `vscode-neon-tokyo`, `vscode-catppuccin`, `vscode-dracula`, `vscode-gruvbox`, `vscode-nord-frost`, `vscode-monokai-pro`, `code-terminal`, `vscode-rose-pine`, `vscode-kanagawa-wave`, `vscode-github-dark`, `vscode-one-dark-pro`, `vscode-ayu-mirage`, `vscode-solarized-osaka`, `vscode-everforest`, `vscode-synthwave-84`, `vscode-vesper-amber`.
     - Viral Social, Retro CRT & Cinematic Mood (24): `cyberpunk-glitch`, `editorial-film`, `liquid-glass`, `vaporwave-crt`, `lofi-cassette`, `spotify-emerald-stage`, `imessage-midnight-blue`, `matcha-latte-zen`, `cherry-blossom-night`, `matrix-phosphor-green`, `amber-crt-vintage`, `crimson-velvet-noir`, `arctic-aurora-borealis`, `sunset-miami-drive`, `wrapped-acid-lime`, `wrapped-ultraviolet-aura`, `wrapped-tangerine-pop`, `vogue-ivory-noir`, `kodak-portra-warm`, `kpop-pastel-holo`, `y2k-chrome-silver`, `vinyl-warm-walnut`, `newspaper-ink-sepia`, `polaroid-golden-hour`.
<!-- AUTO-CATALOG:END -->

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

# Render single 30s MP4 (fast in-memory JPEG image2pipe -> H.264/NVENC + AAC; supports --fx & Vulkan auto-probe)
python scripts/render_html_to_mp4.py \
  --studio-dir ./workspace/studio \
  --manifest ./workspace/studio/song_manifest.json \
  --audio ./workspace/studio/audio.mp3 \
  --out ./workspace/final_30s.mp4 \
  --width 1080 --height 1920 --fps 30 --max-duration 30 \
  --fx typing-zoom --hwaccel auto --chromium-gl auto --workers 0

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
| [lytune_colab.ipynb](./lytune_colab.ipynb) | Ready-to-run Google Colab notebook (CUDA Whisper + Vulkan/NVENC + Gradio UI) |
| [scripts/colab_ui.py](./scripts/colab_ui.py) | Gradio 4/5/6 Web Studio (110 variants / ALL->ZIP, 40 themes, 8 FX, live logs, 413 Gofile fallback) |
| [docs/index.html](./docs/index.html) | Browser-based Canvas2D + WebAudio + MediaRecorder generator (GitHub Pages) |
| [references/architecture.md](./references/architecture.md) | `song_manifest.json` contract & pipeline architecture |
| [references/visual-direction-matrix.md](./references/visual-direction-matrix.md) | Mapping song mood/BPM/genre to variants, palettes & FX |
| [references/typography-pairing.md](./references/typography-pairing.md) | Font pairings, sizing, and 9:16 / 16:9 safe zones |
| [references/engine-html-canvas.md](./references/engine-html-canvas.md) | Customizing the 110-variant HTML Studio renderer & FX overlay |
| [references/engine-remotion.md](./references/engine-remotion.md) | Building modular Remotion React compositions |
| [references/troubleshooting.md](./references/troubleshooting.md) | Fixing sync drift, Colab T4 Vulkan/PyAV/413 issues, fonts, or clipping |
| `assets/variants.json` & `assets/themes.json` | Catalog of 110 visual variants & 40 curated color themes |
| `assets/manifest.schema.json` | JSON Schema validated by `scripts/validate_manifest.py` |
| `examples/sample-manifest-code-lofi.json` | Reference manifest with `code_line` & `diagnostic` fields |
