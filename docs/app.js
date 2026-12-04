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
  ];

  const THEMES = {
    "vscode-neon-tokyo": { bg: "#070b10", surface: "#0b1118", text: "#e2e8f0", accent: "#38bdf8", accent2: "#f472b6", kw: "#f472b6", fn: "#4ade80", str: "#86efac" },
    "vscode-catppuccin": { bg: "#11111b", surface: "#1e1e2e", text: "#cdd6f4", accent: "#cba6f7", accent2: "#f5c2e7", kw: "#cba6f7", fn: "#89b4fa", str: "#a6e3a1" },
    "vscode-dracula": { bg: "#191a24", surface: "#282a36", text: "#f8f8f2", accent: "#ff79c6", accent2: "#8be9fd", kw: "#ff79c6", fn: "#50fa7b", str: "#f1fa8c" },
    "vscode-gruvbox": { bg: "#1d2021", surface: "#282828", text: "#ebdbb2", accent: "#fabd2f", accent2: "#fe8019", kw: "#fb4934", fn: "#b8bb26", str: "#b8bb26" },
    "vscode-nord-frost": { bg: "#1e2430", surface: "#2e3440", text: "#eceff4", accent: "#88c0d0", accent2: "#81a1c1", kw: "#81a1c1", fn: "#88c0d0", str: "#a3be8c" },
    "vscode-monokai-pro": { bg: "#19181a", surface: "#2d2a2e", text: "#fcfcfa", accent: "#ffd866", accent2: "#ff6188", kw: "#ff6188", fn: "#a9dc76", str: "#ffd866" },
    "cyberpunk-glitch": { bg: "#05040d", surface: "#120a24", text: "#f8fafc", accent: "#00f5d4", accent2: "#ff2a85", kw: "#ff2a85", fn: "#00f5d4", str: "#9b5de5" },
    "editorial-film": { bg: "#141210", surface: "#1f1c18", text: "#f4efe6", accent: "#e0a96d", accent2: "#c87d55", kw: "#e0a96d", fn: "#d4c5b0", str: "#b9c4a2" },
    "liquid-glass": { bg: "#0b0e20", surface: "#171c3a", text: "#ffffff", accent: "#ff7eb6", accent2: "#60a5fa", kw: "#ff7eb6", fn: "#60a5fa", str: "#a7f3d0" },
    "vaporwave-crt": { bg: "#110624", surface: "#210e40", text: "#fff1ff", accent: "#ff71ce", accent2: "#01cdfe", kw: "#ff71ce", fn: "#01cdfe", str: "#b967ff" },
    "lofi-cassette": { bg: "#181311", surface: "#261e1a", text: "#f3e9dc", accent: "#f59e0b", accent2: "#fb923c", kw: "#f59e0b", fn: "#a3e635", str: "#bef264" },
  };

  let activeVariant = "vscode-cinema";
  let activeTheme = "vscode-neon-tokyo";

  const stage = document.getElementById("pg-stage");
  const titleLabel = document.getElementById("pg-title");
  const selectVariant = document.getElementById("pg-variant-select");
  const swatchBar = document.getElementById("pg-swatches");
  const cmdEl = document.getElementById("pg-cmd");
  const copyCmdBtn = document.getElementById("pg-copy-cmd");
  const variantGrid = document.getElementById("variant-grid");

  function stageMarkup() {
    const t = THEMES[activeTheme] || THEMES["vscode-neon-tokyo"];
    const kw = (s) => `<span style="color:${t.kw};">${s}</span>`;
    const fn = (s) => `<span style="color:${t.fn};">${s}</span>`;
    const st = (s) => `<span style="color:${t.str};">${s}</span>`;
    const ac = (s) => `<span style="color:${t.accent};">${s}</span>`;
    const cur = `<span style="display:inline-block;width:2px;height:1.05em;background:#fff;vertical-align:text-bottom;margin-left:2px;"></span>`;

    if (activeVariant === "vscode-cinema") {
      return `
        <div style="font-size:12px;color:#94a3b8;">src / evaluasi.ts / ${ac("f evaluasi")}</div>
        <div style="font-size:13.5px;line-height:1.8;padding:14px 16px;border-radius:10px;background:${t.surface};border:1px solid #ffffff12;overflow-x:auto;">
          <div style="white-space:nowrap;"><span style="color:#64748b;margin-right:10px;">05</span>${kw("if")} (!${fn("ada")}(luka)) ${kw("return")} kamu.${ac("takApa")}(); <span style="font-size:11px;padding:2px 8px;border-radius:4px;background:#22c55e22;color:#86efac;white-space:nowrap;">✓ 0 errors</span></div>
          <div style="white-space:nowrap;"><span style="color:#64748b;margin-right:10px;">06</span>${kw("await")} ${fn("bilasMuka")}().${fn("gosokGigi")}().${fn("evaluasi")}();${cur}</div>
          <div style="white-space:nowrap;"><span style="color:#64748b;margin-right:10px;">07</span>tidur.${ac("sejenak")}(() => ${fn("temui")}(${st('"esok pagi"')}));</div>
        </div>
        <div style="font-size:12px;color:#94a3b8;">$ git commit -m "feat: evaluasi" · 133 BPM</div>`;
    }
    if (activeVariant === "git-diff-story") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;"><span>PR #42 · src/evaluasi.ts</span><span><span style="color:#4ade80;">+6</span> <span style="color:#f87171;">-6</span></span></div>
        <div style="font-size:13.5px;line-height:1.75;display:flex;flex-direction:column;gap:8px;">
          <div style="padding:8px 12px;background:#ef444422;border-left:3px solid #ef4444;color:#fca5a5;text-decoration:line-through;">- // sebelum: "bilas muka, gosok gigi, evaluasi"</div>
          <div style="padding:8px 12px;background:#22c55e22;border-left:3px solid #22c55e;">+ ${kw("await")} ${fn("bilasMuka")}().${fn("gosokGigi")}().${fn("evaluasi")}();${cur}</div>
        </div>
        <div style="font-size:12px;color:#94a3b8;">git diff HEAD~1..HEAD</div>`;
    }
    if (activeVariant === "terminal-cli-stream") {
      return `
        <div style="font-size:12px;color:${t.accent};">[tmux:0] evaluasi (zsh) · 133 BPM</div>
        <div style="font-size:14px;line-height:1.75;padding:16px;border-radius:10px;background:${t.surface};">
          <div style="opacity:0.55;">$ ${kw("let")} rasa = ${fn("biasaSaja")}();</div>
          <div><span style="color:${t.accent};">$</span> ${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>
        <div style="font-size:12px;color:${t.accent};">PLAY [===========>-------] 00:17/00:30 AMP [██████░░░░]</div>`;
    }
    if (activeVariant === "chat-compiler-split") {
      return `
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};font-size:13px;">${kw("await")} ${fn("bilasMuka")}().${fn("gosokGigi")}().${fn("evaluasi")}();${cur}</div>
        <div style="padding:22px 18px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="font-size:11px;color:${t.accent};margin-bottom:8px;">LIVE OUTPUT</div>
          <div style="font-family:var(--font-display);font-size:26px;font-weight:800;line-height:1.15;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
        </div>`;
    }
    if (activeVariant === "matrix-hacker-hud") {
      return `
        <div style="font-size:12px;color:${t.accent};display:flex;justify-content:space-between;"><span>SYS://HINDIA / EVALUASI</span><span>133 BPM · LOCKED</span></div>
        <div>
          <div style="font-size:13px;margin-bottom:8px;">&gt; ${kw("await")} ${fn("bilasMuka")}();${cur}</div>
          <div style="font-family:var(--font-display);font-size:28px;font-weight:800;text-transform:uppercase;line-height:1.08;">BILAS MUKA, GOSOK GIGI, <span style="color:${t.accent};">EVALUASI</span></div>
        </div>
        <div style="font-size:12px;color:#94a3b8;">ENERGY 67% · PULSE 82</div>`;
    }
    if (activeVariant === "notebook-markdown") {
      return `
        <div style="border-radius:10px;overflow:hidden;border:1px solid #ffffff16;background:${t.surface};">
          <div style="padding:11px 14px;background:#00000044;font-size:13px;">${ac("In [7]:")} ${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
          <div style="padding:20px 16px;">
            <div style="font-size:11px;color:${t.accent2};margin-bottom:6px;">Out [7] · 00:16</div>
            <div style="font-family:Georgia,serif;font-size:24px;line-height:1.25;">Bilas muka, gosok gigi, <em style="color:${t.accent};">evaluasi</em></div>
          </div>
        </div>`;
    }
    if (activeVariant === "api-postman-response") {
      return `
        <div style="display:flex;align-items:center;gap:8px;font-size:12px;padding:9px 12px;border-radius:8px;background:${t.surface};">
          <span style="padding:2px 7px;border-radius:4px;background:${t.accent};color:${t.bg};font-weight:700;">POST</span>
          <span>https://github.com/josskixg/lytune#evaluasi</span>
          <span style="margin-left:auto;color:#4ade80;">200 OK</span>
        </div>
        <pre style="font-size:13px;line-height:1.6;padding:14px 16px;border-radius:10px;background:${t.surface};margin:0;">{\n  "lyric": ${st('"Bilas muka, gosok gigi, evaluasi"')},\n  "code": ${st('"await bilasMuka().evaluasi();"')},\n  "bpm": 133\n}</pre>`;
    }
    if (activeVariant === "git-blame-timeline") {
      return `
        <div style="font-size:12px;color:${t.accent};">HEAD → main · evaluasi.git</div>
        <div style="border-left:3px solid ${t.accent};padding-left:14px;display:flex;flex-direction:column;gap:10px;">
          <div style="opacity:0.5;font-size:12px;">2f8d6b · Kamu tak apa</div>
          <div style="padding:14px 16px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}55;">
            <div style="font-size:11px;color:${t.accent2};">e71a90 · fix(hati) · 00:16</div>
            <div style="font-family:var(--font-display);font-size:18px;font-weight:700;margin:4px 0;">Bilas muka, gosok gigi, evaluasi</div>
            <div style="font-size:13px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
          </div>
        </div>`;
    }
    if (activeVariant === "ai-chat-prompt") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;color:#94a3b8;"><span>Lytune Code Agent</span><span style="color:${t.accent};">61 tok/s</span></div>
        <div style="align-self:flex-end;padding:8px 12px;border-radius:12px 12px 4px 12px;background:${t.accent}22;border:1px solid ${t.accent}44;font-size:12px;">// express "Bilas muka, gosok gigi, evaluasi"</div>
        <div style="padding:14px 16px;border-radius:10px;background:${t.surface};font-size:13px;line-height:1.65;">
          <div>${kw("await")} ${fn("bilasMuka")}().${fn("gosokGigi")}().${fn("evaluasi")}();${cur}</div>
          <div style="margin-top:8px;font-family:var(--font-display);font-size:17px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
        </div>`;
    }
    if (activeVariant === "vim-neovim-zen") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;color:#94a3b8;"><span> evaluasi.ts ●</span><span style="color:${t.accent};">133 BPM</span></div>
        <div style="padding:14px 16px;border-radius:10px;background:${t.surface};font-size:13px;line-height:1.7;">
          <div style="opacity:0.5;"><span style="margin-right:10px;">1</span>${kw("if")} (!${fn("ada")}(luka)) ${kw("return")} kamu.${ac("takApa")}();</div>
          <div style="border-left:2px solid ${t.accent};padding-left:8px;"><span style="color:${t.accent};margin-right:10px;">6</span>${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();<span style="display:inline-block;width:7px;height:1em;background:${t.accent};vertical-align:text-bottom;margin-left:2px;"></span></div>
        </div>
        <div style="display:flex;font-size:11px;border-radius:6px;overflow:hidden;background:${t.surface};">
          <span style="background:${t.accent};color:${t.bg};padding:4px 8px;font-weight:700;">INSERT</span>
          <span style="padding:4px 10px;">src/evaluasi.ts</span>
          <span style="margin-left:auto;padding:4px 10px;color:#94a3b8;">6:29 · 68%</span>
        </div>`;
    }
    if (activeVariant === "docker-ci-pipeline") {
      return `
        <div style="display:flex;justify-content:space-between;font-size:12px;"><span>deploy / evaluasi.yml</span><span style="color:${t.accent};">● RUNNING</span></div>
        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;font-size:11px;text-align:center;">
          <div style="padding:6px;border-radius:6px;background:${t.surface};color:#86efac;">✓ Checkout</div>
          <div style="padding:6px;border-radius:6px;background:${t.surface};color:#86efac;">✓ Analyze</div>
          <div style="padding:6px;border-radius:6px;background:${t.accent}22;border:1px solid ${t.accent};color:${t.accent};">● Compile</div>
          <div style="padding:6px;border-radius:6px;background:${t.surface};color:#94a3b8;">○ Deploy</div>
        </div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}55;font-size:13px;">
          <div style="font-family:var(--font-display);font-size:16px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="margin-top:4px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "sql-database-query") {
      return `
        <div style="padding:10px 14px;border-radius:8px;background:${t.surface};font-size:12px;">${kw("SELECT")} lyric, expression ${kw("FROM")} feelings ${kw("WHERE")} line = 6;${cur}</div>
        <div style="border-radius:10px;overflow:hidden;background:${t.surface};border:1px solid #ffffff14;font-size:12px;">
          <div style="display:flex;justify-content:space-between;padding:8px 12px;opacity:0.5;"><span>5 · Kamu tak apa</span><span>if (!ada(luka))...</span></div>
          <div style="display:flex;justify-content:space-between;padding:10px 12px;background:${t.accent}18;border:1px solid ${t.accent}44;font-weight:700;"><span>6 · Bilas muka, evaluasi</span><span style="color:${t.accent};">67%</span></div>
        </div>`;
    }
    if (activeVariant === "debugger-stacktrace") {
      return `
        <div style="display:flex;justify-content:space-between;font-size:12px;"><span style="color:#fca5a5;">⏸ PAUSED @ evaluasi.ts:6</span><span style="color:${t.accent};">133 BPM</span></div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};border:1px solid #ef444455;font-size:13px;">
          <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:#ef4444;margin-right:8px;"></span>${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:12px;">
          <div style="padding:10px;border-radius:8px;background:${t.surface};">lyric: ${st('"Bilas muka..."')}</div>
          <div style="padding:10px;border-radius:8px;background:${t.surface};color:${t.accent};">evaluasi() :6</div>
        </div>`;
    }
    if (activeVariant === "macos-spotlight-cmd") {
      return `
        <div style="border-radius:14px;overflow:hidden;background:${t.surface};border:1px solid #ffffff22;">
          <div style="padding:14px 16px;border-bottom:1px solid #ffffff12;font-family:var(--font-display);font-size:18px;font-weight:700;">
            <span style="color:${t.accent};margin-right:8px;">⌘</span>Bilas muka, <span style="color:${t.accent};">evaluasi</span>${cur}
          </div>
          <div style="padding:12px 16px;display:flex;justify-content:space-between;align-items:center;font-size:12px;background:${t.accent}1a;">
            <span>${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();</span>
            <span style="color:${t.accent};">↵ Run</span>
          </div>
        </div>`;
    }
    if (activeVariant === "bsod-kernel-panic") {
      return `
        <div style="display:flex;align-items:baseline;gap:12px;">
          <span style="font-family:var(--font-display);font-size:32px;font-weight:800;color:${t.accent};">:(</span>
          <span style="font-size:11px;color:${t.accent2};">STOP_CODE: EVALUASI_LINE_06</span>
        </div>
        <div style="font-family:var(--font-display);font-size:24px;font-weight:800;line-height:1.12;text-shadow:-2px 0 ${t.accent2}, 2px 0 ${t.accent};">BILAS MUKA, GOSOK GIGI, EVALUASI</div>
        <div style="padding:10px 12px;border-radius:8px;background:${t.surface};font-size:12px;">0x006F: ${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "slack-dev-thread") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;color:#94a3b8;"><span># evaluasi</span><span style="color:${t.accent};">● 3 online</span></div>
        <div style="padding:14px;border-radius:12px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="font-size:11px;color:#94a3b8;margin-bottom:4px;"><strong style="color:${t.text};">Hindia</strong> · 00:16</div>
          <div style="font-family:var(--font-display);font-size:17px;font-weight:700;margin-bottom:6px;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="padding:8px 10px;border-radius:6px;background:#00000044;font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>
        <div style="font-size:11px;color:#94a3b8;">Hindia is typing...</div>`;
    }
    if (activeVariant === "audio-oscilloscope-ide") {
      return `
        <div style="height:68px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;display:flex;align-items:center;justify-content:center;gap:4px;padding:0 16px;">
          ${[26, 44, 62, 38, 72, 54, 84, 48, 66, 40, 58, 32].map((h, i) => `<span style="width:6px;height:${h}%;border-radius:4px;background:${i % 2 === 0 ? t.accent : t.accent2};opacity:0.85;"></span>`).join("")}
        </div>
        <div style="font-family:var(--font-display);font-size:22px;font-weight:800;text-align:center;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
        <div style="padding:10px 12px;border-radius:8px;background:${t.surface};font-size:12px;"><span style="color:${t.accent};">λ</span> ${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "kanban-sprint-board") {
      return `
        <div style="padding:16px;border-radius:12px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:8px;"><span style="color:${t.accent};">LYT-06 · ● In Progress</span><span style="color:${t.accent2};">P0 Peak</span></div>
          <div style="font-family:var(--font-display);font-size:20px;font-weight:700;margin-bottom:8px;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
          <div style="padding:8px 10px;border-radius:6px;background:#00000044;font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;font-size:11px;">
          <div style="padding:8px;border-radius:8px;background:${t.surface};opacity:0.6;">DONE (5)</div>
          <div style="padding:8px;border-radius:8px;background:${t.surface};border:1px solid ${t.accent};color:${t.accent};">ACTIVE</div>
          <div style="padding:8px;border-radius:8px;background:${t.surface};opacity:0.6;">QUEUE</div>
        </div>`;
    }
    if (activeVariant === "retro-bios-boot") {
      return `
        <div style="border:2px double ${t.accent};padding:12px 14px;background:${t.surface};font-size:12px;display:flex;flex-direction:column;gap:8px;">
          <div style="background:${t.accent};color:${t.bg};padding:4px 8px;font-weight:700;display:flex;justify-content:space-between;"><span>LYTUNE AWARD BIOS v4.20</span><span>133MHz</span></div>
          <div style="opacity:0.55;">[ OK ] Kamu tak apa</div>
          <div><span style="color:${t.accent};">[LOAD]</span> Bilas muka, gosok gigi, evaluasi</div>
          <div style="color:#94a3b8;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();<span style="display:inline-block;width:8px;height:1em;background:${t.accent};vertical-align:text-bottom;margin-left:3px;"></span></div>
        </div>`;
    }
    if (activeVariant === "chrome-devtools-network") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;color:#94a3b8;"><span>Network · Fetch/XHR</span><span style="color:#4ade80;">200 OK · 42ms</span></div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};display:flex;flex-direction:column;gap:6px;font-size:12px;">
          <div style="display:flex;justify-content:space-between;"><span>POST /lyric/6</span><span style="display:inline-block;width:90px;height:8px;border-radius:999px;background:${t.accent};"></span></div>
        </div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="font-family:var(--font-display);font-size:18px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:12px;margin-top:6px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "kubernetes-pod-monitor") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;"><span>ctx: evaluasi-prod</span><span style="color:#4ade80;">Running 1/1</span></div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;font-size:12px;">
          <div style="color:${t.accent};margin-bottom:6px;">$ kubectl logs -f deploy/lyric-sync</div>
          <div style="font-family:var(--font-display);font-size:18px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="margin-top:6px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "figma-design-inspect") {
      return `
        <div style="padding:20px 18px;border:2px solid ${t.accent};background:${t.surface};position:relative;">
          <div style="font-size:10px;color:${t.accent};margin-bottom:6px;">Frame 6 · 832 × 364</div>
          <div style="font-family:var(--font-display);font-size:22px;font-weight:800;">Bilas muka, <span style="color:${t.accent};">evaluasi</span></div>
        </div>
        <div style="padding:10px 14px;border-radius:8px;background:${t.surface};font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "regex-live-matcher") {
      return `
        <div style="padding:10px 14px;border-radius:8px;background:${t.surface};color:${t.accent};font-size:12px;">/(?&lt;lyric&gt;evaluasi|\\w+)/gi · 5 matches</div>
        <div style="padding:14px;border-radius:10px;background:${t.surface};font-family:var(--font-display);font-size:19px;font-weight:700;display:flex;flex-wrap:wrap;gap:6px;">
          <span style="padding:4px 8px;border-radius:6px;border:1px solid ${t.accent};background:${t.accent}22;">Bilas</span>
          <span style="padding:4px 8px;border-radius:6px;border:1px solid ${t.accent};background:${t.accent}22;">muka,</span>
          <span style="padding:4px 8px;border-radius:6px;border:1px solid ${t.accent};background:${t.accent}22;">evaluasi</span>
        </div>`;
    }
    if (activeVariant === "htop-system-monitor") {
      return `
        <div style="padding:10px 14px;border-radius:8px;background:${t.surface};font-size:12px;color:${t.accent};">CPU0 [||||||||||||  74%] · BEAT [||||||||||  68%]</div>
        <div style="padding:14px;border-radius:10px;background:${t.surface};font-family:var(--font-display);font-size:20px;font-weight:800;text-align:center;">Bilas muka, gosok gigi, evaluasi</div>
        <div style="padding:10px 14px;border-radius:8px;background:${t.surface};font-size:12px;">1006 lytune 74.2 ${kw("await")} ${fn("bilasMuka")}();${cur}</div>`;
    }
    if (activeVariant === "github-contrib-heatmap") {
      return `
        <div style="display:grid;grid-template-columns:repeat(12,1fr);gap:4px;padding:12px;border-radius:10px;background:${t.surface};">
          ${Array.from({ length: 36 }, (_, i) => `<span style="aspect-ratio:1;border-radius:3px;background:${i === 21 ? t.accent : `${t.accent}${["22", "44", "66", "99"][i % 4]}`};"></span>`).join("")}
        </div>
        <div style="padding:14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="font-family:var(--font-display);font-size:18px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:12px;margin-top:6px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "markdown-docs-preview") {
      return `
        <div style="padding:10px 14px;border-radius:8px;background:${t.surface};font-size:12px;">## Bilas muka, gosok gigi, evaluasi</div>
        <div style="padding:16px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="font-family:Georgia,serif;font-size:22px;">Bilas muka, gosok gigi, <em style="color:${t.accent};">evaluasi</em></div>
          <div style="font-size:12px;margin-top:8px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "apple-music-code-stage") {
      return `
        <div style="display:flex;flex-direction:column;gap:8px;padding:8px 0;">
          <div style="opacity:0.3;font-size:14px;">Kamu tak apa</div>
          <div style="font-family:var(--font-display);font-size:24px;font-weight:800;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
          <div style="opacity:0.3;font-size:14px;">Tidur sejenak menemui esok pagi</div>
        </div>
        <div style="padding:10px 14px;border-radius:10px;background:${t.surface};font-size:12px;text-align:center;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "hex-memory-dumper") {
      return `
        <div style="font-family:var(--font-display);font-size:20px;font-weight:800;text-transform:uppercase;text-shadow:-2px 0 ${t.accent2}, 2px 0 ${t.accent};">BILAS MUKA, GOSOK GIGI, EVALUASI</div>
        <div style="padding:12px 14px;border-radius:8px;background:${t.surface};font-size:12px;line-height:1.6;">
          <div><span style="color:${t.accent2};">0x04c0</span> 42 69 6c 61 73 20 6d 75  <span style="color:${t.accent};">Bilas mu</span></div>
          <div><span style="color:${t.accent2};">0x04c8</span> 6b 61 2c 20 65 76 61 6c  <span style="color:${t.accent};">ka, eval</span></div>
        </div>`;
    }
    if (activeVariant === "circuit-pcb-trace") {
      return `
        <div style="padding:18px;border-radius:14px;background:${t.surface};border:2px solid ${t.accent};text-align:center;">
          <div style="font-size:11px;color:${t.accent};margin-bottom:6px;">IC-06 · 133MHz PCB TRACE</div>
          <div style="font-family:var(--font-display);font-size:20px;font-weight:800;margin-bottom:8px;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "npm-package-installer") {
      return `
        <div style="font-size:12px;color:${t.accent};">$ npm install @lytune/evaluasi</div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};font-size:12px;line-height:1.6;">
          <div style="opacity:0.55;">├── @lytune/kamu-tak-apa@1.5.0</div>
          <div style="color:${t.accent};font-weight:700;">└── @lytune/bilas-muka-evaluasi@1.6.0</div>
        </div>
        <div style="font-size:12px;color:#86efac;">added 6 packages in 180ms</div>`;
    }
    if (activeVariant === "websocket-packet-sniffer") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;"><span>https://github.com/josskixg/lytune#evaluasi</span><span style="color:#4ade80;">101 LIVE</span></div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;font-size:12px;">
          <div style="color:${t.accent};margin-bottom:4px;">▲ OUT · FRAME #6</div>
          <div style="font-family:var(--font-display);font-size:18px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="margin-top:6px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "swagger-openapi-spec") {
      return `
        <div style="padding:10px 14px;border-radius:8px;background:${t.surface};font-size:12px;">query { lyric(line: 6) { text code } }${cur}</div>
        <div style="padding:14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="font-size:11px;color:#4ade80;margin-bottom:6px;">200 OK · data.lyric</div>
          <div style="font-family:var(--font-display);font-size:19px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
        </div>`;
    }
    if (activeVariant === "cassette-tape-deck") {
      return `
        <div style="padding:14px;border-radius:12px;background:${t.surface};border:2px solid ${t.accent}66;text-align:center;">
          <div style="font-size:11px;color:${t.accent};margin-bottom:8px;">SIDE A · HINDIA — EVALUASI</div>
          <div style="font-family:var(--font-display);font-size:20px;font-weight:800;margin-bottom:8px;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "shader-audio-orb") {
      return `
        <div style="text-align:center;display:flex;flex-direction:column;align-items:center;gap:10px;">
          <div style="width:68px;height:68px;border-radius:50%;border:2px solid ${t.accent};box-shadow:0 0 24px ${t.accent}55;"></div>
          <div style="font-family:var(--font-display);font-size:21px;font-weight:800;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
          <div style="padding:8px 12px;border-radius:8px;background:${t.surface};font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "redis-cache-monitor") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;"><span>redis://127.0.0.1:6379</span><span style="color:#4ade80;">HIT 99.4%</span></div>
        <div style="padding:14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="font-size:11px;color:${t.accent};margin-bottom:4px;">ACTIVE KEY • TTL 12s</div>
          <div style="font-family:var(--font-display);font-size:19px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:12px;margin-top:6px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "terraform-plan-diff") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;"><span>terraform plan</span><span style="color:${t.accent};">+6 to add</span></div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;font-size:12px;">
          <span style="color:#4ade80;font-weight:700;">+</span> resource "lytune_lyric" "line_6" { text = ${st('"Bilas muka..."')} }${cur}
        </div>`;
    }
    if (activeVariant === "blender-node-graph") {
      return `
        <div style="display:flex;flex-direction:column;gap:8px;font-size:12px;">
          <div style="padding:10px 14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent};">LYRIC SHADER · <strong style="font-family:var(--font-display);">Bilas muka, evaluasi</strong></div>
          <div style="padding:10px 14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent2}66;">CODE OUT · ${kw("await")} ${fn("bilasMuka")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "ascii-donut-terminal") {
      return `
        <pre style="margin:0;font-size:10px;line-height:1.1;color:${t.accent};text-align:center;">   .,-~:=!*#$@#*=:~-.\n  :!*#$@@@@@@@@@@$#*!:\n   '-~:;=!*#$#*=:~-'</pre>
        <div style="font-family:var(--font-display);font-size:19px;font-weight:800;text-align:center;">Bilas muka, gosok gigi, evaluasi</div>
        <div style="padding:10px 12px;border-radius:8px;background:${t.surface};font-size:12px;text-align:center;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "polaroid-exif-frame") {
      return `
        <div style="padding:18px;border-radius:12px;background:${t.surface};border:1px solid ${t.accent}44;text-align:center;">
          <div style="padding:18px 12px;border-radius:8px;background:${t.bg};font-family:var(--font-display);font-size:20px;margin-bottom:8px;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:11px;color:#94a3b8;margin-bottom:6px;">EXP 06/08 · 35mm f/1.4 · 133 BPM</div>
          <div style="font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "drum-machine-sequencer") {
      return `
        <div style="font-family:var(--font-display);font-size:18px;font-weight:800;text-align:center;">Bilas muka, gosok gigi, evaluasi</div>
        <div style="display:grid;grid-template-columns:repeat(8,1fr);gap:5px;padding:12px;border-radius:10px;background:${t.surface};">
          ${Array.from({ length: 16 }, (_, i) => `<span style="height:14px;border-radius:4px;background:${i === 5 ? t.accent2 : i % 4 === 0 ? t.accent : "#ffffff18"};"></span>`).join("")}
        </div>
        <div style="font-size:12px;text-align:center;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "stock-ticker-bloomberg") {
      return `
        <div style="font-size:12px;display:flex;justify-content:space-between;"><span>$LYTN · EVALUASI</span><span style="color:#4ade80;">▲ +9.42%</span></div>
        <div style="font-family:var(--font-display);font-size:20px;font-weight:800;">Bilas muka, gosok gigi, evaluasi</div>
        <div style="padding:10px 12px;border-radius:8px;background:${t.surface};font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "macos-notification-stack") {
      return `
        <div style="text-align:center;font-family:var(--font-display);font-size:28px;font-weight:800;">00:18</div>
        <div style="padding:14px;border-radius:14px;background:${t.surface};border:1px solid ${t.accent}55;">
          <div style="font-size:10px;color:${t.accent};margin-bottom:4px;">LYTUNE · NOW</div>
          <div style="font-family:var(--font-display);font-size:17px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:12px;margin-top:6px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "github-pr-checks") {
      return `
        <div style="padding:14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;">
          <div style="font-family:var(--font-display);font-size:18px;font-weight:700;margin-bottom:8px;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:12px;color:#86efac;">✓ whisper-vocal-sync · ✓ beat-grid-alignment</div>
        </div>
        <div style="padding:10px 12px;border-radius:8px;background:#22c55e22;color:#86efac;font-size:12px;text-align:center;">All checks passed • Ready to merge</div>`;
    }
    if (activeVariant === "gameboy-pixel-hud") {
      return `
        <div style="border:3px double ${t.text};padding:14px;background:${t.surface};">
          <div style="font-size:11px;color:${t.accent};margin-bottom:6px;">HINDIA · LV.6 · HP [████████░░]</div>
          <div style="font-family:var(--font-display);font-size:18px;font-weight:800;">Bilas muka, gosok gigi, evaluasi</div>
          <div style="font-size:12px;margin-top:8px;">[EQUIP] ${kw("await")} ${fn("bilasMuka")}();${cur}</div>
        </div>`;
    }
    if (activeVariant === "ssh-server-motd") {
      return `
        <div style="font-size:12px;color:${t.accent};">ssh dev@lytune.local · load: 1.42 · 133 BPM</div>
        <div style="padding:14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}44;font-family:var(--font-display);font-size:20px;">"Bilas muka, gosok gigi, evaluasi"</div>
        <div style="font-size:12px;">$ ${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "piano-roll-midi") {
      return `
        <div style="height:56px;border-radius:8px;background:${t.surface};border:1px solid ${t.accent}44;display:flex;align-items:center;gap:8px;padding:0 12px;">
          <span style="width:42px;height:10px;background:${t.accent2};"></span>
          <span style="width:58px;height:10px;background:${t.accent};margin-top:16px;"></span>
          <span style="width:46px;height:10px;background:${t.accent2};margin-top:-14px;"></span>
        </div>
        <div style="font-family:var(--font-display);font-size:20px;font-weight:800;text-align:center;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
        <div style="font-size:12px;text-align:center;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    if (activeVariant === "qr-matrix-badge") {
      return `
        <div style="padding:14px;border-radius:12px;background:${t.surface};border:1px solid ${t.accent}44;text-align:center;">
          <div style="display:inline-grid;grid-template-columns:repeat(5,8px);gap:3px;padding:8px;background:${t.bg};border-radius:6px;margin-bottom:8px;">
            ${Array.from({ length: 25 }, (_, i) => `<span style="width:8px;height:8px;background:${i % 2 === 0 ? t.accent : t.accent2};opacity:${i % 3 === 0 ? 1 : 0.25};"></span>`).join("")}
          </div>
          <div style="font-family:var(--font-display);font-size:18px;font-weight:800;">Bilas muka, gosok gigi, evaluasi</div>
        </div>`;
    }
    if (activeVariant === "browser-console-repl") {
      return `
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};font-size:12px;line-height:1.7;">
          <div>&gt; ${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
          <div style="color:${t.accent};font-family:var(--font-display);font-size:16px;font-weight:700;">← "Bilas muka, gosok gigi, evaluasi"</div>
        </div>`;
    }
    if (activeVariant === "zen-typewriter-minimal") {
      return `
        <div style="font-size:11px;color:#94a3b8;letter-spacing:0.06em;">00:18 · EVALUASI — HINDIA</div>
        <div style="font-family:var(--font-display);font-size:24px;line-height:1.18;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
        <div style="font-size:12px;color:#94a3b8;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>`;
    }
    return `
      <div style="text-align:center;">
        <div style="font-family:var(--font-display);font-size:16px;font-weight:700;">Evaluasi · Hindia</div>
        <div style="margin:14px 0;padding:18px;border-radius:14px;background:${t.surface};font-family:var(--font-display);font-size:22px;font-weight:800;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
        <div style="padding:9px 12px;border-radius:8px;background:#00000055;border:1px solid ${t.accent}44;font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
      </div>`;
  }

  function renderStage(animate) {
    const t = THEMES[activeTheme] || THEMES["vscode-neon-tokyo"];
    const apply = () => {
      stage.style.background = t.bg;
      stage.style.color = t.text;
      stage.innerHTML = stageMarkup();
      titleLabel.textContent = `${activeVariant} / ${activeTheme}`;
      cmdEl.textContent = `python scripts/render_html_to_mp4.py --variant ${activeVariant} --theme ${activeTheme} --max-duration 30`;
      document.querySelectorAll(".variant-tile").forEach((el) => {
        el.classList.toggle("active", el.dataset.variant === activeVariant);
      });
    };

    if (!animate) {
      apply();
      return;
    }
    stage.classList.add("is-switching");
    setTimeout(() => {
      apply();
      stage.classList.remove("is-switching");
    }, 110);
  }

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

  variantGrid.addEventListener("click", (e) => {
    const card = e.target.closest(".variant-tile");
    if (!card) return;
    activeVariant = card.dataset.variant;
    selectVariant.value = activeVariant;
    renderStage(true);
    document.getElementById("playground").scrollIntoView({ behavior: "smooth", block: "center" });
  });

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

  const swatchFrag = document.createDocumentFragment();
  Object.entries(THEMES).forEach(([id, t]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "swatch-dot" + (id === activeTheme ? " active" : "");
    btn.dataset.theme = id;
    btn.title = id;
    btn.setAttribute("aria-label", `Theme ${id}`);
    btn.style.background = `linear-gradient(135deg, ${t.accent} 50%, ${t.accent2} 50%)`;
    swatchFrag.appendChild(btn);
  });
  swatchBar.appendChild(swatchFrag);

  swatchBar.addEventListener("click", (e) => {
    const btn = e.target.closest(".swatch-dot");
    if (!btn) return;
    activeTheme = btn.dataset.theme;
    swatchBar.querySelectorAll(".swatch-dot").forEach((d) => d.classList.remove("active"));
    btn.classList.add("active");
    renderStage(true);
  });

  selectVariant.addEventListener("change", () => {
    activeVariant = selectVariant.value;
    renderStage(true);
  });

  copyCmdBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(cmdEl.textContent);
      copyCmdBtn.textContent = "Copied";
      setTimeout(() => (copyCmdBtn.textContent = "Copy"), 1400);
    } catch (_) {}
  });

  const snippets = {
    colab: `# 1. Open Google Colab (T4 GPU recommended):\nhttps://colab.research.google.com/github/josskixg/lytune/blob/main/lytune_colab.ipynb\n\n# 2. Run Step 1 to clone https://github.com/josskixg/lytune.git automatically\n# 3. Pick your song or upload an MP3, choose clip duration, variant, and theme, then render MP4`,
    skill: `# Install globally as an Agent Skill\ngit clone https://github.com/josskixg/lytune.git ~/.agents/skills/lyric-code-studio\n\n# Or install inside a single project\ngit clone https://github.com/josskixg/lytune.git .agents/skills/lyric-code-studio`,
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

  // Smooth scroll-reveal observer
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
  renderStage(false);
})();
