(function () {
  const VARIANTS = [
    { id: "vscode-cinema", name: "VS Code Cinema", desc: "3D macro gimbal camera tracking cursor, inline error/ok pills, & git push terminal outro." },
    { id: "git-diff-story", name: "Git Diff Story", desc: "Pull Request diff contrasting red removed feelings against green added realizations." },
    { id: "terminal-cli-stream", name: "Terminal CLI Stream", desc: "Live zsh/tmux terminal output with ASCII progress bar & amplitude meter." },
    { id: "chat-compiler-split", name: "Split Code + Live Output", desc: "Dual-pane vertical IDE on top paired with bold kinetic typography below." },
    { id: "matrix-hacker-hud", name: "Matrix CRT HUD", desc: "CRT phosphor scanlines, code rain, beat radar rings, & chromatic glitch headlines." },
    { id: "notebook-markdown", name: "Notebook Cells", desc: "Jupyter In[n] code cells alternating with warm editorial serif Out[n] cards." },
    { id: "api-postman-response", name: "API JSON Inspector", desc: "REST API POST /api/v1/... 200 OK response streaming structured lyric JSON." },
    { id: "git-blame-timeline", name: "Git Commit Timeline", desc: "Vertical glowing Git branch graph (HEAD -> main) with timestamped commit nodes." },
    { id: "ai-chat-prompt", name: "AI Code Agent Stream", desc: "Assistant thread with prompt bubble, live token/s indicator, & streaming syntax block." },
    { id: "spotify-code-card", name: "Liquid Glass + Code Pill", desc: "Frosted glass player card with rotating BPM vinyl ring & floating code line." },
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

  function renderStage() {
    const t = THEMES[activeTheme] || THEMES["vscode-neon-tokyo"];
    stage.style.background = t.bg;
    stage.style.color = t.text;
    titleLabel.textContent = `${activeVariant} • ${activeTheme}`;
    cmdEl.textContent = `python scripts/render_html_to_mp4.py --variant ${activeVariant} --theme ${activeTheme} --max-duration 30`;

    const kw = (s) => `<span style="color:${t.kw};">${s}</span>`;
    const fn = (s) => `<span style="color:${t.fn};">${s}</span>`;
    const st = (s) => `<span style="color:${t.str};">${s}</span>`;
    const ac = (s) => `<span style="color:${t.accent};">${s}</span>`;
    const cur = `<span style="display:inline-block;width:2px;height:1.05em;background:#fff;vertical-align:text-bottom;margin-left:2px;"></span>`;

    if (activeVariant === "vscode-cinema") {
      stage.innerHTML = `
        <div style="font-size:12px;color:#94a3b8;">src › evaluasi.ts › ${ac("ƒ evaluasi")}</div>
        <div style="font-size:13.5px;line-height:1.75;padding:12px 14px;border-radius:10px;background:${t.surface};border:1px solid #ffffff14;overflow-x:auto;">
          <div style="white-space:nowrap;"><span style="color:#64748b;margin-right:10px;">05</span>${kw("if")} (!${fn("ada")}(luka)) ${kw("return")} kamu.${ac("takApa")}(); <span style="font-size:11px;padding:2px 8px;border-radius:4px;background:#22c55e22;color:#86efac;white-space:nowrap;">✓ 0 errors</span></div>
          <div><span style="color:#64748b;margin-right:10px;">06</span>${kw("await")} ${fn("bilasMuka")}().${fn("gosokGigi")}().${fn("evaluasi")}();${cur}</div>
          <div><span style="color:#64748b;margin-right:10px;">07</span>tidur.${ac("sejenak")}(() => ${fn("temui")}(${st('"esok pagi"')}));</div>
        </div>
        <div style="font-size:12px;color:#94a3b8;">$ git commit -m "feat: evaluasi" • 133 BPM</div>`;
    } else if (activeVariant === "git-diff-story") {
      stage.innerHTML = `
        <div style="font-size:12px;display:flex;justify-content:space-between;"><span>PR #42 • src/evaluasi.ts</span><span><span style="color:#4ade80;">+6</span> <span style="color:#f87171;">-6</span></span></div>
        <div style="font-size:14px;line-height:1.75;display:flex;flex-direction:column;gap:6px;">
          <div style="padding:6px 10px;background:#ef444422;border-left:3px solid #ef4444;color:#fca5a5;text-decoration:line-through;">- // sebelum: "bilas muka, gosok gigi, evaluasi"</div>
          <div style="padding:6px 10px;background:#22c55e22;border-left:3px solid #22c55e;">+ ${kw("await")} ${fn("bilasMuka")}().${fn("gosokGigi")}().${fn("evaluasi")}();${cur}</div>
        </div>
        <div style="font-size:12px;color:#94a3b8;">git diff HEAD~1..HEAD</div>`;
    } else if (activeVariant === "terminal-cli-stream") {
      stage.innerHTML = `
        <div style="font-size:12px;color:${t.accent};">[tmux:0] evaluasi — zsh • 133 BPM</div>
        <div style="font-size:14px;line-height:1.7;padding:14px;border-radius:10px;background:${t.surface};">
          <div style="opacity:0.55;">$ ${kw("let")} rasa = ${fn("biasaSaja")}();</div>
          <div><span style="color:${t.accent};">$</span> ${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>
        <div style="font-size:12px;color:${t.accent};">PLAY [===========>-------] 00:17/00:30 AMP [██████░░░░]</div>`;
    } else if (activeVariant === "chat-compiler-split") {
      stage.innerHTML = `
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};font-size:13px;">${kw("await")} ${fn("bilasMuka")}().${fn("gosokGigi")}().${fn("evaluasi")}();${cur}</div>
        <div style="padding:20px 16px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}55;">
          <div style="font-size:11px;color:${t.accent};margin-bottom:8px;">● LIVE OUTPUT</div>
          <div style="font-family:var(--font-display);font-size:26px;font-weight:800;line-height:1.15;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
        </div>`;
    } else if (activeVariant === "matrix-hacker-hud") {
      stage.innerHTML = `
        <div style="font-size:12px;color:${t.accent};display:flex;justify-content:space-between;"><span>SYS://HINDIA — EVALUASI</span><span>133 BPM • LOCKED</span></div>
        <div>
          <div style="font-size:13px;margin-bottom:8px;">&gt; ${kw("await")} ${fn("bilasMuka")}();${cur}</div>
          <div style="font-family:var(--font-display);font-size:28px;font-weight:800;text-transform:uppercase;line-height:1.08;">BILAS MUKA, GOSOK GIGI, <span style="color:${t.accent};">EVALUASI</span></div>
        </div>
        <div style="font-size:12px;color:#94a3b8;">ENERGY 67% • PULSE 82</div>`;
    } else if (activeVariant === "notebook-markdown") {
      stage.innerHTML = `
        <div style="border-radius:10px;overflow:hidden;border:1px solid #ffffff1a;background:${t.surface};">
          <div style="padding:10px 14px;background:#00000044;font-size:13px;">${ac("In [7]:")} ${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
          <div style="padding:18px 14px;">
            <div style="font-size:11px;color:${t.accent2};margin-bottom:6px;">Out [7] • 00:16</div>
            <div style="font-family:Georgia,serif;font-size:24px;line-height:1.25;">Bilas muka, gosok gigi, <em style="color:${t.accent};">evaluasi</em></div>
          </div>
        </div>`;
    } else if (activeVariant === "api-postman-response") {
      stage.innerHTML = `
        <div style="display:flex;align-items:center;gap:8px;font-size:12px;padding:8px 12px;border-radius:8px;background:${t.surface};">
          <span style="padding:2px 7px;border-radius:4px;background:${t.accent};color:${t.bg};font-weight:800;">POST</span>
          <span>https://api.lytune.dev/v1/evaluasi</span>
          <span style="margin-left:auto;color:#4ade80;">200 OK</span>
        </div>
        <pre style="font-size:13px;line-height:1.55;padding:12px 14px;border-radius:10px;background:${t.surface};margin:0;">{\n  "lyric": ${st('"Bilas muka, gosok gigi, evaluasi"')},\n  "code": ${st('"await bilasMuka().evaluasi();"')},\n  "bpm": 133\n}</pre>`;
    } else if (activeVariant === "git-blame-timeline") {
      stage.innerHTML = `
        <div style="font-size:12px;color:${t.accent};">HEAD → main • evaluasi.git</div>
        <div style="border-left:3px solid ${t.accent};padding-left:14px;display:flex;flex-direction:column;gap:10px;">
          <div style="opacity:0.5;font-size:12px;">2f8d6b • Kamu tak apa</div>
          <div style="padding:12px 14px;border-radius:10px;background:${t.surface};border:1px solid ${t.accent}66;">
            <div style="font-size:11px;color:${t.accent2};">e71a90 • fix(hati) • 00:16</div>
            <div style="font-family:var(--font-display);font-size:18px;font-weight:700;margin:4px 0;">Bilas muka, gosok gigi, evaluasi</div>
            <div style="font-size:13px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
          </div>
        </div>`;
    } else if (activeVariant === "ai-chat-prompt") {
      stage.innerHTML = `
        <div style="font-size:12px;display:flex;justify-content:space-between;color:#94a3b8;"><span>◆ Lytune Code Agent</span><span style="color:${t.accent};">● 61 tok/s</span></div>
        <div style="align-self:flex-end;padding:8px 12px;border-radius:12px 12px 4px 12px;background:${t.accent}24;border:1px solid ${t.accent}55;font-size:12px;">// express "Bilas muka, gosok gigi, evaluasi"</div>
        <div style="padding:12px 14px;border-radius:10px;background:${t.surface};font-size:13px;line-height:1.6;">
          <div>${kw("await")} ${fn("bilasMuka")}().${fn("gosokGigi")}().${fn("evaluasi")}();${cur}</div>
          <div style="margin-top:8px;font-family:var(--font-display);font-size:17px;font-weight:700;">Bilas muka, gosok gigi, evaluasi</div>
        </div>`;
    } else {
      stage.innerHTML = `
        <div style="text-align:center;">
          <div style="font-family:var(--font-display);font-size:16px;font-weight:700;">Evaluasi — Hindia</div>
          <div style="margin:14px 0;padding:18px;border-radius:14px;background:${t.surface};font-family:var(--font-display);font-size:22px;font-weight:800;">Bilas muka, gosok gigi, <span style="color:${t.accent};">evaluasi</span></div>
          <div style="padding:8px 12px;border-radius:8px;background:#00000055;border:1px solid ${t.accent}44;font-size:12px;">${kw("await")} ${fn("bilasMuka")}().${fn("evaluasi")}();${cur}</div>
        </div>`;
    }

    document.querySelectorAll(".variant-tile").forEach((el) => {
      el.classList.toggle("active", el.dataset.variant === activeVariant);
    });
  }

  // Populate variant selector + cards
  VARIANTS.forEach((v, idx) => {
    const opt = document.createElement("option");
    opt.value = v.id;
    opt.textContent = `${String(idx + 1).padStart(2, "0")}. ${v.name} (${v.id})`;
    selectVariant.appendChild(opt);

    const card = document.createElement("button");
    card.type = "button";
    card.className = "variant-tile";
    card.dataset.variant = v.id;
    card.innerHTML = `<span class="variant-id">${String(idx + 1).padStart(2, "0")} • ${v.id}</span><h3>${v.name}</h3><p>${v.desc}</p>`;
    card.addEventListener("click", () => {
      activeVariant = v.id;
      selectVariant.value = v.id;
      renderStage();
      document.getElementById("playground").scrollIntoView({ behavior: "smooth", block: "center" });
    });
    variantGrid.appendChild(card);
  });

  // Populate theme swatches
  Object.entries(THEMES).forEach(([id, t]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "swatch-dot" + (id === activeTheme ? " active" : "");
    btn.title = id;
    btn.setAttribute("aria-label", `Theme ${id}`);
    btn.style.background = `linear-gradient(135deg, ${t.accent} 50%, ${t.accent2} 50%)`;
    btn.addEventListener("click", () => {
      activeTheme = id;
      document.querySelectorAll(".swatch-dot").forEach((d) => d.classList.remove("active"));
      btn.classList.add("active");
      renderStage();
    });
    swatchBar.appendChild(btn);
  });

  selectVariant.addEventListener("change", () => {
    activeVariant = selectVariant.value;
    renderStage();
  });

  copyCmdBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(cmdEl.textContent);
      copyCmdBtn.textContent = "Copied!";
      setTimeout(() => (copyCmdBtn.textContent = "Copy"), 1400);
    } catch (_) {}
  });

  // Quickstart tabs
  const snippets = {
    colab: `# 1. Buka Google Colab (T4 GPU disarankan):\nhttps://colab.research.google.com/github/josskixg/lytune/blob/main/lytune_colab.ipynb\n\n# 2. Jalankan Cell 1 — otomatis clone repo https://github.com/josskixg/lytune.git\n# 3. Pilih lagu / upload MP3, pilih 10 Varian × 12 Tema, lalu klik Render MP4!`,
    skill: `# Pasang sebagai Agent Skill (Antigravity / Claude Code / Opencode)\ngit clone https://github.com/josskixg/lytune.git ~/.agents/skills/lyric-code-studio\n\n# Atau khusus satu proyek:\ngit clone https://github.com/josskixg/lytune.git .agents/skills/lyric-code-studio`,
    cli: `# Install dependencies\npip install numpy jsonschema playwright faster-whisper yt-dlp\nplaywright install chromium\n\n# Pipeline 30 detik (auto-search + Whisper sync + render)\npython scripts/acquire_audio.py --query "Hindia - Evaluasi" --out ./work/media\npython scripts/parse_lrc.py --lrc ./work/media/lyrics.lrc --out ./work/lyrics_tokens.json\npython scripts/analyze_audio.py --audio ./work/media/audio.mp3 --lyrics ./work/lyrics_tokens.json --title "Evaluasi" --artist "Hindia" --clip-duration 30 --out ./work/song_manifest.json\npython scripts/sync_lyrics.py ./work/song_manifest.json --whisper-align --audio ./work/media/audio.mp3 --repace --audit\npython scripts/render_variants.py --studio-dir ./work/studio --manifest ./work/studio/song_manifest.json --audio ./work/media/audio.mp3 --out-dir ./work/variants_30s --fps 30 --max-duration 30`,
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
      copyTabBtn.textContent = "Copied!";
      setTimeout(() => (copyTabBtn.textContent = "Copy"), 1400);
    } catch (_) {}
  });

  tabPre.textContent = snippets.colab;
  renderStage();
})();
