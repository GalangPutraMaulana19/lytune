(function () {
  const VARIANTS = [
    { id: "vscode-cinema", name: "VS Code Cinema", desc: "3D macro camera tracking the cursor, inline diagnostic pills, and a git push terminal outro." },
    { id: "git-diff-story", name: "Git Diff Story", desc: "Pull Request diff contrasting removed red lines against newly added green code." },
    { id: "terminal-cli-stream", name: "Terminal CLI Stream", desc: "Live zsh and tmux terminal stream with ASCII progress bars and amplitude meters." },
    { id: "chat-compiler-split", name: "Split Code + Output", desc: "Dual-pane vertical layout with live code typing above and kinetic lyrics below." },
    { id: "matrix-hacker-hud", name: "Matrix CRT HUD", desc: "Phosphor CRT scanlines, falling code glyphs, beat radar rings, and bold display lines." },
    { id: "notebook-markdown", name: "Notebook Cells", desc: "Jupyter In[n] code cells alternating with warm editorial serif Out[n] lyric cards." },
    { id: "api-postman-response", name: "API JSON Inspector", desc: "REST API POST 200 OK response streaming structured lyric JSON payloads." },
    { id: "git-blame-timeline", name: "Git Commit Timeline", desc: "Vertical Git branch graph rendering each lyric line as a timestamped commit node." },
    { id: "ai-chat-prompt", name: "AI Code Agent", desc: "Assistant thread with prompt bubble, live token speed badge, and streaming syntax block." },
    { id: "spotify-code-card", name: "Glass Player + Code", desc: "Frosted glass player card with a spinning BPM vinyl ring and floating code snippet." },
    { id: "vim-neovim-zen", name: "Neovim Modal Zen", desc: "Distraction-free Neovim buffer with relative line numbers, block cursor, and lualine bar." },
    { id: "docker-ci-pipeline", name: "CI/CD Build Pipeline", desc: "Multi-stage workflow stepper with live timestamped build logs and progress bar." },
    { id: "sql-database-query", name: "SQL Query & Table", desc: "Live-typed SQL query paired with an interactive result table and amplitude bars." },
    { id: "debugger-stacktrace", name: "Live Debugger Panel", desc: "IDE step-debugger paused at lyric breakpoints with live watch locals and call stack." },
    { id: "macos-spotlight-cmd", name: "Raycast / Spotlight", desc: "Frosted-glass command palette searching lyric lines and live-typing action snippets." },
    { id: "bsod-kernel-panic", name: "Kernel Panic Glitch", desc: "Fatal crash screen with chromatic glitch lyric headlines and core-dump progress." },
    { id: "slack-dev-thread", name: "Dev Chat Thread", desc: "Team channel thread with avatar chips, code blocks, beat reactions, and typing status." },
    { id: "audio-oscilloscope-ide", name: "Synth Oscilloscope", desc: "Dual-trace harmonic waveform and spectrum canvas with bold lyrics and live code." },
    { id: "kanban-sprint-board", name: "Linear Sprint Card", desc: "Issue tracker card with priority tags, live code implementation, and 3 sprint lanes." },
    { id: "retro-bios-boot", name: "Retro BIOS POST", desc: "Double-bordered Award BIOS screen with POST diagnostics and thick block cursor." },
    { id: "chrome-devtools-network", name: "DevTools Network", desc: "Network waterfall inspector with staggered request bars and JSON/code preview." },
    { id: "kubernetes-pod-monitor", name: "Kubernetes k9s", desc: "Cluster pod monitor with live status table and streaming kubectl logs." },
    { id: "figma-design-inspect", name: "Figma Dev Inspect", desc: "Design canvas frame with selection handles, redline sizes, and code drawer." },
    { id: "regex-live-matcher", name: "Regex101 Matcher", desc: "Live regular expression debugger highlighting matched lyric tokens and groups." },
    { id: "htop-system-monitor", name: "Linux htop Monitor", desc: "ASCII telemetry meters (CPU/BEAT/SYNC) paired with active process lyrics." },
    { id: "github-contrib-heatmap", name: "GitHub Heatmap", desc: "16x7 beat-reactive contribution grid and pinned lyric commit card." },
    { id: "markdown-docs-preview", name: "MDX Docs Split", desc: "Raw MDX markdown source above warm editorial serif rendered preview." },
    { id: "apple-music-code-stage", name: "Kinetic Focus Stage", desc: "Full-bleed focus lyric stage with faded neighbor lines and bottom code pill." },
    { id: "hex-memory-dumper", name: "Hex Disassembler", desc: "Live memory dump decoding lyric bytes into hex offsets, ASCII, and opcodes." },
    { id: "circuit-pcb-trace", name: "PCB Circuit Trace", desc: "45-degree copper traces and signal pulses routing into a central lyric IC." },
    { id: "npm-package-installer", name: "NPM Install Tree", desc: "CLI dependency tree resolving each lyric phrase as a live package node." },
    { id: "websocket-packet-sniffer", name: "WebSocket Sniffer", desc: "Bidirectional socket frame log alternating OUT/IN lyric payloads." },
    { id: "swagger-openapi-spec", name: "GraphQL Playground", desc: "Interactive GraphQL query editor streaming glowing lyric JSON responses." },
    { id: "cassette-tape-deck", name: "Analog Cassette Deck", desc: "Dual spinning tape reels, 16-bar VU meter, warm lyric, and code strip." },
    { id: "shader-audio-orb", name: "Audio-Reactive Orb", desc: "Concentric wireframe audio orb with radial beat spikes and floating code." },
    { id: "redis-cache-monitor", name: "Redis Cache Monitor", desc: "Redis hit-rate telemetry, active key/TTL inspection, and MONITOR feed." },
    { id: "terraform-plan-diff", name: "Terraform Plan Diff", desc: "IaC plan rendering each lyric as a live-typed HCL resource block." },
    { id: "blender-node-graph", name: "Shader Node Graph", desc: "Glowing cubic Bezier wires connecting Audio, Lyric Shader, and Code nodes." },
    { id: "ascii-donut-terminal", name: "3D ASCII Torus", desc: "Generative 3D ASCII donut rotating to BPM alongside lyrics and code." },
    { id: "polaroid-exif-frame", name: "35mm Film EXIF Card", desc: "Darkroom matte frame pairing serif lyrics with camera EXIF and code." },
    { id: "drum-machine-sequencer", name: "TR-808 Sequencer", desc: "4x16 beat-synced hardware step matrix, sweeping playhead, and LCD lyric." },
    { id: "stock-ticker-bloomberg", name: "Quant Sparkline", desc: "Quant ticker with live energy area chart, tick feed, and code formula." },
    { id: "macos-notification-stack", name: "Notification Stack", desc: "Lockscreen clock with stacked glass notifications expanding the active lyric." },
    { id: "github-pr-checks", name: "GitHub PR Checks", desc: "PR merge card tracking 4 CI status checks and live implementation code." },
    { id: "gameboy-pixel-hud", name: "8-Bit RPG Dialogue", desc: "Handheld RPG HUD with HP/MP bars, dialogue box, and [EQUIP CODE] panel." },
    { id: "ssh-server-motd", name: "Linux SSH MOTD", desc: "Remote SSH login banner with system stats, MOTD lyric quote, and prompt." },
    { id: "piano-roll-midi", name: "DAW MIDI Piano Roll", desc: "Scrolling MIDI piano roll notes across a glowing playhead + live code." },
    { id: "qr-matrix-badge", name: "Data Matrix Pass", desc: "Digital pass card with deterministic 11x11 matrix hashed from each lyric." },
    { id: "browser-console-repl", name: "Console REPL", desc: "Interactive JS/TS REPL alternating evaluated code and lyric outputs." },
    { id: "zen-typewriter-minimal", name: "Swiss Kinetic Zen", desc: "Generous-whitespace Swiss editorial layout with hairline progress and code." },
    { id: "wireshark-packet-trace", name: "Wireshark Inspector", desc: "Protocol dissector frame table with hex/ASCII payload pane and TCP lyric segments." },
    { id: "grafana-metrics-panel", name: "Grafana Dashboard", desc: "Observability stat cards, beat-reactive time-series area graph, and PromQL." },
    { id: "win95-desktop-dialog", name: "Retro OS 95 Dialog", desc: "Beveled OS 95 dialog window featuring alert icon, lyric message, and code box." },
    { id: "cinema-letterbox-sub", name: "Cinema Letterbox", desc: "2.39:1 matte letterbox stage with serif widescreen subtitles and camera timecode." },
    { id: "leetcode-judge-pass", name: "LeetCode Judge", desc: "Coding judge panel pairing lyric solution code with Accepted testcase verdict." },
    { id: "raytracing-wireframe-cube", name: "3D Wireframe Cube", desc: "Perspective 3D wireframe cube rotating to BPM and beat pulse inside HUD." },
    { id: "vinyl-record-turntable", name: "Turntable Vinyl Deck", desc: "Spinning vinyl platter with grooves and tonearm paired with synced lyrics." },
    { id: "git-merge-conflict", name: "Git Merge Conflict", desc: "Merge conflict markers comparing HEAD vs main lyrics and Accept Both strip." },
    { id: "docker-compose-stack", name: "Docker Compose", desc: "Healthy container stack summary, streaming compose logs, and YAML block." },
    { id: "neofetch-system-card", name: "Linux Neofetch Card", desc: "Terminal system card with ASCII logo, track specs, color palette, and prompt." },
    { id: "notion-minimal-doc", name: "Notion Page", desc: "Clean Notion page layout with callout quote block and inline syntax snippet." },
    { id: "cyber-radar-sonar", name: "Tactical Radar Sonar", desc: "Rotating radar sweep pinging deterministic beat targets alongside HUD lyrics." },
    { id: "storybook-component-doc", name: "Storybook Spec", desc: "Component workshop rendering LyricCard preview canvas, props table, and JSX." },
    { id: "matrix-audio-equalizer", name: "LED Equalizer", desc: "24-band segmented LED spectrum analyzer driving kinetic lyrics and DSP code." },
    { id: "cyber-receipt-thermal", name: "Thermal Code Receipt", desc: "Digital receipt printing itemized lyric timestamps, BPM total, and barcode." },
    { id: "iphone-imessage-typing", name: "iMessage Midnight Chat", desc: "Authentic iOS midnight chat thread with glowing bubbles, 3-dot typing indicator, and code bar." },
    { id: "instagram-notes-lyric", name: "Instagram Notes Bubble", desc: "Frosted thought bubble above a glowing avatar ring pairing live BPM pill with synced lyrics." },
    { id: "cursor-ai-composer", name: "Cursor AI Agent Composer", desc: "AI IDE Composer card with glowing green diff patch, Accept All pill, and kinetic lyric headline." },
    { id: "lyrics-karaoke-glow", name: "Viral TikTok Word-Pop Glow", desc: "Centered word-by-word typography lighting up each spoken word inside a glowing accent pill." },
    { id: "iphone-notes-confession", name: "Apple Notes Late-Night Draft", desc: "Minimalist dark iOS Notes draft stamped 02:17 AM typing raw confessions with warm gold cursor." },
    { id: "macro-cursor-zoom-type", name: "Viral Cursor-Follow Zoom Type", desc: "Macro 1.48x camera panning left-to-right tracking each typed character and neon caret." },
    { id: "google-search-zoom", name: "Search Bar Autocomplete Zoom", desc: "Close-up zoom-pan across a sleek search bar typing lyrics with live autocomplete chips." },
    { id: "typewriter-carriage-zoom", name: "Paper Typewriter Carriage Pan", desc: "Editorial paper sheet sliding horizontally like a mechanical typewriter carriage." },
    { id: "whatsapp-dark-chat", name: "WhatsApp Dark Chat & Voice Note", desc: "Dark WA thread with voice-note waveform pill, outgoing green bubble, and blue ticks." },
    { id: "capcut-3d-tilt-bounce", name: "Viral 3D Perspective Tilt-Bounce", desc: "Glossy 3D floating card tilting in perspective with beat-synced zoom bounce." },
    { id: "tiktok-live-stream", name: "TikTok LIVE Comment & Hearts", desc: "Vertical LIVE stream HUD with viewer pill, chat comments, pinned lyric, and hearts." },
    { id: "arc-browser-url-zoom", name: "Browser Command URL Zoom", desc: "Floating browser command bar zooming across URL slugs above a lyric glass stage." },
    { id: "handycam-rec-viewfinder", name: "90s Camcorder REC Zoom Frame", desc: "Optical viewfinder with corner focus brackets, REC dot, and dynamic zoom bar." },
    { id: "instagram-close-friends", name: "IG Story Close-Friends Sticker", desc: "Story progress bars, Close Friends badge, tilted frosted lyric sticker, and code bar." },
    { id: "spotify-wrapped-poster", name: "Wrapped Aura Kinetic Poster", desc: "Vibrant aura poster with bold stacked lyric typography and TOP 0.01% badge." },
    { id: "discord-cyber-dm", name: "Discord Dark DM & Rich Presence", desc: "Dark Discord thread with Listening to Track embed card and highlighted code block." },
    { id: "sublime-minimap-zoom", name: "IDE Minimap & Caret Tracking", desc: "Zoomed editor panning with glowing caret beside a live scrolling code minimap rail." },
    { id: "kinetic-crash-zoom", name: "Beat-Sync Strobe Crash-Zoom", desc: "High-impact chorus frame with rhythmic zoom punches and RAW 60FPS crop marks." },
    { id: "cinema-pause-overlay", name: "Streaming Pause HUD Frame", desc: "Darkened pause screen S01:E07 with italic film subtitles and red scrub timeline." },
    { id: "waveform-seekbar-zoom", name: "Audio Waveform Playhead Zoom", desc: "32-bar interactive waveform lighting up across the center playhead above lyrics." },
    { id: "sniper-hud-reticle", name: "Tactical Lock-On Zoom Frame", desc: "Contracting tactical reticle brackets locking onto each new lyric with ZOOM 2.8x." },
    { id: "figma-infinite-canvas", name: "Infinite Canvas Pan & Zoom", desc: "Design canvas panning across an active artboard frame with 164% zoom indicator." },
    { id: "ai-slash-command-zoom", name: "Slash-Command /lyrics Zoom", desc: "Dark editor zooming onto a typed /lyrics command chip expanding an AI lyric card." },
    { id: "instant-polaroid-frame", name: "35mm Instant Film Frame", desc: "Gently swaying instant-film frame pairing a glowing window with EXIF code stamp." },
    { id: "spatial-vision-glass", name: "VisionOS Spatial Glass Stage", desc: "Frosted spatial glass window floating in 3D perspective with bottom grabber bar." },
    { id: "wrapped-aura-photo", name: "Wrapped Top-Song Photo Card", desc: "#1 TOP SONG aura photo frame with bold stacked kinetic lyrics and listener percentile." },
    { id: "wrapped-artist-persona", name: "Wrapped Sound-Era Persona Slide", desc: "Glowing circular aura portrait paired with SOUND ERA badge and word-pop lyrics." },
    { id: "ios-lockscreen-player", name: "iOS 18 Lockscreen Wallpaper Player", desc: "Lockscreen clock over custom photo wallpaper, lyric banner, and frosted Now Playing dock." },
    { id: "apple-music-sing-cover", name: "Apple Music Blurred Cover & Sing", desc: "Lush blurred photo backdrop with cover thumbnail and oversized word-glow lyrics." },
    { id: "vogue-magazine-cover", name: "Editorial Fashion Magazine Cover", desc: "High-fashion LYTUNE ISSUE 09 magazine cover over framed photo + serif lyrics." },
    { id: "kpop-hologram-photocard", name: "K-Pop 3D Holographic Photocard", desc: "3D tilting collector photocard with rainbow foil shimmer and synced caption." },
    { id: "y2k-cyber-digicam", name: "Y2K CyberShot Digicam LCD", desc: "Digicam viewfinder with green AF brackets, 5.0MP HUD, orange date stamp & subtitles." },
    { id: "kodak-film-contact", name: "35mm Kodak Film Strip Roll", desc: "Perforated analog film strip with dual photo exposures and cinema lyrics." },
    { id: "scrapbook-ransom-collage", name: "Paper Cutout Zine & Tape Collage", desc: "Tactile scrapbook print taped with masking tape and cutout highlight lyric words." },
    { id: "newspaper-front-headline", name: "Vintage Broadsheet Front Page", desc: "Midnight Chronicle newspaper front page featuring framed photo and serif headline." },
    { id: "vinyl-gatefold-sleeve", name: "Vinyl Record Emerging from Sleeve", desc: "Square photo cover sleeve with spinning vinyl disc sliding halfway out." },
    { id: "museum-gallery-plaque", name: "Fine-Art Museum Frame & Placard", desc: "Spotlighted museum matted photo frame above exhibition placard lyrics." },
    { id: "spotify-canvas-loop", name: "Full-Bleed Vertical Canvas Story", desc: "Ken Burns full-bleed photo backdrop with vignette and floating synced lyrics." },
    { id: "polaroid-clothesline-drop", name: "Hanging Instant Photo Memory", desc: "Swaying instant photo clipped to a string line with handwritten-feel caption." },
    { id: "couple-chat-wallpaper", name: "Photo Wallpaper + Glass Chat Bubbles", desc: "Custom photo wallpaper behind midnight frosted-glass chat lyric bubbles." },
    { id: "festival-tour-poster", name: "Concert Lineup & Tour Poster", desc: "Swiss music festival tour poster framing central photo and chorus headline." },
    { id: "vhs-camcorder-memory", name: "1998 VHS Home-Video Memory", desc: "PLAY ▶ 1998 VHS tape HUD over photo with yellow broadcast subtitles." },
    { id: "cd-jewel-case-insert", name: "Y2K Clear CD Jewel Case Booklet", desc: "Clear CD jewel-case spine framing photo booklet and synced liner-note lyrics." },
    { id: "pinterest-moodboard-grid", name: "Aesthetic Bento Moodboard Collage", desc: "Curated bento moodboard combining portrait photo, swatches, BPM & lyric card." },
    { id: "cinema-imax-poster", name: "Theatrical Movie Poster & Credits", desc: "IMAX theatrical poster framing photo with italic tagline and billing block." },
  ];

  const THEMES = {
    "vscode-neon-tokyo": { bg: "#070b10", surface: "#0b1118", text: "#e2e8f0", muted: "#94a3b8", accent: "#38bdf8", accent2: "#f472b6", kw: "#f472b6", fn: "#4ade80", str: "#86efac" },
    "vscode-catppuccin": { bg: "#11111b", surface: "#1e1e2e", text: "#cdd6f4", muted: "#9399b2", accent: "#cba6f7", accent2: "#f5c2e7", kw: "#cba6f7", fn: "#89b4fa", str: "#a6e3a1" },
    "vscode-dracula": { bg: "#191a24", surface: "#282a36", text: "#f8f8f2", muted: "#6272a4", accent: "#ff79c6", accent2: "#8be9fd", kw: "#ff79c6", fn: "#50fa7b", str: "#f1fa8c" },
    "vscode-gruvbox": { bg: "#1d2021", surface: "#282828", text: "#ebdbb2", muted: "#928374", accent: "#fabd2f", accent2: "#fe8019", kw: "#fb4934", fn: "#b8bb26", str: "#b8bb26" },
    "vscode-nord-frost": { bg: "#1e2430", surface: "#2e3440", text: "#eceff4", muted: "#616e88", accent: "#88c0d0", accent2: "#81a1c1", kw: "#81a1c1", fn: "#88c0d0", str: "#a3be8c" },
    "vscode-monokai-pro": { bg: "#19181a", surface: "#2d2a2e", text: "#fcfcfa", muted: "#727072", accent: "#ffd866", accent2: "#ff6188", kw: "#ff6188", fn: "#a9dc76", str: "#ffd866" },
    "code-terminal": { bg: "#070b10", surface: "#0b1118", text: "#e2e8f0", muted: "#5c6f84", accent: "#38bdf8", accent2: "#f472b6", kw: "#f472b6", fn: "#4ade80", str: "#86efac" },
    "cyberpunk-glitch": { bg: "#05040d", surface: "#120a24", text: "#f8fafc", muted: "#8b5cf6", accent: "#00f5d4", accent2: "#ff2a85", kw: "#ff2a85", fn: "#00f5d4", str: "#9b5de5" },
    "editorial-film": { bg: "#141210", surface: "#1f1c18", text: "#f4efe6", muted: "#9c8f7d", accent: "#e0a96d", accent2: "#c87d55", kw: "#e0a96d", fn: "#d4c5b0", str: "#b9c4a2" },
    "liquid-glass": { bg: "#0b0e20", surface: "#171c3a", text: "#ffffff", muted: "#a5b4fc", accent: "#ff7eb6", accent2: "#60a5fa", kw: "#ff7eb6", fn: "#60a5fa", str: "#a7f3d0" },
    "vaporwave-crt": { bg: "#110624", surface: "#210e40", text: "#fff1ff", muted: "#c084fc", accent: "#ff71ce", accent2: "#01cdfe", kw: "#ff71ce", fn: "#01cdfe", str: "#b967ff" },
    "lofi-cassette": { bg: "#181311", surface: "#261e1a", text: "#f3e9dc", muted: "#a68a64", accent: "#f59e0b", accent2: "#fb923c", kw: "#f59e0b", fn: "#a3e635", str: "#bef264" },
    "vscode-rose-pine": { bg: "#191724", surface: "#1f1d2e", text: "#e0def4", muted: "#908caa", accent: "#ebbcba", accent2: "#c4a7e7", kw: "#31748f", fn: "#ebbcba", str: "#f6c177" },
    "vscode-kanagawa-wave": { bg: "#16161d", surface: "#1f1f28", text: "#dcd7ba", muted: "#727169", accent: "#7e9cd8", accent2: "#ffa066", kw: "#957fb8", fn: "#7e9cd8", str: "#98bb6c" },
    "vscode-github-dark": { bg: "#0d1117", surface: "#161b22", text: "#e6edf3", muted: "#8b949e", accent: "#58a6ff", accent2: "#f78166", kw: "#ff7b72", fn: "#d2a8ff", str: "#a5d6ff" },
    "vscode-one-dark-pro": { bg: "#1e222a", surface: "#282c34", text: "#dcdfe4", muted: "#7f848e", accent: "#61afef", accent2: "#c678dd", kw: "#c678dd", fn: "#61afef", str: "#98c379" },
    "vscode-ayu-mirage": { bg: "#171b24", surface: "#1f2430", text: "#e6e1cf", muted: "#707a8c", accent: "#ffcc66", accent2: "#73d0ff", kw: "#ffa759", fn: "#ffd580", str: "#bae67e" },
    "vscode-solarized-osaka": { bg: "#001419", surface: "#072731", text: "#eee8d5", muted: "#657b83", accent: "#2aa198", accent2: "#b58900", kw: "#859900", fn: "#268bd2", str: "#2aa198" },
    "vscode-everforest": { bg: "#1e2326", surface: "#272e33", text: "#ebe4d1", muted: "#859289", accent: "#a7c080", accent2: "#e69875", kw: "#e67e80", fn: "#a7c080", str: "#83c092" },
    "vscode-synthwave-84": { bg: "#171529", surface: "#241b35", text: "#fff5f6", muted: "#848bbd", accent: "#ff7edb", accent2: "#36f9f6", kw: "#fede5d", fn: "#36f9f6", str: "#ff8b39" },
    "vscode-vesper-amber": { bg: "#101010", surface: "#181818", text: "#f5f5f5", muted: "#7e7e7e", accent: "#ffc799", accent2: "#99ffe4", kw: "#a0a0a0", fn: "#ffc799", str: "#99ffe4" },
    "spotify-emerald-stage": { bg: "#080d0a", surface: "#121c16", text: "#f0fdf4", muted: "#749180", accent: "#1ed760", accent2: "#38bdf8", kw: "#1ed760", fn: "#4ade80", str: "#86efac" },
    "imessage-midnight-blue": { bg: "#050811", surface: "#111827", text: "#f8fafc", muted: "#8e8e93", accent: "#0a84ff", accent2: "#5e5ce6", kw: "#5e5ce6", fn: "#0a84ff", str: "#64d2ff" },
    "matcha-latte-zen": { bg: "#111713", surface: "#1b241e", text: "#edf5ee", muted: "#849a89", accent: "#86efac", accent2: "#fcd34d", kw: "#bef264", fn: "#86efac", str: "#bbf7d0" },
    "cherry-blossom-night": { bg: "#160c14", surface: "#241421", text: "#fdf2f8", muted: "#a67c94", accent: "#fb7185", accent2: "#f9a8d4", kw: "#fb7185", fn: "#f472b6", str: "#fde047" },
    "matrix-phosphor-green": { bg: "#030904", surface: "#08150b", text: "#dcffe4", muted: "#4d7c59", accent: "#22c55e", accent2: "#84cc16", kw: "#4ade80", fn: "#22c55e", str: "#bbf7d0" },
    "amber-crt-vintage": { bg: "#120b02", surface: "#1f1405", text: "#fef3c7", muted: "#9a7b3e", accent: "#ffb000", accent2: "#f97316", kw: "#fb923c", fn: "#ffb000", str: "#fcd34d" },
    "crimson-velvet-noir": { bg: "#120608", surface: "#210c11", text: "#ffe4e6", muted: "#9f7078", accent: "#f43f5e", accent2: "#fb923c", kw: "#f43f5e", fn: "#fb7185", str: "#fecdd3" },
    "arctic-aurora-borealis": { bg: "#06101a", surface: "#0d1d2c", text: "#ecfeff", muted: "#6e8ca0", accent: "#2dd4bf", accent2: "#a78bfa", kw: "#a78bfa", fn: "#2dd4bf", str: "#5eead4" },
    "sunset-miami-drive": { bg: "#14091d", surface: "#231130", text: "#fff7ed", muted: "#9d7bb0", accent: "#fb923c", accent2: "#ec4899", kw: "#ec4899", fn: "#fb923c", str: "#fdba74" },
    "wrapped-acid-lime": { bg: "#090a0f", surface: "#131620", text: "#f8fafc", muted: "#94a3b8", accent: "#b8ff01", accent2: "#ff3b9a", kw: "#ff3b9a", fn: "#b8ff01", str: "#d9f99d" },
    "wrapped-ultraviolet-aura": { bg: "#0e0718", surface: "#190e2b", text: "#f5f3ff", muted: "#a78bfa", accent: "#c084fc", accent2: "#fb7185", kw: "#fb7185", fn: "#c084fc", str: "#f5d0fe" },
    "wrapped-tangerine-pop": { bg: "#140b07", surface: "#22130c", text: "#fff7ed", muted: "#fdba74", accent: "#ff6b2c", accent2: "#facc15", kw: "#ff6b2c", fn: "#facc15", str: "#fde68a" },
    "vogue-ivory-noir": { bg: "#0c0c0e", surface: "#17171b", text: "#fafaf9", muted: "#a8a29e", accent: "#e5c185", accent2: "#d6d3d1", kw: "#e5c185", fn: "#fafaf9", str: "#fde68a" },
    "kodak-portra-warm": { bg: "#16110d", surface: "#241c15", text: "#fef3c7", muted: "#d6b88c", accent: "#f59e0b", accent2: "#fb923c", kw: "#f59e0b", fn: "#fbbf24", str: "#fde68a" },
    "kpop-pastel-holo": { bg: "#0d1021", surface: "#171c36", text: "#fdf2f8", muted: "#cbd5e1", accent: "#f9a8d4", accent2: "#7dd3fc", kw: "#f9a8d4", fn: "#7dd3fc", str: "#fbcfe8" },
    "y2k-chrome-silver": { bg: "#0b101b", surface: "#151e30", text: "#f8fafc", muted: "#94a3b8", accent: "#60a5fa", accent2: "#e2e8f0", kw: "#60a5fa", fn: "#38bdf8", str: "#bfdbfe" },
    "vinyl-warm-walnut": { bg: "#17100c", surface: "#261a14", text: "#fefce8", muted: "#d6bfa9", accent: "#eab308", accent2: "#f97316", kw: "#f97316", fn: "#eab308", str: "#fde68a" },
    "newspaper-ink-sepia": { bg: "#121110", surface: "#1e1c1a", text: "#f5f0e6", muted: "#a8a29e", accent: "#f59e0b", accent2: "#ef4444", kw: "#ef4444", fn: "#f59e0b", str: "#fde68a" },
    "polaroid-golden-hour": { bg: "#181014", surface: "#261920", text: "#fff1f2", muted: "#fda4af", accent: "#fb923c", accent2: "#f472b6", kw: "#f472b6", fn: "#fb923c", str: "#fed7aa" },
  };

  const ASPECTS = {
    "9:16": [720, 1280],
    "16:9": [1280, 720],
    "1:1": [1080, 1080],
  };

  const DEMO_LYRICS = [
    { start: 0.5, end: 4.8, text: "Yang patah tumbuh, yang hilang berganti", code: 'const luka = await pulih("perlahan");' },
    { start: 5.0, end: 9.8, text: "Bilas muka, gosok gigi, evaluasi", code: "await bilasMuka().gosokGigi().evaluasi();" },
    { start: 10.0, end: 14.5, text: "Tidur sejenak, temui esok pagi", code: 'tidur.sejenak(() => temui("esok pagi"));' },
    { start: 14.8, end: 19.2, text: "Yang penting bertahan hari ini", code: "while (!selesai) await bertahan(hariIni);" },
    { start: 19.5, end: 24.0, text: "Semua masalah pasti akan pergi", code: 'return resolve("esok lebih baik");' },
  ];

  let activeVariant = "vscode-cinema";
  let activeTheme = "vscode-neon-tokyo";
  let activeFx = "none";
  let activeAspect = "9:16";
  let demoTime = 7.2;
  let totalDur = 24.0;
  let isPlaying = false;
  let hasUploadedAudio = false;
  let rafId = 0;
  let lastTs = 0;

  let audioCtx = null;
  let analyser = null;
  let freqData = null;
  let streamDest = null;
  let mediaRecorder = null;
  let recChunks = [];
  let isRecording = false;
  let recStartTime = 0;
  let objectUrl = null;
  let userPhotoImg = null;
  let userPhotoUrl = null;

  const canvas = document.getElementById("pg-canvas");
  const ctx = canvas.getContext("2d");
  const titleLabel = document.getElementById("pg-title");
  const selectVariant = document.getElementById("pg-variant-select");
  const prevVarBtn = document.getElementById("pg-prev-var");
  const nextVarBtn = document.getElementById("pg-next-var");
  const aspectSelect = document.getElementById("pg-aspect");
  const selectTheme = document.getElementById("pg-theme-select");
  const selectFx = document.getElementById("pg-fx-select");
  const swatchBar = document.getElementById("pg-swatches");
  const cmdEl = document.getElementById("pg-cmd");
  const copyCmdBtn = document.getElementById("pg-copy-cmd");
  const variantGrid = document.getElementById("variant-grid");

  const playBtn = document.getElementById("pg-play-btn");
  const scrubber = document.getElementById("pg-scrubber");
  const timecodeEl = document.getElementById("pg-timecode");
  const audioInput = document.getElementById("pg-audio-input");
  const audioBtn = document.getElementById("pg-audio-btn");
  const audioNameEl = document.getElementById("pg-audio-name");
  const audioClearBtn = document.getElementById("pg-audio-clear");
  const photoInput = document.getElementById("pg-photo-input");
  const photoBtn = document.getElementById("pg-photo-btn");
  const photoNameEl = document.getElementById("pg-photo-name");
  const photoClearBtn = document.getElementById("pg-photo-clear");
  const trackTitleEl = document.getElementById("pg-track-title");
  const trackArtistEl = document.getElementById("pg-track-artist");
  const lyricsInputEl = document.getElementById("pg-lyrics-input");
  const exportPngBtn = document.getElementById("pg-export-png");
  const recordBtn = document.getElementById("pg-record-video");
  const genStatusEl = document.getElementById("pg-gen-status");

  const audioEl = new Audio();
  audioEl.preload = "auto";
  audioEl.crossOrigin = "anonymous";

  function clamp01(v) { return Math.max(0, Math.min(1, v)); }

  function fmtTime(sec) {
    const s = Math.max(0, Math.floor(sec));
    return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
  }

  function makeSlug(str) {
    return (str || "track").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "") || "track";
  }

  function buildCodeFromLyric(txt, idx) {
    const clean = txt.trim().replace(/"/g, '\\"');
    const words = txt.trim().split(/\s+/).filter(Boolean);
    const fnName = (words[0] || "emit").toLowerCase().replace(/[^a-z0-9]/g, "") || "emit";
    if (idx % 3 === 0) return `await ${fnName}("${clean}");`;
    if (idx % 3 === 1) return `const line_${idx + 1} = "${clean}";`;
    return `yield feel("${clean}");`;
  }

  function getLyricLines() {
    const raw = (lyricsInputEl && lyricsInputEl.value ? lyricsInputEl.value : "").trim();
    if (!raw) return DEMO_LYRICS;
    const rawLines = raw.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    const lrcRe = /\[(\d{1,2}):(\d{2})(?:[.:](\d{1,3}))?\]/;
    const parsedLrc = [];
    for (const ln of rawLines) {
      const m = ln.match(lrcRe);
      if (m) {
        const min = parseInt(m[1], 10);
        const sec = parseInt(m[2], 10);
        const frac = m[3] ? parseInt(m[3].padEnd(3, "0").slice(0, 3), 10) / 1000 : 0;
        const st = min * 60 + sec + frac;
        const txt = ln.replace(/\[\d{1,2}:\d{2}(?:[.:]\d{1,3})?\]/g, "").trim();
        if (txt) parsedLrc.push({ start: st, text: txt });
      }
    }
    if (parsedLrc.length > 0) {
      parsedLrc.sort((a, b) => a.start - b.start);
      return parsedLrc.map((item, i) => ({
        start: item.start,
        end: i + 1 < parsedLrc.length ? Math.max(item.start + 0.4, parsedLrc[i + 1].start) : Math.max(item.start + 4, totalDur),
        text: item.text,
        code: buildCodeFromLyric(item.text, i),
      }));
    }
    const span = Math.max(1.5, totalDur / rawLines.length);
    return rawLines.map((txt, i) => ({
      start: i * span,
      end: (i + 1) * span,
      text: txt,
      code: buildCodeFromLyric(txt, i),
    }));
  }

  function getActiveTelemetry(t) {
    if (hasUploadedAudio && analyser && freqData && !audioEl.paused) {
      analyser.getByteFrequencyData(freqData);
      let sum = 0;
      let bass = 0;
      for (let i = 0; i < freqData.length; i++) {
        sum += freqData[i];
        if (i < 8) bass += freqData[i];
      }
      const energy = clamp01(sum / (freqData.length * 255) * 1.6);
      const pulse = clamp01(bass / (8 * 255) * 1.45);
      return { energy, pulse };
    }
    const beatPhase = (t * (133 / 60)) % 1;
    const pulse = Math.pow(1 - beatPhase, 2.4);
    const energy = clamp01(0.42 + 0.25 * Math.sin(t * 1.6) + pulse * 0.24);
    return { energy, pulse };
  }

  function rr(c, x, y, w, h, r) {
    const rad = Math.min(r, w / 2, h / 2);
    c.beginPath();
    c.moveTo(x + rad, y);
    c.arcTo(x + w, y, x + w, y + h, rad);
    c.arcTo(x + w, y + h, x, y + h, rad);
    c.arcTo(x, y + h, x, y, rad);
    c.arcTo(x, y, x + w, y, rad);
    c.closePath();
  }

  function wrapLines(c, text, maxW) {
    const words = String(text || "").split(/\s+/).filter(Boolean);
    const lines = [];
    let cur = "";
    for (const w of words) {
      const test = cur ? `${cur} ${w}` : w;
      if (c.measureText(test).width > maxW && cur) {
        lines.push(cur);
        cur = w;
      } else {
        cur = test;
      }
    }
    if (cur) lines.push(cur);
    return lines.length ? lines : [""];
  }

  function drawTopBar(c, w, pad, leftTxt, rightTxt, th) {
    rr(c, pad, pad, w - pad * 2, 46, 10);
    c.fillStyle = th.surface;
    c.fill();
    c.strokeStyle = "rgba(255,255,255,0.12)";
    c.lineWidth = 1.5;
    c.stroke();

    c.font = '600 18px "JetBrains Mono", monospace';
    c.fillStyle = th.text;
    c.textAlign = "left";
    c.textBaseline = "middle";
    c.fillText(leftTxt, pad + 16, pad + 23, w - pad * 2 - 140);

    c.fillStyle = th.accent;
    c.textAlign = "right";
    c.fillText(rightTxt, w - pad - 16, pad + 23);
    c.textAlign = "left";
  }

  function drawCodeBar(c, x, y, w, h, codeTxt, prog, th) {
    rr(c, x, y, w, h, 12);
    c.fillStyle = th.surface;
    c.fill();
    c.strokeStyle = `${th.accent}55`;
    c.lineWidth = 1.5;
    c.stroke();

    const typed = codeTxt.slice(0, Math.max(1, Math.round(codeTxt.length * prog)));
    c.font = '500 20px "JetBrains Mono", monospace';
    const lines = wrapLines(c, `${typed}_`, w - 32).slice(0, 2);
    c.fillStyle = th.fn;
    c.textBaseline = "middle";
    lines.forEach((ln, idx) => {
      c.fillText(ln, x + 16, y + (lines.length === 1 ? h / 2 : 24 + idx * 26), w - 32);
    });
  }

  function drawLyricCenter(c, cx, cy, maxW, lyricTxt, th, pulse, sizePx) {
    c.font = `800 ${sizePx}px "Bricolage Grotesque", "Space Grotesk", sans-serif`;
    const lines = wrapLines(c, lyricTxt, maxW).slice(0, 3);
    const lh = sizePx * 1.18;
    const y0 = cy - ((lines.length - 1) * lh) / 2;
    c.textAlign = "center";
    c.textBaseline = "middle";
    lines.forEach((ln, i) => {
      c.shadowColor = `${th.accent}${Math.round((0.25 + pulse * 0.35) * 255).toString(16).padStart(2, "0")}`;
      c.shadowBlur = 18;
      c.fillStyle = i === lines.length - 1 ? th.accent : th.text;
      c.fillText(ln, cx, y0 + i * lh, maxW);
      c.shadowBlur = 0;
    });
    c.textAlign = "left";
  }

  function drawPhotoCover(c, x, y, w, h, radius, th, pulse, artist) {
    c.save();
    rr(c, x, y, w, h, radius);
    c.clip();
    if (userPhotoImg && userPhotoImg.complete && userPhotoImg.naturalWidth > 0) {
      const iw = userPhotoImg.naturalWidth, ih = userPhotoImg.naturalHeight;
      const scale = Math.max(w / iw, h / ih);
      const dw = iw * scale, dh = ih * scale;
      c.drawImage(userPhotoImg, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh);
    } else {
      const ag = c.createLinearGradient(x, y, x + w, y + h);
      ag.addColorStop(0, `${th.accent}55`);
      ag.addColorStop(0.5, th.surface);
      ag.addColorStop(1, `${th.accent2}55`);
      c.fillStyle = ag;
      c.fillRect(x, y, w, h);
      const rg = c.createRadialGradient(x + w * 0.5, y + h * 0.45, 10, x + w * 0.5, y + h * 0.45, Math.max(w, h) * (0.45 + pulse * 0.1));
      rg.addColorStop(0, `${th.accent}88`);
      rg.addColorStop(1, "transparent");
      c.fillStyle = rg;
      c.fillRect(x, y, w, h);
      const init = (artist || "LY").trim().split(/\s+/).slice(0, 2).map((s) => s[0] || "").join("").toUpperCase() || "LY";
      c.fillStyle = th.text;
      c.font = `800 ${Math.max(28, Math.round(Math.min(w, h) * 0.24))}px "Bricolage Grotesque", sans-serif`;
      c.textAlign = "center"; c.textBaseline = "middle";
      c.fillText(init, x + w / 2, y + h / 2);
      c.textAlign = "left";
    }
    c.restore();
    rr(c, x, y, w, h, radius);
    c.strokeStyle = `${th.accent}88`; c.lineWidth = 2; c.stroke();
  }

  function applyCanvasCameraFx(c, w, h, t, prog, pulse, energy) {
    if (activeFx === "typing-zoom") {
      const z = 1.06 + Math.sin(prog * Math.PI) * 0.24 + pulse * 0.03;
      const px = (0.34 - prog * 0.68) * w * 0.14;
      c.translate(w / 2 + px, h * 0.46);
      c.scale(z, z);
      c.translate(-w / 2, -h * 0.46);
    } else if (activeFx === "keystroke-shake") {
      const ch = Math.round(prog * 30);
      const z = 1.08 + pulse * 0.08;
      c.translate(w / 2 + Math.sin(ch * 3.7) * 5, h / 2 + Math.cos(ch * 5.1) * 4);
      c.scale(z, z);
      c.translate(-w / 2, -h / 2);
    } else if (activeFx === "beat-punch") {
      const z = 1.0 + Math.pow(pulse, 1.4) * 0.2;
      c.translate(w / 2, h / 2);
      c.rotate(Math.sin(t * 2.2) * pulse * 0.03);
      c.scale(z, z);
      c.translate(-w / 2, -h / 2);
    } else if (activeFx === "gimbal-3d") {
      const z = 0.96 + energy * 0.06;
      c.translate(w / 2 + Math.cos(t * 1.1) * 14, h / 2 + Math.sin(t * 1.3) * 10);
      c.rotate(Math.sin(t * 1.2) * 0.025);
      c.scale(z, z);
      c.translate(-w / 2, -h / 2);
    }
  }

  function drawCanvasFrameOverlay(c, w, h, t, energy, th) {
    if (activeFx === "rec-viewfinder") {
      const m = 22, len = 26;
      c.strokeStyle = "rgba(248,250,252,0.78)"; c.lineWidth = 3;
      c.beginPath();
      c.moveTo(m, m + len); c.lineTo(m, m); c.lineTo(m + len, m);
      c.moveTo(w - m - len, m); c.lineTo(w - m, m); c.lineTo(w - m, m + len);
      c.moveTo(m, h - m - len); c.lineTo(m, h - m); c.lineTo(m + len, h - m);
      c.moveTo(w - m - len, h - m); c.lineTo(w - m, h - m); c.lineTo(w - m, h - m - len);
      c.stroke();
      c.fillStyle = Math.floor(t * 2) % 2 === 0 ? "#ef4444" : "rgba(239,68,68,0.35)";
      c.beginPath(); c.arc(44, 46, 6, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#f8fafc"; c.font = '700 15px "JetBrains Mono", monospace';
      c.fillText(`REC  ISO 800  ${(1.1 + energy * 0.8).toFixed(1)}x`, 58, 51);
      c.textAlign = "right"; c.fillText(fmtTime(t), w - 36, 51); c.textAlign = "left";
    } else if (activeFx === "iphone-frame") {
      rr(c, 8, 8, w - 16, h - 16, 36);
      c.strokeStyle = "rgba(255,255,255,0.28)"; c.lineWidth = 5; c.stroke();
      rr(c, w / 2 - 96, 18, 192, 30, 15);
      c.fillStyle = "#020617"; c.fill();
      c.strokeStyle = "rgba(255,255,255,0.16)"; c.lineWidth = 1.5; c.stroke();
      c.fillStyle = th.accent; c.beginPath(); c.arc(w / 2 - 74, 33, 4.5, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#e2e8f0"; c.font = '600 12px "JetBrains Mono", monospace';
      c.fillText(`Lytune Audio · ${fmtTime(t)}`, w / 2 - 60, 37);
      rr(c, w / 2 - 58, h - 24, 116, 4, 2);
      c.fillStyle = "rgba(255,255,255,0.5)"; c.fill();
    } else if (activeFx === "cinema-239") {
      const matte = Math.round(h * 0.11);
      c.fillStyle = "#000000"; c.fillRect(0, 0, w, matte); c.fillRect(0, h - matte, w, matte);
      c.fillStyle = "#94a3b8"; c.font = '600 13px "JetBrains Mono", monospace';
      c.fillText("2.39:1 ANAMORPHIC", 26, matte / 2 + 4);
      c.textAlign = "right"; c.fillText(`${fmtTime(t)}:00`, w - 26, matte / 2 + 4); c.textAlign = "left";
    }
  }

  function drawStudioFrame(t) {
    const w = canvas.width;
    const h = canvas.height;
    const th = THEMES[activeTheme] || THEMES["vscode-neon-tokyo"];
    const lines = getLyricLines();
    let activeIdx = 0;
    for (let i = 0; i < lines.length; i++) {
      if (t >= lines[i].start) activeIdx = i;
    }
    const entry = lines[activeIdx] || DEMO_LYRICS[0];
    const span = Math.max(0.4, (entry.end || entry.start + 3) - entry.start);
    const prog = clamp01((t - entry.start) / (span * 0.72));
    const { energy, pulse } = getActiveTelemetry(t);
    const title = (trackTitleEl && trackTitleEl.value.trim()) || "Evaluasi";
    const artist = (trackArtistEl && trackArtistEl.value.trim()) || "Hindia";
    const slug = makeSlug(title);
    const pad = Math.round(Math.min(w, h) * 0.055);
    const cw = w - pad * 2;
    const heroSize = Math.round(Math.min(w, h) * 0.054);

    ctx.fillStyle = th.bg;
    ctx.fillRect(0, 0, w, h);

    ctx.save();
    applyCanvasCameraFx(ctx, w, h, t, prog, pulse, energy);
    drawVariantContent(t, w, h, th, lines, activeIdx, entry, prog, energy, pulse, title, artist, slug, pad, cw, heroSize);
    ctx.restore();
    drawCanvasFrameOverlay(ctx, w, h, t, energy, th);
  }

  function drawVariantContent(t, w, h, th, lines, activeIdx, entry, prog, energy, pulse, title, artist, slug, pad, cw, heroSize) {
    // Background ambient glow + dust particles
    const g = ctx.createRadialGradient(w * 0.5, h * 0.42, 10, w * 0.5, h * 0.42, Math.max(w, h) * 0.7);
    g.addColorStop(0, `${th.accent}${Math.round((0.10 + pulse * 0.10) * 255).toString(16).padStart(2, "0")}`);
    g.addColorStop(0.55, `${th.accent2}0d`);
    g.addColorStop(1, "transparent");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    ctx.fillStyle = `${th.text}33`;
    for (let d = 0; d < 26; d++) {
      const dx = ((d * 137 + t * (12 + (d % 5) * 4)) % w + w) % w;
      const dy = ((d * 251 - t * (9 + (d % 4) * 3)) % h + h) % h;
      ctx.beginPath();
      ctx.arc(dx, dy, 1.3 + (d % 2), 0, Math.PI * 2);
      ctx.fill();
    }

    // Specialized visual layouts across 90 variants
    if (activeVariant === "matrix-audio-equalizer") {
      drawTopBar(ctx, w, pad, `DSP // ${title.toUpperCase()}`, `133 BPM`, th);
      const topY = pad + 68;
      const eqH = Math.round(h * 0.44);
      rr(ctx, pad, topY, cw, eqH, 14);
      ctx.fillStyle = th.surface; ctx.fill();
      const bands = 20, rows = 14, gap = 6;
      const bw = (cw - gap * (bands + 1)) / bands;
      const bh = (eqH - gap * (rows + 1)) / rows;
      for (let b = 0; b < bands; b++) {
        const val = clamp01(0.22 + energy * 0.52 + pulse * 0.25 + 0.22 * Math.sin(t * 7 + b * 0.5));
        const lit = Math.max(1, Math.round(val * rows));
        for (let r = 0; r < rows; r++) {
          ctx.fillStyle = r < lit ? (r >= rows - 2 ? th.accent2 : th.accent) : "rgba(255,255,255,0.06)";
          ctx.fillRect(pad + gap + b * (bw + gap), topY + eqH - gap - (r + 1) * (bh + gap) + gap, Math.max(3, bw), Math.max(3, bh));
        }
      }
      drawLyricCenter(ctx, w / 2, topY + eqH + (h - pad - 88 - (topY + eqH)) / 2, cw - 20, entry.text, th, pulse, heroSize);
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "raytracing-wireframe-cube") {
      drawTopBar(ctx, w, pad, `MESH.3D // ${slug.toUpperCase()}`, `${fmtTime(t)}`, th);
      const cy = h * 0.37;
      const scale = Math.min(w, h) * (0.16 + pulse * 0.03);
      const ax = t * 0.9, ay = t * 1.35, az = t * 0.4;
      const verts = [[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]];
      const edges = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
      const pts = verts.map(([x,y,z]) => {
        const y1 = y * Math.cos(ax) - z * Math.sin(ax), z1 = y * Math.sin(ax) + z * Math.cos(ax);
        const x2 = x * Math.cos(ay) + z1 * Math.sin(ay), z2 = -x * Math.sin(ay) + z1 * Math.cos(ay);
        const x3 = x2 * Math.cos(az) - y1 * Math.sin(az), y3 = x2 * Math.sin(az) + y1 * Math.cos(az);
        const f = 3.2 / (3.2 - z2 * 0.55);
        return [w / 2 + x3 * scale * f, cy + y3 * scale * f];
      });
      ctx.strokeStyle = th.accent; ctx.lineWidth = 3 + pulse * 1.5;
      ctx.shadowColor = th.accent; ctx.shadowBlur = 16;
      ctx.beginPath();
      edges.forEach(([a,b]) => { ctx.moveTo(pts[a][0], pts[a][1]); ctx.lineTo(pts[b][0], pts[b][1]); });
      ctx.stroke(); ctx.shadowBlur = 0;
      pts.forEach(([px, py]) => { ctx.fillStyle = th.accent2; ctx.beginPath(); ctx.arc(px, py, 5, 0, Math.PI * 2); ctx.fill(); });
      drawLyricCenter(ctx, w / 2, h * 0.69, cw - 20, entry.text, th, pulse, heroSize);
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "cyber-radar-sonar" || activeVariant === "shader-audio-orb") {
      drawTopBar(ctx, w, pad, activeVariant === "cyber-radar-sonar" ? `SONAR // ${slug.toUpperCase()}` : `ORB // ${artist.toUpperCase()}`, `133 BPM`, th);
      const cx = w / 2, cy = h * 0.38, rMax = Math.min(w, h) * 0.22;
      if (activeVariant === "cyber-radar-sonar") {
        ctx.strokeStyle = `${th.accent}55`; ctx.lineWidth = 1.5;
        [0.33, 0.66, 1].forEach((f) => { ctx.beginPath(); ctx.arc(cx, cy, rMax * f, 0, Math.PI * 2); ctx.stroke(); });
        ctx.beginPath(); ctx.moveTo(cx - rMax, cy); ctx.lineTo(cx + rMax, cy); ctx.moveTo(cx, cy - rMax); ctx.lineTo(cx, cy + rMax); ctx.stroke();
        const sw = (t * 2.1) % (Math.PI * 2);
        ctx.fillStyle = `${th.accent}2e`; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.arc(cx, cy, rMax, sw - 0.55, sw); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = th.accent; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(sw) * rMax, cy + Math.sin(sw) * rMax); ctx.stroke();
        for (let b = 0; b < 5; b++) {
          const ang = b * 1.2 + 0.5, dst = rMax * (0.3 + ((b * 37) % 55) / 100);
          ctx.fillStyle = b % 2 ? th.accent2 : th.accent;
          ctx.beginPath(); ctx.arc(cx + Math.cos(ang) * dst, cy + Math.sin(ang) * dst, 4 + pulse * 4, 0, Math.PI * 2); ctx.fill();
        }
      } else {
        for (let ring = 0; ring < 3; ring++) {
          ctx.beginPath();
          for (let a = 0; a <= 64; a++) {
            const ang = (a / 64) * Math.PI * 2;
            const r = rMax * (0.58 + ring * 0.18) + Math.sin(ang * 5 + t * (3 + ring)) * (12 + pulse * 18);
            const px = cx + Math.cos(ang) * r, py = cy + Math.sin(ang) * r;
            if (a === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
          }
          ctx.strokeStyle = ring % 2 === 0 ? th.accent : th.accent2;
          ctx.lineWidth = 2.5;
          ctx.stroke();
        }
      }
      drawLyricCenter(ctx, w / 2, h * 0.69, cw - 20, entry.text, th, pulse, heroSize);
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "vinyl-record-turntable" || activeVariant === "spotify-code-card") {
      drawTopBar(ctx, w, pad, `${title} — ${artist}`, fmtTime(t), th);
      const cx = w / 2, cy = h * 0.36, R = Math.min(w, h) * 0.19;
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate((t * 1.4) % (Math.PI * 2));
      ctx.fillStyle = "#090d14"; ctx.beginPath(); ctx.arc(0, 0, R, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = `${th.accent}88`; ctx.lineWidth = 3; ctx.stroke();
      ctx.strokeStyle = "rgba(255,255,255,0.14)"; ctx.lineWidth = 1;
      for (let r = R * 0.48; r < R * 0.9; r += 12) { ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2); ctx.stroke(); }
      ctx.fillStyle = th.accent; ctx.beginPath(); ctx.arc(0, 0, R * 0.34, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = th.bg; ctx.beginPath(); ctx.arc(0, 0, 8, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      // Tonearm
      ctx.save();
      ctx.translate(cx + R * 0.92, cy - R * 0.88);
      ctx.rotate(0.28 + clamp01(t / Math.max(1, totalDur)) * 0.25);
      ctx.fillStyle = "#e2e8f0"; ctx.fillRect(-4, 0, 8, R * 1.05);
      ctx.restore();
      drawLyricCenter(ctx, w / 2, h * 0.68, cw - 20, entry.text, th, pulse, heroSize);
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "piano-roll-midi" || activeVariant === "drum-machine-sequencer") {
      drawTopBar(ctx, w, pad, activeVariant === "piano-roll-midi" ? `DAW // ${title.toUpperCase()}` : `TR-808 // ${slug.toUpperCase()}`, `133 BPM`, th);
      const topY = pad + 68, boxH = Math.round(h * 0.42);
      rr(ctx, pad, topY, cw, boxH, 14);
      ctx.fillStyle = th.surface; ctx.fill();
      if (activeVariant === "piano-roll-midi") {
        const lanes = 10, lh = boxH / lanes, playX = pad + cw * 0.35;
        for (let l = 0; l < lanes; l++) {
          ctx.fillStyle = l % 2 === 0 ? "rgba(255,255,255,0.03)" : "transparent";
          ctx.fillRect(pad, topY + l * lh, cw, lh);
        }
        for (let n = 0; n < 20; n++) {
          const nx = pad + (((n * 95 - t * 140) % (cw + 120) + (cw + 120)) % (cw + 120)) - 60;
          const lane = (n * 3 + Math.floor(energy * 5)) % lanes;
          const hit = nx <= playX && nx + 64 >= playX;
          ctx.fillStyle = hit ? th.accent : `${th.accent2}aa`;
          ctx.fillRect(nx, topY + lane * lh + 5, 64, Math.max(6, lh - 10));
        }
        ctx.strokeStyle = th.accent; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(playX, topY); ctx.lineTo(playX, topY + boxH); ctx.stroke();
      } else {
        const cols = 16, rows = 4, gap = 6;
        const stepW = (cw - gap * (cols + 1)) / cols;
        const stepH = (boxH - gap * (rows + 1)) / rows;
        const activeCol = Math.floor(t * (133 / 15)) % cols;
        for (let r = 0; r < rows; r++) {
          for (let col = 0; col < cols; col++) {
            const on = (col + r * 3) % (r + 2) === 0;
            const cur = col === activeCol;
            ctx.fillStyle = cur ? th.accent : on ? `${th.accent2}cc` : "rgba(255,255,255,0.08)";
            rr(ctx, pad + gap + col * (stepW + gap), topY + gap + r * (stepH + gap), stepW, stepH, 4);
            ctx.fill();
          }
        }
      }
      drawLyricCenter(ctx, w / 2, topY + boxH + (h - pad - 88 - (topY + boxH)) / 2, cw - 20, entry.text, th, pulse, heroSize);
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "win95-desktop-dialog") {
      const boxH = Math.min(460, Math.round(h * 0.56));
      const bx = pad, by = (h - boxH) / 2;
      ctx.fillStyle = "#c0c0c0"; ctx.fillRect(bx, by, cw, boxH);
      ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 3;
      ctx.strokeRect(bx + 1, by + 1, cw - 2, boxH - 2);
      const tg = ctx.createLinearGradient(bx, 0, bx + cw, 0);
      tg.addColorStop(0, "#000080"); tg.addColorStop(1, th.accent);
      ctx.fillStyle = tg; ctx.fillRect(bx + 6, by + 6, cw - 12, 38);
      ctx.fillStyle = "#ffffff"; ctx.font = '700 17px "JetBrains Mono", monospace';
      ctx.fillText(`${slug}.exe — Lytune OS 95`, bx + 16, by + 26);
      ctx.fillStyle = "#facc15"; ctx.beginPath(); ctx.arc(bx + 46, by + 112, 24, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#111"; ctx.font = '900 28px sans-serif'; ctx.textAlign = "center";
      ctx.fillText("!", bx + 46, by + 114); ctx.textAlign = "left";
      ctx.font = `700 ${Math.round(heroSize * 0.72)}px "Bricolage Grotesque", sans-serif`;
      const mLines = wrapLines(ctx, entry.text, cw - 110).slice(0, 3);
      mLines.forEach((ln, i) => ctx.fillText(ln, bx + 86, by + 95 + i * 34, cw - 104));
      rr(ctx, bx + 18, by + boxH - 150, cw - 36, 78, 4);
      ctx.fillStyle = "#0f172a"; ctx.fill();
      ctx.fillStyle = th.fn; ctx.font = '500 18px "JetBrains Mono", monospace';
      ctx.fillText(entry.code.slice(0, Math.max(1, Math.round(entry.code.length * prog))), bx + 30, by + boxH - 110, cw - 60);
      ctx.fillStyle = "#c0c0c0"; ctx.fillRect(bx + cw - 116, by + boxH - 54, 96, 34);
      ctx.strokeStyle = "#404040"; ctx.strokeRect(bx + cw - 116, by + boxH - 54, 96, 34);
      ctx.fillStyle = "#111"; ctx.font = '700 16px sans-serif'; ctx.textAlign = "center";
      ctx.fillText("OK", bx + cw - 68, by + boxH - 36); ctx.textAlign = "left";
      return;
    }

    if (activeVariant === "cyber-receipt-thermal") {
      const rx = w * 0.14, rw = w * 0.72, ry = pad + 20, rh = h - (pad + 20) * 2;
      rr(ctx, rx, ry, rw, rh, 12);
      ctx.fillStyle = "#f8fafc"; ctx.fill();
      ctx.fillStyle = "#020617"; ctx.font = '800 20px "JetBrains Mono", monospace'; ctx.textAlign = "center";
      ctx.fillText(`LYTUNE // ${title.toUpperCase()}`, w / 2, ry + 48);
      ctx.textAlign = "left"; ctx.font = '500 16px "JetBrains Mono", monospace';
      const slice = lines.slice(Math.max(0, activeIdx - 2), activeIdx + 2);
      slice.forEach((it, idx) => {
        const yPos = ry + 115 + idx * 54;
        ctx.fillStyle = it === entry ? "#020617" : "#94a3b8";
        ctx.font = it === entry ? '700 19px "JetBrains Mono", monospace' : '400 16px "JetBrains Mono", monospace';
        ctx.fillText(`${fmtTime(it.start)}  ${it.text.slice(0, 26)}`, rx + 24, yPos, rw - 48);
      });
      rr(ctx, rx + 22, ry + rh - 170, rw - 44, 72, 8);
      ctx.fillStyle = "#0f172a"; ctx.fill();
      ctx.fillStyle = "#38bdf8"; ctx.font = '500 16px "JetBrains Mono", monospace';
      ctx.fillText(entry.code.slice(0, Math.max(1, Math.round(entry.code.length * prog))), rx + 34, ry + rh - 134, rw - 68);
      ctx.fillStyle = "#020617";
      for (let b = 0; b < 32; b++) {
        ctx.fillRect(w / 2 - 120 + b * 7.5, ry + rh - 68, b % 3 === 0 ? 4 : 2, 34);
      }
      return;
    }

    if (activeVariant === "grafana-metrics-panel" || activeVariant === "stock-ticker-bloomberg" || activeVariant === "audio-oscilloscope-ide") {
      drawTopBar(ctx, w, pad, `${activeVariant.split("-")[0].toUpperCase()} // ${title}`, `${Math.round(energy * 100)}% · 133 BPM`, th);
      const topY = pad + 68, gh = Math.round(h * 0.36);
      rr(ctx, pad, topY, cw, gh, 14);
      ctx.fillStyle = th.surface; ctx.fill();
      ctx.beginPath();
      for (let i = 0; i <= 48; i++) {
        const px = pad + (i / 48) * cw;
        const val = clamp01(0.25 + energy * 0.45 + 0.22 * Math.sin(i * 0.42 - t * 4.4) + pulse * 0.18 * Math.cos(i * 0.8 + t * 5));
        const py = topY + gh - (val * gh * 0.78 + gh * 0.1);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.strokeStyle = th.accent; ctx.lineWidth = 3.5; ctx.stroke();
      ctx.lineTo(pad + cw, topY + gh); ctx.lineTo(pad, topY + gh); ctx.closePath();
      const ag = ctx.createLinearGradient(0, topY, 0, topY + gh);
      ag.addColorStop(0, `${th.accent}44`); ag.addColorStop(1, "transparent");
      ctx.fillStyle = ag; ctx.fill();
      drawLyricCenter(ctx, w / 2, topY + gh + (h - pad - 88 - (topY + gh)) / 2, cw - 20, entry.text, th, pulse, heroSize);
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "cinema-letterbox-sub") {
      const matte = Math.round(h * 0.14);
      ctx.fillStyle = "#000000";
      ctx.fillRect(0, 0, w, matte);
      ctx.fillRect(0, h - matte, w, matte);
      ctx.fillStyle = "#94a3b8"; ctx.font = '500 16px "JetBrains Mono", monospace';
      ctx.fillText(`2.39:1 ANAMORPHIC · ${artist.toUpperCase()}`, pad, matte / 2 + 6);
      ctx.textAlign = "right"; ctx.fillStyle = th.accent;
      ctx.fillText(`${fmtTime(t)}:00`, w - pad, matte / 2 + 6); ctx.textAlign = "left";
      drawLyricCenter(ctx, w / 2, h - matte - 90, cw - 20, entry.text, th, pulse, Math.round(heroSize * 0.92));
      ctx.fillStyle = th.fn; ctx.font = '500 18px "JetBrains Mono", monospace';
      ctx.fillText(entry.code, pad, h - matte / 2 + 6, cw);
      return;
    }

    if (activeVariant === "iphone-imessage-typing") {
      drawTopBar(ctx, w, pad, `${artist} · iMessage`, `${title} · 133 BPM`, th);
      const prevTxt = activeIdx > 0 ? lines[activeIdx - 1].text : `${title} — ${artist}`;
      const inY = pad + 92;
      rr(ctx, pad, inY, Math.round(cw * 0.78), 78, 22);
      ctx.fillStyle = th.surface; ctx.fill();
      ctx.strokeStyle = "rgba(255,255,255,0.14)"; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.fillStyle = th.muted; ctx.font = '600 20px "Space Grotesk", sans-serif';
      ctx.textBaseline = "middle";
      ctx.fillText(prevTxt.slice(0, 44), pad + 20, inY + 39, cw * 0.78 - 36);

      const outW = Math.round(cw * 0.84), outX = w - pad - outW, outY = Math.round(h * 0.42);
      rr(ctx, outX, outY, outW, 134, 24);
      ctx.fillStyle = th.accent; ctx.fill();
      ctx.fillStyle = th.bg; ctx.font = `800 ${Math.round(heroSize * 0.76)}px "Bricolage Grotesque", sans-serif`;
      const outLines = wrapLines(ctx, entry.text, outW - 36).slice(0, 2);
      outLines.forEach((ln, i) => ctx.fillText(ln, outX + 18, outY + (outLines.length === 1 ? 67 : 44 + i * 44), outW - 36));

      const dotY = outY + 158;
      rr(ctx, pad, dotY, 74, 34, 17);
      ctx.fillStyle = th.surface; ctx.fill();
      for (let d = 0; d < 3; d++) {
        ctx.fillStyle = th.accent;
        ctx.beginPath(); ctx.arc(pad + 20 + d * 17, dotY + 17 + Math.sin(t * 7 + d) * 2.5, 4, 0, Math.PI * 2); ctx.fill();
      }
      ctx.fillStyle = th.muted; ctx.textAlign = "right"; ctx.font = '500 15px "JetBrains Mono", monospace';
      ctx.fillText(`Delivered · ${fmtTime(t)}`, w - pad, dotY + 18); ctx.textAlign = "left";
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "instagram-notes-lyric") {
      drawTopBar(ctx, w, pad, `@${slug}`, `♫ 133 BPM`, th);
      const bx = pad + Math.round(cw * 0.08), bw = Math.round(cw * 0.84), by = Math.round(h * 0.21), bh = 148;
      rr(ctx, bx, by, bw, bh, 26);
      ctx.fillStyle = th.surface; ctx.fill();
      ctx.strokeStyle = "rgba(255,255,255,0.16)"; ctx.lineWidth = 1.5; ctx.stroke();
      drawLyricCenter(ctx, w / 2, by + bh / 2, bw - 32, entry.text, th, pulse, Math.round(heroSize * 0.72));
      ctx.fillStyle = th.surface;
      ctx.beginPath(); ctx.arc(w / 2, by + bh + 22, 12, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(w / 2, by + bh + 46, 7, 0, Math.PI * 2); ctx.fill();

      const ay = Math.round(h * 0.56), ar = Math.round(Math.min(w, h) * 0.11);
      ctx.beginPath(); ctx.arc(w / 2, ay, ar + 7, 0, Math.PI * 2);
      ctx.fillStyle = th.accent; ctx.fill();
      ctx.beginPath(); ctx.arc(w / 2, ay, ar, 0, Math.PI * 2);
      ctx.fillStyle = th.bg; ctx.fill();
      ctx.fillStyle = th.text; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.font = `800 ${Math.round(ar * 0.7)}px "Bricolage Grotesque", sans-serif`;
      const ini = (artist.split(/\s+/).slice(0, 2).map((s) => s[0] || "").join("") || "LY").toUpperCase();
      ctx.fillText(ini, w / 2, ay); ctx.textAlign = "left";
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "cursor-ai-composer") {
      const cy = pad + 44, ch = Math.round(h * 0.36);
      rr(ctx, pad, cy, cw, ch, 16);
      ctx.fillStyle = th.surface; ctx.fill();
      ctx.strokeStyle = "rgba(255,255,255,0.14)"; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.fillStyle = th.text; ctx.font = '700 17px "JetBrains Mono", monospace';
      ctx.textBaseline = "middle";
      ctx.fillText(`Composer · ${slug}.ts`, pad + 18, cy + 28);
      rr(ctx, w - pad - 156, cy + 12, 140, 32, 16);
      ctx.fillStyle = "#22c55e"; ctx.fill();
      ctx.fillStyle = "#052e16"; ctx.font = '800 14px "Space Grotesk", sans-serif'; ctx.textAlign = "center";
      ctx.fillText("Accept All ⌘⏎", w - pad - 86, cy + 28); ctx.textAlign = "left";

      rr(ctx, pad + 16, cy + 64, cw - 32, 48, 10);
      ctx.fillStyle = "rgba(239,68,68,0.16)"; ctx.fill();
      ctx.fillStyle = "#fca5a5"; ctx.font = '500 17px "JetBrains Mono", monospace';
      ctx.fillText(`- // previous_beat("${slug}")`, pad + 28, cy + 88, cw - 56);

      rr(ctx, pad + 16, cy + 126, cw - 32, 74, 10);
      ctx.fillStyle = "rgba(34,197,94,0.18)"; ctx.fill();
      ctx.strokeStyle = "rgba(74,222,128,0.4)"; ctx.stroke();
      ctx.fillStyle = th.fn;
      ctx.fillText(`+ ${entry.code.slice(0, Math.max(1, Math.round(entry.code.length * prog)))}_`, pad + 28, cy + 163, cw - 56);

      drawLyricCenter(ctx, w / 2, cy + ch + (h - pad - (cy + ch)) * 0.48, cw - 20, entry.text, th, pulse, heroSize);
      return;
    }

    if (activeVariant === "lyrics-karaoke-glow") {
      drawTopBar(ctx, w, pad, `${title.toUpperCase()} · VOCAL SYNC`, `${fmtTime(t)} / ${fmtTime(totalDur)}`, th);
      const words = String(entry.text || "").split(/\s+/).filter(Boolean);
      const activeWord = Math.min(words.length - 1, Math.floor(prog * words.length * 1.1));
      const wordSz = Math.round(heroSize * 0.92);
      ctx.font = `800 ${wordSz}px "Bricolage Grotesque", sans-serif`;
      ctx.textBaseline = "middle";
      const rowsW = [[]];
      let rowCurW = 0;
      const maxRowW = cw - 40;
      words.forEach((wd) => {
        const ww = ctx.measureText(wd).width + 32;
        if (rowCurW + ww > maxRowW && rowsW[rowsW.length - 1].length) {
          rowsW.push([wd]);
          rowCurW = ww;
        } else {
          rowsW[rowsW.length - 1].push(wd);
          rowCurW += ww + 10;
        }
      });
      const lh = wordSz * 1.48;
      const startY = h * 0.44 - ((rowsW.length - 1) * lh) / 2;
      let flatIdx = 0;
      rowsW.forEach((rowArr, rIdx) => {
        const widths = rowArr.map((wd) => ctx.measureText(wd).width + 26);
        const totalRowW = widths.reduce((a, b) => a + b, 0) + (rowArr.length - 1) * 10;
        let rx = w / 2 - totalRowW / 2;
        const ry = startY + rIdx * lh;
        rowArr.forEach((wd, cIdx) => {
          const boxW = widths[cIdx];
          if (flatIdx === activeWord) {
            rr(ctx, rx, ry - wordSz * 0.62, boxW, wordSz * 1.24, 14);
            ctx.fillStyle = th.accent; ctx.fill();
            ctx.fillStyle = th.bg;
          } else {
            ctx.fillStyle = flatIdx < activeWord ? th.text : `${th.text}55`;
          }
          ctx.textAlign = "center";
          ctx.fillText(wd, rx + boxW / 2, ry);
          rx += boxW + 10;
          flatIdx += 1;
        });
      });
      ctx.textAlign = "left";
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "iphone-notes-confession") {
      const cardY = Math.round(h * 0.16), cardH = Math.round(h * 0.68);
      rr(ctx, pad, cardY, cw, cardH, 18);
      ctx.fillStyle = "#1c1917"; ctx.fill();
      ctx.strokeStyle = "rgba(251,191,36,0.3)"; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.fillStyle = "#fbbf24"; ctx.font = '700 18px "Space Grotesk", sans-serif';
      ctx.textBaseline = "middle";
      ctx.fillText("‹ Notes", pad + 22, cardY + 32);
      ctx.textAlign = "right"; ctx.fillText("Done", w - pad - 22, cardY + 32);
      ctx.textAlign = "center"; ctx.fillStyle = "#a8a29e"; ctx.font = '500 15px "Space Grotesk", sans-serif';
      ctx.fillText(`Today at 02:17 AM · ${title}`, w / 2, cardY + 66);
      ctx.textAlign = "left";

      if (activeIdx > 0) {
        ctx.fillStyle = "#a8a29e"; ctx.font = '600 22px "Bricolage Grotesque", sans-serif';
        ctx.fillText(lines[activeIdx - 1].text, pad + 24, cardY + 132, cw - 48);
      }
      const typedLyric = entry.text.slice(0, Math.max(1, Math.round(entry.text.length * clamp01((t - entry.start) / (span * 0.78)))));
      ctx.fillStyle = "#fffbeb"; ctx.font = `700 ${Math.round(heroSize * 0.85)}px "Bricolage Grotesque", sans-serif`;
      const wrapped = wrapLines(ctx, typedLyric + "|", cw - 48).slice(0, 3);
      wrapped.forEach((ln, i) => ctx.fillText(ln, pad + 24, cardY + 198 + i * 48, cw - 48));

      rr(ctx, pad + 20, cardY + cardH - 88, cw - 40, 62, 10);
      ctx.fillStyle = "rgba(0,0,0,0.4)"; ctx.fill();
      ctx.fillStyle = "#fbbf24"; ctx.font = '500 16px "JetBrains Mono", monospace';
      ctx.fillText(`// ${entry.code.slice(0, Math.max(1, Math.round(entry.code.length * prog)))}`, pad + 34, cardY + cardH - 57, cw - 68);
      return;
    }

    if (activeVariant === "macro-cursor-zoom-type" || activeVariant === "sublime-minimap-zoom") {
      const z = 1.24 + Math.sin(prog * Math.PI) * 0.26 + pulse * 0.04;
      const panX = (0.36 - prog * 0.72) * w * 0.14;
      ctx.save();
      ctx.translate(w / 2 + panX, h * 0.48);
      ctx.scale(z, z);
      ctx.translate(-w / 2, -h * 0.48);
      const boxY = Math.round(h * 0.22), boxH = Math.round(h * 0.28);
      rr(ctx, pad, boxY, cw, boxH, 16);
      ctx.fillStyle = th.surface; ctx.fill();
      ctx.strokeStyle = th.accent; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = th.muted; ctx.font = '600 14px "JetBrains Mono", monospace';
      ctx.fillText(`${slug}.ts   ZOOM ${z.toFixed(2)}x`, pad + 18, boxY + 28);
      const typed = entry.code.slice(0, Math.max(1, Math.round(entry.code.length * prog)));
      ctx.fillStyle = th.fn; ctx.font = '700 20px "JetBrains Mono", monospace';
      ctx.fillText(`${activeIdx + 1}  ${typed}▌`, pad + 18, boxY + boxH * 0.56, cw - 36);
      if (activeVariant === "sublime-minimap-zoom") {
        for (let i = 0; i < 8; i++) {
          ctx.fillStyle = i === 3 ? th.accent : "rgba(255,255,255,0.22)";
          ctx.fillRect(w - pad - 54, boxY + 42 + i * 16, 22 + ((i * 7) % 18), 5);
        }
      }
      drawLyricCenter(ctx, w / 2, boxY + boxH + 110, cw - 20, entry.text, th, pulse, Math.round(heroSize * 0.9));
      ctx.restore();
      return;
    }

    if (activeVariant === "google-search-zoom" || activeVariant === "arc-browser-url-zoom" || activeVariant === "ai-slash-command-zoom") {
      const z = 1.12 + Math.sin(prog * Math.PI) * 0.18;
      const panX = (0.3 - prog * 0.6) * w * 0.10;
      ctx.save();
      ctx.translate(w / 2 + panX, h * 0.46);
      ctx.scale(z, z);
      ctx.translate(-w / 2, -h * 0.46);
      const by = Math.round(h * 0.30);
      rr(ctx, pad, by, cw, 68, 34);
      ctx.fillStyle = th.surface; ctx.fill();
      ctx.strokeStyle = th.accent; ctx.lineWidth = 2; ctx.stroke();
      const prefix = activeVariant === "arc-browser-url-zoom" ? "⌘T  https://lytune.dev/" : activeVariant === "ai-slash-command-zoom" ? "/lyrics  " : "⌕  ";
      const typed = entry.text.slice(0, Math.max(1, Math.round(entry.text.length * Math.min(1, prog * 1.15))));
      ctx.fillStyle = th.text; ctx.font = '700 20px "Space Grotesk", sans-serif';
      ctx.textBaseline = "middle";
      ctx.fillText(`${prefix}${typed}|`, pad + 24, by + 34, cw - 48);
      rr(ctx, pad, by + 84, cw, 128, 16);
      ctx.fillStyle = th.surface; ctx.fill();
      ctx.fillStyle = th.accent; ctx.font = '700 24px "Bricolage Grotesque", sans-serif';
      ctx.fillText(entry.text, pad + 22, by + 132, cw - 44);
      ctx.fillStyle = th.fn; ctx.font = '500 16px "JetBrains Mono", monospace';
      ctx.fillText(entry.code, pad + 22, by + 178, cw - 44);
      ctx.restore();
      return;
    }

    if (activeVariant === "typewriter-carriage-zoom" || activeVariant === "instant-polaroid-frame") {
      const carriageX = activeVariant === "typewriter-carriage-zoom" ? (0.28 - prog * 0.56) * 56 : 0;
      ctx.save();
      ctx.translate(w / 2 + carriageX, h / 2);
      if (activeVariant === "instant-polaroid-frame") ctx.rotate(Math.sin(t * 1.4) * 0.04);
      ctx.translate(-w / 2, -h / 2);
      const ry = Math.round(h * 0.18), rh = Math.round(h * 0.64);
      rr(ctx, pad, ry, cw, rh, 14);
      ctx.fillStyle = "#f5efe6"; ctx.fill();
      if (activeVariant === "instant-polaroid-frame") {
        rr(ctx, pad + 20, ry + 20, cw - 40, Math.round(rh * 0.56), 8);
        ctx.fillStyle = th.bg; ctx.fill();
        drawLyricCenter(ctx, w / 2, ry + 20 + Math.round(rh * 0.28), cw - 70, entry.text, th, pulse, Math.round(heroSize * 0.85));
        ctx.fillStyle = "#334155"; ctx.font = '700 16px "JetBrains Mono", monospace';
        ctx.fillText(`${artist} · ${title}`, pad + 24, ry + rh - 96, cw - 48);
        ctx.fillText(entry.code, pad + 24, ry + rh - 56, cw - 48);
      } else {
        const typed = entry.text.slice(0, Math.max(1, Math.round(entry.text.length * Math.min(1, prog * 1.1))));
        ctx.fillStyle = "#1c1917"; ctx.font = `700 ${Math.round(heroSize * 0.85)}px "JetBrains Mono", monospace`;
        wrapLines(ctx, `${typed}|`, cw - 48).slice(0, 3).forEach((ln, i) => ctx.fillText(ln, pad + 24, ry + 110 + i * 48, cw - 48));
        ctx.fillStyle = "#57534e"; ctx.font = '500 16px "JetBrains Mono", monospace';
        ctx.fillText(entry.code, pad + 24, ry + rh - 60, cw - 48);
      }
      ctx.restore();
      return;
    }

    if (activeVariant === "whatsapp-dark-chat" || activeVariant === "tiktok-live-stream" || activeVariant === "instagram-close-friends" || activeVariant === "discord-cyber-dm") {
      drawTopBar(ctx, w, pad, activeVariant === "tiktok-live-stream" ? `@${slug}  ● LIVE` : activeVariant === "instagram-close-friends" ? "★ Close Friends" : `${artist} · online`, fmtTime(t), th);
      const midY = Math.round(h * 0.42);
      rr(ctx, pad + 12, midY - 70, cw - 24, 150, 22);
      ctx.fillStyle = activeVariant === "whatsapp-dark-chat" ? "#005c4b" : th.surface; ctx.fill();
      ctx.strokeStyle = activeVariant === "instagram-close-friends" ? "#22c55e" : th.accent; ctx.lineWidth = 2; ctx.stroke();
      drawLyricCenter(ctx, w / 2, midY + 4, cw - 60, entry.text, th, pulse, Math.round(heroSize * 0.85));
      if (activeVariant === "whatsapp-dark-chat") {
        ctx.fillStyle = "#53bdeb"; ctx.font = '700 13px "JetBrains Mono", monospace'; ctx.textAlign = "right";
        ctx.fillText(`${fmtTime(t)} ✓✓`, w - pad - 28, midY + 62); ctx.textAlign = "left";
      }
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    if (activeVariant === "capcut-3d-tilt-bounce" || activeVariant === "kinetic-crash-zoom" || activeVariant === "spotify-wrapped-poster" || activeVariant === "spatial-vision-glass" || activeVariant === "sniper-hud-reticle" || activeVariant === "handycam-rec-viewfinder") {
      const z = 0.96 + Math.pow(pulse, 1.3) * 0.16;
      ctx.save();
      ctx.translate(w / 2, h / 2);
      if (activeVariant === "capcut-3d-tilt-bounce" || activeVariant === "spatial-vision-glass") ctx.rotate(Math.sin(t * 2.1) * 0.06);
      ctx.scale(z, z);
      ctx.translate(-w / 2, -h / 2);
      drawTopBar(ctx, w, pad, activeVariant === "handycam-rec-viewfinder" ? "● REC  ZOOM 1.8x" : activeVariant === "sniper-hud-reticle" ? "LOCKED · 2.8x" : `${title.toUpperCase()}`, fmtTime(t), th);
      rr(ctx, pad + 8, Math.round(h * 0.25), cw - 16, Math.round(h * 0.42), 24);
      ctx.fillStyle = `${th.surface}dd`; ctx.fill();
      ctx.strokeStyle = th.accent; ctx.lineWidth = 2.5; ctx.stroke();
      drawLyricCenter(ctx, w / 2, Math.round(h * 0.46), cw - 52, entry.text, th, pulse, Math.round(heroSize * 0.98));
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      ctx.restore();
      return;
    }

    if (activeVariant === "waveform-seekbar-zoom" || activeVariant === "cinema-pause-overlay" || activeVariant === "figma-infinite-canvas") {
      drawTopBar(ctx, w, pad, activeVariant === "cinema-pause-overlay" ? "PAUSED · S01:E07" : activeVariant === "figma-infinite-canvas" ? "Artboard · 164%" : `WAVEFORM · ${title}`, fmtTime(t), th);
      const midY = Math.round(h * 0.34);
      for (let i = 0; i < 28; i++) {
        const bh = 20 + Math.round((0.25 + energy * 0.45 + Math.abs(Math.sin(i * 0.55 + t * 5)) * 0.45) * 90);
        const bx = pad + (i / 28) * cw;
        ctx.fillStyle = (i / 28) <= clamp01(t / Math.max(1, totalDur)) ? th.accent : "rgba(255,255,255,0.2)";
        ctx.fillRect(bx, midY - bh / 2, Math.max(4, cw / 36), bh);
      }
      drawLyricCenter(ctx, w / 2, Math.round(h * 0.60), cw - 20, entry.text, th, pulse, heroSize);
      drawCodeBar(ctx, pad, h - pad - 74, cw, 74, entry.code, prog, th);
      return;
    }

    const PHOTO_VARIANTS = new Set([
      "wrapped-aura-photo", "wrapped-artist-persona", "ios-lockscreen-player", "apple-music-sing-cover",
      "vogue-magazine-cover", "kpop-hologram-photocard", "y2k-cyber-digicam", "kodak-film-contact",
      "scrapbook-ransom-collage", "newspaper-front-headline", "vinyl-gatefold-sleeve", "museum-gallery-plaque",
      "spotify-canvas-loop", "polaroid-clothesline-drop", "couple-chat-wallpaper", "festival-tour-poster",
      "vhs-camcorder-memory", "cd-jewel-case-insert", "pinterest-moodboard-grid", "cinema-imax-poster",
    ]);
    if (PHOTO_VARIANTS.has(activeVariant)) {
      const fullBleed = activeVariant === "ios-lockscreen-player" || activeVariant === "spotify-canvas-loop" || activeVariant === "vhs-camcorder-memory" || activeVariant === "couple-chat-wallpaper" || activeVariant === "apple-music-sing-cover";
      if (fullBleed) {
        drawPhotoCover(ctx, 0, 0, w, h, 0, th, pulse, artist);
        const sc = ctx.createLinearGradient(0, 0, 0, h);
        sc.addColorStop(0, "rgba(2,6,23,0.48)"); sc.addColorStop(0.5, "rgba(2,6,23,0.25)"); sc.addColorStop(1, "rgba(2,6,23,0.88)");
        ctx.fillStyle = sc; ctx.fillRect(0, 0, w, h);
        if (activeVariant === "ios-lockscreen-player") {
          ctx.fillStyle = "#f8fafc"; ctx.textAlign = "center";
          ctx.font = `800 ${Math.round(w * 0.14)}px "Bricolage Grotesque", sans-serif`;
          ctx.fillText("02:17", w / 2, pad + Math.round(h * 0.12)); ctx.textAlign = "left";
        } else if (activeVariant === "vhs-camcorder-memory") {
          ctx.fillStyle = "#f8fafc"; ctx.font = '800 20px "JetBrains Mono", monospace';
          ctx.fillText(`PLAY ▶   ${fmtTime(t)}:00`, pad, pad + 32);
        }
        drawLyricCenter(ctx, w / 2, Math.round(h * (activeVariant === "ios-lockscreen-player" ? 0.58 : 0.72)), cw - 36, entry.text, th, pulse, Math.round(heroSize * 0.96));
        drawTopBar(ctx, w, pad, `${artist} · ${title}`, fmtTime(t), th);
      } else {
        const badge = activeVariant === "wrapped-aura-photo" ? "#1 TOP SONG" : activeVariant === "vogue-magazine-cover" ? "LYTUNE ISSUE 09" : activeVariant === "y2k-cyber-digicam" ? "FINE 5.0MP · '26 12 06" : activeVariant === "newspaper-front-headline" ? "THE MIDNIGHT CHRONICLE" : `${title.toUpperCase()}`;
        drawTopBar(ctx, w, pad, badge, fmtTime(t), th);
        const py = pad + 72, ph = Math.round(h * 0.44);
        drawPhotoCover(ctx, pad + 18, py, cw - 36, ph, activeVariant === "wrapped-artist-persona" ? Math.round((cw - 36) / 2) : 20, th, pulse, artist);
        drawLyricCenter(ctx, w / 2, py + ph + Math.round((h - pad - (py + ph)) * 0.48), cw - 24, entry.text, th, pulse, Math.round(heroSize * 0.94));
      }
      return;
    }

    // Default adaptable studio blueprint for code-IDE / diff / terminal / pipeline / dashboard variants
    drawTopBar(ctx, w, pad, `${activeVariant} · ${slug}.ts`, `${fmtTime(t)} / ${fmtTime(totalDur)}`, th);
    const bodyY = pad + 68;
    const codeBoxH = Math.round(h * 0.30);
    rr(ctx, pad, bodyY, cw, codeBoxH, 14);
    ctx.fillStyle = th.surface; ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,0.12)"; ctx.lineWidth = 1.5; ctx.stroke();

    // Multi-line code preview highlighting active line
    const slice = lines.slice(Math.max(0, activeIdx - 1), activeIdx + 2);
    ctx.font = '500 19px "JetBrains Mono", monospace';
    slice.forEach((ln, idx) => {
      const rowY = bodyY + 46 + idx * 54;
      const isCur = ln === entry;
      if (isCur) {
        ctx.fillStyle = activeVariant.includes("conflict") || activeVariant.includes("diff") ? `${th.accent2}26` : `${th.accent}22`;
        ctx.fillRect(pad + 6, rowY - 22, cw - 12, 42);
      }
      const prefix = activeVariant.includes("diff") ? (isCur ? "+ " : "- ") : activeVariant.includes("terminal") || activeVariant.includes("cli") || activeVariant.includes("ssh") ? "$ " : `${String(lines.indexOf(ln) + 1).padStart(2, "0")} `;
      const txtShown = isCur ? ln.code.slice(0, Math.max(1, Math.round(ln.code.length * prog))) + "_" : ln.code;
      ctx.fillStyle = isCur ? th.fn : th.muted;
      ctx.fillText(prefix + txtShown, pad + 18, rowY, cw - 36);
    });

    // Main vocal-synced lyric hero stage
    const midY = bodyY + codeBoxH + (h - pad - 88 - (bodyY + codeBoxH)) / 2;
    drawLyricCenter(ctx, w / 2, midY, cw - 20, entry.text, th, pulse, heroSize);

    // Progress + artist footer
    const footY = h - pad - 44;
    rr(ctx, pad, footY, cw, 6, 3);
    ctx.fillStyle = "rgba(255,255,255,0.12)"; ctx.fill();
    rr(ctx, pad, footY, cw * clamp01(t / Math.max(1, totalDur)), 6, 3);
    ctx.fillStyle = th.accent; ctx.fill();
    ctx.fillStyle = th.muted; ctx.font = '500 15px "JetBrains Mono", monospace';
    ctx.fillText(`${artist} — ${title} · ${activeVariant}`, pad, footY + 26, cw);
  }

  function renderStage() {
    drawStudioFrame(demoTime);
    if (titleLabel) titleLabel.textContent = `${activeVariant} / ${activeTheme} (${activeAspect})${activeFx !== "none" ? ` · fx:${activeFx}` : ""}`;
    if (cmdEl) cmdEl.textContent = `python scripts/render_html_to_mp4.py --variant ${activeVariant} --theme ${activeTheme} --aspect ${activeAspect}${activeFx !== "none" ? ` --fx ${activeFx}` : ""} --max-duration 30`;
    if (scrubber) {
      scrubber.max = String(totalDur);
      scrubber.value = String(demoTime.toFixed(2));
    }
    if (timecodeEl) timecodeEl.textContent = `${fmtTime(demoTime)} / ${fmtTime(totalDur)}`;
    document.querySelectorAll(".variant-tile").forEach((el) => {
      el.classList.toggle("active", el.dataset.variant === activeVariant);
    });
  }

  function tick(ts) {
    if (!lastTs) lastTs = ts;
    const dt = Math.min(0.1, (ts - lastTs) / 1000);
    lastTs = ts;
    if (isPlaying) {
      if (hasUploadedAudio && !audioEl.paused) {
        demoTime = audioEl.currentTime || 0;
        if (audioEl.ended) {
          stopPlayback();
          if (isRecording) stopRecording();
        }
      } else {
        demoTime += dt;
        if (demoTime >= totalDur) {
          if (isRecording) {
            demoTime = totalDur;
            renderStage();
            stopPlayback();
            stopRecording();
            return;
          }
          demoTime = 0;
        }
      }
      renderStage();
      if (isRecording && genStatusEl) {
        const recSec = Math.max(0, (performance.now() - recStartTime) / 1000);
        genStatusEl.textContent = `Recording ${fmtTime(recSec)} · Canvas2D + WebAudio · click Stop to save`;
      }
      rafId = requestAnimationFrame(tick);
    }
  }

  function startPlayback() {
    if (audioCtx && audioCtx.state === "suspended") audioCtx.resume();
    isPlaying = true;
    lastTs = 0;
    if (playBtn) playBtn.textContent = "❚❚ Pause";
    if (hasUploadedAudio) audioEl.play().catch(() => {});
    cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(tick);
  }

  function stopPlayback() {
    isPlaying = false;
    if (playBtn) playBtn.textContent = "▶ Play";
    if (hasUploadedAudio && !audioEl.paused) audioEl.pause();
    cancelAnimationFrame(rafId);
  }

  function ensureAudioGraph() {
    if (audioCtx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    audioCtx = new AC();
    const src = audioCtx.createMediaElementSource(audioEl);
    analyser = audioCtx.createAnalyser();
    analyser.fftSize = 128;
    freqData = new Uint8Array(analyser.frequencyBinCount);
    streamDest = audioCtx.createMediaStreamDestination();
    src.connect(analyser);
    analyser.connect(audioCtx.destination);
    analyser.connect(streamDest);
  }

  function triggerDownload(blob, filename) {
    const u = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = u;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(u), 2000);
  }

  function startRecording() {
    if (typeof MediaRecorder === "undefined" || !canvas.captureStream) {
      if (genStatusEl) genStatusEl.textContent = "MediaRecorder unsupported in this browser; PNG export still works.";
      return;
    }
    if (hasUploadedAudio) ensureAudioGraph();
    const cStream = canvas.captureStream(30);
    const tracks = [...cStream.getVideoTracks()];
    if (hasUploadedAudio && streamDest) {
      tracks.push(...streamDest.stream.getAudioTracks());
    }
    const mixed = new MediaStream(tracks);
    const mimes = [
      "video/mp4;codecs=avc1,mp4a.40.2",
      "video/mp4",
      "video/webm;codecs=vp9,opus",
      "video/webm;codecs=vp8,opus",
      "video/webm",
    ];
    let mime = "";
    for (const m of mimes) {
      if (MediaRecorder.isTypeSupported(m)) { mime = m; break; }
    }
    recChunks = [];
    mediaRecorder = mime ? new MediaRecorder(mixed, { mimeType: mime, videoBitsPerSecond: 6000000 }) : new MediaRecorder(mixed);
    mediaRecorder.ondataavailable = (ev) => {
      if (ev.data && ev.data.size > 0) recChunks.push(ev.data);
    };
    mediaRecorder.onstop = () => {
      const usedMime = (mediaRecorder && mediaRecorder.mimeType) || mime || "video/webm";
      const ext = usedMime.includes("mp4") ? "mp4" : "webm";
      const blob = new Blob(recChunks, { type: usedMime });
      const fname = `lytune_${activeVariant}_${activeTheme}.${ext}`;
      triggerDownload(blob, fname);
      if (genStatusEl) genStatusEl.textContent = `Saved ${fname} (${(blob.size / 1048576).toFixed(2)} MB)`;
    };

    demoTime = hasUploadedAudio ? (audioEl.currentTime || 0) : 0;
    if (hasUploadedAudio && audioEl.currentTime >= totalDur - 0.3) audioEl.currentTime = 0;
    mediaRecorder.start(250);
    isRecording = true;
    recStartTime = performance.now();
    if (recordBtn) {
      recordBtn.textContent = "Stop & Save Video";
      recordBtn.classList.add("recording");
    }
    startPlayback();
  }

  function stopRecording() {
    isRecording = false;
    if (recordBtn) {
      recordBtn.textContent = "Record Video";
      recordBtn.classList.remove("recording");
    }
    if (mediaRecorder && mediaRecorder.state !== "inactive") {
      mediaRecorder.stop();
    }
  }

  // Populate 90 variants dropdown & grid
  const optFrag = document.createDocumentFragment();
  const tileFrag = document.createDocumentFragment();
  VARIANTS.forEach((v, idx) => {
    const opt = document.createElement("option");
    opt.value = v.id;
    opt.textContent = `${String(idx + 1).padStart(2, "0")}. ${v.name}`;
    optFrag.appendChild(opt);

    const card = document.createElement("button");
    card.type = "button";
    card.className = "variant-tile";
    card.dataset.variant = v.id;
    card.dataset.search = `${v.id} ${v.name} ${v.desc}`.toLowerCase();
    card.innerHTML = `<span class="variant-id">${String(idx + 1).padStart(2, "0")} · ${v.id}</span><h3>${v.name}</h3><p>${v.desc}</p>`;
    tileFrag.appendChild(card);
  });
  selectVariant.appendChild(optFrag);
  variantGrid.appendChild(tileFrag);

  function setVariant(vid) {
    activeVariant = vid;
    selectVariant.value = vid;
    renderStage();
  }

  variantGrid.addEventListener("click", (e) => {
    const card = e.target.closest(".variant-tile");
    if (!card) return;
    setVariant(card.dataset.variant);
    document.getElementById("playground").scrollIntoView({ behavior: "smooth", block: "center" });
  });

  if (prevVarBtn && nextVarBtn) {
    prevVarBtn.addEventListener("click", () => {
      const i = VARIANTS.findIndex((v) => v.id === activeVariant);
      setVariant(VARIANTS[(i - 1 + VARIANTS.length) % VARIANTS.length].id);
    });
    nextVarBtn.addEventListener("click", () => {
      const i = VARIANTS.findIndex((v) => v.id === activeVariant);
      setVariant(VARIANTS[(i + 1) % VARIANTS.length].id);
    });
  }

  const searchInput = document.getElementById("variant-search");
  const countBadge = document.getElementById("variant-count");
  if (searchInput && countBadge) {
    searchInput.addEventListener("input", () => {
      const q = searchInput.value.trim().toLowerCase();
      let shown = 0;
      variantGrid.querySelectorAll(".variant-tile").forEach((tile) => {
        const match = !q || tile.dataset.search.includes(q);
        tile.style.display = match ? "" : "none";
        if (match) shown++;
      });
      countBadge.textContent = `${shown} / ${VARIANTS.length} variants`;
    });
  }

  const themeOptFrag = document.createDocumentFragment();
  const swatchFrag = document.createDocumentFragment();
  Object.entries(THEMES).forEach(([id, t], idx) => {
    if (selectTheme) {
      const opt = document.createElement("option");
      opt.value = id;
      opt.textContent = `${String(idx + 1).padStart(2, "0")}. ${id}`;
      themeOptFrag.appendChild(opt);
    }
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "swatch-dot" + (id === activeTheme ? " active" : "");
    btn.dataset.theme = id;
    btn.title = id;
    btn.setAttribute("aria-label", `Theme ${id}`);
    btn.style.background = `linear-gradient(135deg, ${t.accent} 50%, ${t.accent2} 50%)`;
    swatchFrag.appendChild(btn);
  });
  if (selectTheme) {
    selectTheme.appendChild(themeOptFrag);
    selectTheme.value = activeTheme;
  }
  swatchBar.appendChild(swatchFrag);

  function setTheme(tid) {
    if (!THEMES[tid]) return;
    activeTheme = tid;
    if (selectTheme) selectTheme.value = tid;
    swatchBar.querySelectorAll(".swatch-dot").forEach((d) => d.classList.toggle("active", d.dataset.theme === tid));
    renderStage();
  }

  swatchBar.addEventListener("click", (e) => {
    const btn = e.target.closest(".swatch-dot");
    if (!btn) return;
    setTheme(btn.dataset.theme);
  });
  if (selectTheme) {
    selectTheme.addEventListener("change", () => setTheme(selectTheme.value));
  }
  if (selectFx) {
    selectFx.addEventListener("change", () => {
      activeFx = selectFx.value || "none";
      renderStage();
    });
  }

  selectVariant.addEventListener("change", () => setVariant(selectVariant.value));

  if (aspectSelect) {
    aspectSelect.addEventListener("change", () => {
      activeAspect = aspectSelect.value;
      const [cw, ch] = ASPECTS[activeAspect] || [720, 1280];
      canvas.width = cw;
      canvas.height = ch;
      renderStage();
    });
  }

  if (playBtn) {
    playBtn.addEventListener("click", () => (isPlaying ? stopPlayback() : startPlayback()));
  }

  if (scrubber) {
    scrubber.addEventListener("input", () => {
      demoTime = parseFloat(scrubber.value) || 0;
      if (hasUploadedAudio) audioEl.currentTime = demoTime;
      renderStage();
    });
  }

  if (audioBtn && audioInput) {
    audioBtn.addEventListener("click", () => audioInput.click());
    audioInput.addEventListener("change", () => {
      const f = audioInput.files && audioInput.files[0];
      if (!f) return;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
      objectUrl = URL.createObjectURL(f);
      audioEl.src = objectUrl;
      hasUploadedAudio = true;
      ensureAudioGraph();
      if (audioNameEl) audioNameEl.textContent = f.name;
      if (audioClearBtn) audioClearBtn.hidden = false;

      const base = f.name.replace(/\.[^/.]+$/, "");
      if (base.includes(" - ")) {
        const parts = base.split(" - ", 2);
        if (trackArtistEl) trackArtistEl.value = parts[0].trim();
        if (trackTitleEl) trackTitleEl.value = parts[1].trim();
      } else if (trackTitleEl) {
        trackTitleEl.value = base;
      }

      audioEl.onloadedmetadata = () => {
        totalDur = Math.max(2, audioEl.duration || 30);
        demoTime = 0;
        renderStage();
        if (genStatusEl) genStatusEl.textContent = `Loaded ${f.name} (${fmtTime(totalDur)}) · ready to export or record`;
      };
    });
  }

  if (audioClearBtn) {
    audioClearBtn.addEventListener("click", () => {
      stopPlayback();
      hasUploadedAudio = false;
      audioEl.removeAttribute("src");
      if (objectUrl) { URL.revokeObjectURL(objectUrl); objectUrl = null; }
      if (audioInput) audioInput.value = "";
      if (audioNameEl) audioNameEl.textContent = "Demo: Evaluasi (synth beat)";
      audioClearBtn.hidden = true;
      totalDur = 24;
      demoTime = 7.2;
      renderStage();
      if (genStatusEl) genStatusEl.textContent = "Ready · Canvas2D + WebAudio · exports locally with zero upload";
    });
  }

  if (photoBtn && photoInput) {
    photoBtn.addEventListener("click", () => photoInput.click());
    photoInput.addEventListener("change", () => {
      const f = photoInput.files && photoInput.files[0];
      if (!f) return;
      if (userPhotoUrl) URL.revokeObjectURL(userPhotoUrl);
      userPhotoUrl = URL.createObjectURL(f);
      const img = new Image();
      img.onload = () => {
        userPhotoImg = img;
        if (photoNameEl) photoNameEl.textContent = f.name;
        if (photoClearBtn) photoClearBtn.hidden = false;
        renderStage();
      };
      img.src = userPhotoUrl;
    });
  }

  if (photoClearBtn) {
    photoClearBtn.addEventListener("click", () => {
      userPhotoImg = null;
      if (userPhotoUrl) { URL.revokeObjectURL(userPhotoUrl); userPhotoUrl = null; }
      if (photoInput) photoInput.value = "";
      if (photoNameEl) photoNameEl.textContent = "Optional: Photo / Cover (Wrapped, Lockscreen, Magazine)";
      photoClearBtn.hidden = true;
      renderStage();
    });
  }

  [trackTitleEl, trackArtistEl, lyricsInputEl].forEach((el) => {
    if (el) el.addEventListener("input", () => renderStage());
  });

  if (exportPngBtn) {
    exportPngBtn.addEventListener("click", () => {
      renderStage();
      canvas.toBlob((blob) => {
        if (!blob) return;
        const fname = `lytune_${activeVariant}_${activeTheme}.png`;
        triggerDownload(blob, fname);
        if (genStatusEl) genStatusEl.textContent = `Exported frame ${fname} (${canvas.width}x${canvas.height})`;
      }, "image/png");
    });
  }

  if (recordBtn) {
    recordBtn.addEventListener("click", () => (isRecording ? stopRecording() : startRecording()));
  }

  copyCmdBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(cmdEl.textContent);
      copyCmdBtn.textContent = "Copied";
      setTimeout(() => (copyCmdBtn.textContent = "Copy"), 1400);
    } catch (_) {}
  });

  const snippets = {
    colab: `# 1. Open Google Colab (T4 GPU recommended):\nhttps://colab.research.google.com/github/josskixg/lytune/blob/main/lytune_colab.ipynb\n\n# 2. Run Step 1 to clone https://github.com/josskixg/lytune.git automatically\n# 3. Pick your song or upload an MP3, choose clip duration, variant, and theme, then render MP4`,
    skill: `Read https://raw.githubusercontent.com/josskixg/lytune/main/SKILL.md and follow its instructions to install or update the Lytune skill.`,
    cli: `# Install dependencies\npip install numpy jsonschema playwright faster-whisper yt-dlp\nplaywright install chromium\n\n# Run a 30-second vocal-synced render\npython scripts/acquire_audio.py --query "Hindia - Evaluasi" --out ./work/media\npython scripts/parse_lrc.py --lrc ./work/media/lyrics.lrc --out ./work/lyrics_tokens.json\npython scripts/analyze_audio.py --audio ./work/media/audio.mp3 --lyrics ./work/lyrics_tokens.json --title "Evaluasi" --artist "Hindia" --clip-duration 30 --out ./work/song_manifest.json\npython scripts/sync_lyrics.py ./work/song_manifest.json --whisper-align --audio ./work/media/audio.mp3 --repace --audit\npython scripts/render_variants.py --studio-dir ./work/studio --manifest ./work/studio/song_manifest.json --audio ./work/media/audio.mp3 --out-dir ./work/variants_30s --fps 30 --max-duration 30`,
  };

  const tabPre = document.getElementById("qs-code");
  const copyTabBtn = document.getElementById("qs-copy");
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      tabPre.textContent = snippets[btn.dataset.tab];
    });
  });

  copyTabBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(tabPre.textContent);
      copyTabBtn.textContent = "Copied";
      setTimeout(() => (copyTabBtn.textContent = "Copy"), 1400);
    } catch (_) {}
  });

  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 }
    );
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("is-visible"));
  }

  tabPre.textContent = snippets.colab;
  renderStage();
})();
