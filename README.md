<div align="center">

<img src="./docs/brand/lytune-mark.svg" alt="Lytune Logo" width="88" height="88" />

# Lytune: Code-Lyric Motion Video Studio

**Skill dan pipeline pembuat video musik/lirik berbasis kodingan yang sinkron dengan vokal & beat, bisa jalan lokal maupun di Google Colab (GPU T4).**

[![Live Site](https://img.shields.io/badge/GitHub%20Pages-Live%20Playground-38bdf8?style=flat-square&logo=github)](https://josskixg.github.io/lytune/)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/josskixg/lytune/blob/main/lytune_colab.ipynb)
![Variants](https://img.shields.io/badge/Visual%20Variants-110-38bdf8?style=flat-square)
![Themes](https://img.shields.io/badge/Color%20Themes-40-f472b6?style=flat-square)
![Combos](https://img.shields.io/badge/Combinations-4400-4ade80?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-94a3b8?style=flat-square)

</div>

---

![Lytune 110 Visual Variants Showcase](./docs/variants_showcase.png)

---

## Kenapa Lytune?

- **Dual Input Mode + Photo Mode**: Masukkan file audio lokal (`.mp3`, `.m4a`, `.wav`, `.flac`) **atau** cukup beri judul lagu & artis — plus opsional **Foto / Cover Art (`--photo`)** (otomatis ekstrak cover MP3 atau fallback aura gradasi) untuk format Spotify Wrapped, iOS Lockscreen, Vogue Cover, Photocard, Polaroid, Digicam, & Vinyl.
- **110 Varian Layout × 40 Tema Warna × 8 Camera/Frame FX (`4,400` kombinasi dasar)**: Dari **VS Code Cinema 3D Macro**, **Macro Cursor-Follow Zoom Type**, **Google Search Zoom**, **Wrapped Top-Song Photo**, **iOS 18 Lockscreen**, **Vogue Magazine Cover**, **K-Pop Holographic Photocard**, **Y2K Digicam**, hingga **VisionOS Spatial Glass**.
- **Engine & Pipeline Teroptimasi**:
  - **CDP Fast Frame Capture**: `render_html_to_mp4.py` memakai Chromium `Page.captureScreenshot` via CDP (`--preset fast`, `--crf 18`, `--jpeg-quality 92`) langsung ke FFmpeg `image2pipe`, plus opsi `--workers N` di `render_variants.py` untuk batch paralel.
  - **HTML5 Studio Ringan**: Memuat Google Fonts secara dinamis hanya untuk font tema aktif, memangkas 49 host DOM varian yang tidak dipakai saat `boot()`, memoize syntax highlighter, binary-search beat/lyric lookup, dan dirty-key DOM guard.
  - **Analisis Audio O(N)**: Pemilihan jendela chorus 30 detik (`find_best_clip_window`) berjalan dalam waktu linear O(N) memakai prefix sum.
- **Sinkronisasi Vokal Presisi (`sync_lyrics.py`)**:
  - Durasi ketik mengikuti tempo vokal alami (`speak_end`), tidak mulur di jeda instrumental.
  - Dilengkapi kalibrasi `--offset`, `--anchor-line`, `--repace`, dan **Whisper forced-alignment** (`--whisper-align`, auto-detect CUDA GPU `float16` di Colab).
- **Kompilasi Ringan 30 Detik**: Secara default otomatis memilih jendela **30 detik dengan energi chorus tertinggi** dan merender cepat lewat Playwright + FFmpeg `image2pipe` (tanpa menumpuk ribuan PNG di disk).

---

## 110 Varian Layout Visual ([`assets/variants.json`](./assets/variants.json))

| # | Variant ID | Gaya Visual | Cocok Untuk |
| :-: | :--- | :--- | :--- |
| 01 | `vscode-cinema` | Full-bleed VS Code + kamera 3D macro mengikuti kursor, error/ok diagnostics, & zoom-out `git push` terminal | Indie Pop, Romantic, Late-Night Coding |
| 02 | `git-diff-story` | Pull Request Diff (`- perasaan lama` merah coret vs `+ lirik baru` hijau) + kamera 3D | Breakup, Move-On, Ballad, Alt Rock |
| 03 | `terminal-cli-stream` | Terminal `zsh/tmux` live stream dengan ASCII progress bar & amplitude meter | Lo-Fi, Chillhop, Hip-Hop, Synth |
| 04 | `chat-compiler-split` | Dual-pane vertikal: kode mengetik di atas + tipografi kinetik live di bawah | Upbeat Pop, Chorus Reels, R&B |
| 05 | `matrix-hacker-hud` | CRT phosphor, falling code glyphs, beat radar rings, & chromatic glitch | Phonk, EDM, Cyberpunk, Hyperpop |
| 06 | `notebook-markdown` | Jupyter Notebook: sel kode `In [n]:` + kartu editorial serif `Out [n]:` | Acoustic, Folk, Galau, Study Vibes |
| 07 | `api-postman-response` | REST API Inspector (`POST /api/v1/... -> 200 OK`) dengan streaming payload JSON | Dev Memes, Indie Pop, Synth Pop |
| 08 | `git-blame-timeline` | Vertical Git Commit Graph (`HEAD -> main`) dengan node commit bercahaya | Storytelling, Nostalgia, Indie Rock |
| 09 | `ai-chat-prompt` | Antarmuka AI Coding Agent (`tok/s` live) dengan prompt bubble + streaming kode | Viral Tech Reels, Lo-Fi Coding |
| 10 | `spotify-code-card` | Liquid Glass Music Player + piringan vinyl berputar sesuai BPM + floating code pill | Dream Pop, R&B, Mainstream Reels |
| 11 | `vim-neovim-zen` | Buffer Neovim minimalis, nomor baris relatif, kursor blok, & status lualine | Lo-Fi, Ambient, Indie Folk, Chill |
| 12 | `docker-ci-pipeline` | Pipeline CI/CD 4-tahap dengan stepper aktif, build log live, & progress bar | Electronic, Synth Pop, Upbeat |
| 13 | `sql-database-query` | Query SQL live + tabel hasil baris aktif dengan meter energi audio | Indie Pop, Storytelling, Groove |
| 14 | `debugger-stacktrace` | IDE step-debugger dengan breakpoint aktif, panel watch locals, & call stack | Breakup, Alt Rock, Emotional Pop |
| 15 | `macos-spotlight-cmd` | Command palette kaca buram ala Raycast/Spotlight dengan lirik & aksi kode | Dream Pop, R&B, Modern Pop |
| 16 | `bsod-kernel-panic` | Layar crash kernel panic adaptif dengan glitch kromatik & progress core dump | Phonk, Hyperpop, Cyberpunk, EDM |
| 17 | `slack-dev-thread` | Thread chat tim developer dengan avatar, blok kode, reaksi beat, & typing bar | Indie Pop, Upbeat, Dev Humor |
| 18 | `audio-oscilloscope-ide` | Osiloskop dual-trace + spektrum 32-band pada canvas, lirik bold, & live code | Synthwave, Electronic, City Pop |
| 19 | `kanban-sprint-board` | Kartu tiket sprint ala Linear dengan tag prioritas, snippet kode, & 3 lane | Acoustic, Indie Rock, Ballad |
| 20 | `retro-bios-boot` | Layar CRT Award BIOS dengan daftar POST `[ OK ]`/`[LOAD]` & kursor blok | Chiptune, Retro, Vaporwave, Lo-Fi |
| 21 | `chrome-devtools-network` | DevTools Network Waterfall dengan bar timing bertingkat & preview payload | Synth Pop, Indie Pop, Electronic |
| 22 | `kubernetes-pod-monitor` | Monitor cluster k9s dengan tabel status pod & streaming `kubectl logs -f` | Hip-Hop, Techno, Cyberpunk |
| 23 | `figma-design-inspect` | Kanvas Figma dengan handle seleksi, dimensi redline, & drawer Dev Inspect | Dream Pop, R&B, UI Design |
| 24 | `regex-live-matcher` | Regex101 debugger yang menyorot token lirik cocok beserta capture group | Indie Pop, Rap, Alt Rock |
| 25 | `htop-system-monitor` | Monitor resource Linux htop dengan 4 meter beat/energi & tabel proses live | Lo-Fi, Chillhop, Deep House |
| 26 | `github-contrib-heatmap` | Heatmap kontribusi GitHub 16×7 reaktif beat + kartu pinned lyric commit | Indie Folk, Late-Night Coding |
| 27 | `markdown-docs-preview` | Split MDX source di atas & render editorial serif hangat di bawah | Acoustic, Ballad, Galau, Folk |
| 28 | `apple-music-code-stage` | Panggung lirik fokus ala Apple Music dengan highlight per kata & code pill | R&B, Pop, Ballad, Reels |
| 29 | `hex-memory-dumper` | Hex dump memori yang mendekode karakter lirik menjadi byte hex & ASCII | Phonk, EDM, Cyberpunk, Hyperpop |
| 30 | `circuit-pcb-trace` | Jalur tembaga PCB 45° + pulsa sinyal menuju mikrocip lirik di tengah | Electronic, Synthwave, Techno |
| 31 | `npm-package-installer` | Pohon dependensi CLI `npm install` yang meresolve tiap lirik jadi paket | Dev Humor, Indie Pop, Upbeat |
| 32 | `websocket-packet-sniffer` | Sniffer frame WebSocket dua arah (`▲ OUT` / `▼ IN`) & payload live | Synth Pop, Electronic, Tech Reels |
| 33 | `swagger-openapi-spec` | Playground GraphQL / OpenAPI dengan editor query & kartu respons 200 OK | Indie Pop, Modern Pop, R&B |
| 34 | `cassette-tape-deck` | Tape deck kaset analog dengan reel berputar sesuai BPM, VU meter, & code strip | Lo-Fi, Chillhop, City Pop |
| 35 | `shader-audio-orb` | Orb wireframe audio-reaktif dengan radial beat spikes & floating code pill | Synthwave, EDM, Vaporwave |
| 36 | `redis-cache-monitor` | Monitor Redis CLI dengan hit-rate, key/TTL aktif, & feed `MONITOR` | Indie Pop, Synth Pop, Electronic |
| 37 | `terraform-plan-diff` | Terraform IaC plan dengan blok resource HCL live-typed & progress apply | Breakup, Move-On, Alt Rock |
| 38 | `blender-node-graph` | Shader node graph dengan kabel Bezier bercahaya & pulsa beat | EDM, Cyberpunk, Hyperpop |
| 39 | `ascii-donut-terminal` | Torus 3D ASCII generatif berputar sesuai BPM + lirik & kode | Chiptune, Lo-Fi, Techno |
| 40 | `polaroid-exif-frame` | Kartu darkroom 35mm dengan lirik serif, metadata EXIF, & strip kode | Acoustic, Folk, Ballad |
| 41 | `drum-machine-sequencer` | Step sequencer TR-808 4×16 reaktif beat dengan playhead menyapu | Hip-Hop, Chillhop, Trap |
| 42 | `stock-ticker-bloomberg` | Terminal quant dengan chart sparkline area, order-book tick, & formula kode | Phonk, Upbeat, Hype |
| 43 | `macos-notification-stack` | Jam lockscreen + tumpukan notifikasi kaca buram dengan ekspansi kode | R&B, Dream Pop, Modern Pop |
| 44 | `github-pr-checks` | Kartu PR GitHub dengan 4 status check CI live & tombol merge siap | Indie Rock, Upbeat Pop, Dev |
| 45 | `gameboy-pixel-hud` | HUD RPG 8-bit dengan bar HP/MP, kotak dialog lirik, & `[EQUIP CODE]` | Chiptune, Retro, Gaming |
| 46 | `ssh-server-motd` | Banner login SSH Linux dengan metrik MOTD, kutipan lirik, & shell prompt | Chill, Ambient, Focus Beats |
| 47 | `piano-roll-midi` | Piano roll MIDI DAW dengan blok not bergulir & playhead bercahaya | Synthwave, City Pop, EDM |
| 48 | `qr-matrix-badge` | Kartu pass cybernetic dengan data matrix 11×11 deterministik per lirik | Hyperpop, Cyberpunk, Phonk |
| 49 | `browser-console-repl` | REPL konsol browser interaktif (`> code` → `← "lyric"`) | Indie Pop, Dev Humor, Lo-Fi |
| 50 | `zen-typewriter-minimal` | Layout Swiss ultra-minimal dengan whitespace lega, hairline, & kode sunyi | Acoustic, Ambient, Ballad |
| 51 | `wireshark-packet-trace` | Tabel dissector paket Wireshark + panel hex/ASCII payload lirik | Electronic, Cyberpunk, Techno |
| 52 | `grafana-metrics-panel` | Dashboard telemetry Grafana dengan stat card, grafik area, & PromQL | Synthwave, Dev Memes, Pop |
| 53 | `win95-desktop-dialog` | Kotak dialog OS 95 klasik dengan bevel piksel, alert lirik, & code bar | Vaporwave, Chiptune, Lo-Fi |
| 54 | `cinema-letterbox-sub` | Layar film anamorphic 2.39:1 matte dengan subtitle serif & code footer | Ballad, Editorial, Folk |
| 55 | `leetcode-judge-pass` | Online Judge UI dengan kode solusi + badge testcase `Accepted (0ms)` | Dev Humor, Coding Beats |
| 56 | `raytracing-wireframe-cube` | Kubus 3D wireframe perspektif berputar sesuai BPM + HUD lirik/kode | EDM, Synthwave, Cyberpunk |
| 57 | `vinyl-record-turntable` | Turntable vinyl berputar dengan groove & tonearm + lirik sinkron | Lo-Fi, Jazzhop, R&B, Soul |
| 58 | `git-merge-conflict` | Blok konflik merge `<<<<<<< HEAD` vs `>>>>>>> main` & Accept Both | Breakup, Alt Rock, Indie |
| 59 | `docker-compose-stack` | Status container Docker Compose + log stdout live & snippet YAML | Tech Reels, Hip-Hop, EDM |
| 60 | `neofetch-system-card` | Kartu Neofetch terminal Linux dengan ASCII logo, info lagu, & palet | Lo-Fi, Coding Beats, Chill |
| 61 | `notion-minimal-doc` | Halaman Notion minimalis dengan callout quote lirik & blok kode inline | Acoustic, Study, Dream Pop |
| 62 | `cyber-radar-sonar` | Radar sonar taktis menyapu di canvas dengan target beat & HUD lirik | Phonk, Techno, Trap, EDM |
| 63 | `storybook-component-doc` | Workshop UI Storybook merender komponen LyricCard + tabel props/JSX | Indie Pop, UI Design, R&B |
| 64 | `matrix-audio-equalizer` | Spektrum analyzer LED 24-band dengan peak-hold & kode DSP live | EDM, Synthwave, House |
| 65 | `cyber-receipt-thermal` | Struk termal digital berisi daftar timestamp lirik, barcode, & kode | Indie Pop, Aesthetic, Lo-Fi |
| 66 | `iphone-imessage-typing` | Chat iMessage tengah malam + gelembung typing `•••` & reaction kode | R&B, Galau, Viral Reels |
| 67 | `instagram-notes-lyric` | Balon pikiran Instagram Notes di atas avatar + mini visualizer beat | TikTok, IG Reels, Dream Pop |
| 68 | `cursor-ai-composer` | Panel Cursor AI Composer (`Accept All`) dengan diff kode hijau & lirik | Dev Memes, Coding Beats |
| 69 | `lyrics-karaoke-glow` | Tipografi TikTok word-by-word dengan sorotan pill neon & kode bar | TikTok, Phonk, EDM, Pop |
| 70 | `iphone-notes-confession` | Draf Apple Notes `Today at 02:17 AM` dengan kursor & komentar kode | Acoustic, Ballad, Galau |
| 71 | `macro-cursor-zoom-type` | Kamera zoom 1.48x & pan mengikuti kursor pengetikan huruf demi huruf | Viral Reels, TikTok, Synth Pop |
| 72 | `google-search-zoom` | Search bar dengan efek zoom-pan mengetik lirik + saran autocomplete | TikTok, Dev Humor, Upbeat |
| 73 | `typewriter-carriage-zoom` | Kertas mesin tik mekanik bergeser ke kiri mengikuti carriage ketikan | Acoustic, Ballad, Folk |
| 74 | `whatsapp-dark-chat` | Chat WhatsApp gelap + status mengetik, waveform voice note, & centang biru | Galau, R&B, Viral Reels |
| 75 | `capcut-3d-tilt-bounce` | Kartu kaca 3D berayun dalam perspektif + bounce zoom per ketukan beat | Phonk, EDM, Hyperpop |
| 76 | `tiktok-live-stream` | Layar TikTok LIVE dengan counter penonton, chat bergulir, & hearts | TikTok, IG Reels, Pop |
| 77 | `arc-browser-url-zoom` | Command bar browser `⌘T` zoom-pan mengetik slug URL di atas panggung lirik | Tech Reels, Synth Pop |
| 78 | `handycam-rec-viewfinder` | Viewfinder camcorder `● REC`, bracket sudut, timecode, & zoom bar dinamis | Lo-Fi, City Pop, Nostalgia |
| 79 | `instagram-close-friends` | IG Story progress bar, badge hijau `★ Close Friends`, & stiker lirik miring | IG Reels, R&B, Dream Pop |
| 80 | `spotify-wrapped-poster` | Poster aura gradasi dengan tipografi bertumpuk tebal & badge `TOP 0.01%` | Pop, Year-End, TikTok |
| 81 | `discord-cyber-dm` | DM Discord gelap + embed Rich Presence Spotify & typing indicator | Gaming, EDM, Phonk |
| 82 | `sublime-minimap-zoom` | Viewport editor zoom mengikuti caret + minimap kode bergulir di kanan | Coding Beats, Synthwave |
| 83 | `kinetic-crash-zoom` | Crash-zoom chorus berdentum sesuai beat + crop mark `RAW 60FPS` | Phonk, Trap, Hype |
| 84 | `cinema-pause-overlay` | Frame pause streaming gelap `PAUSED • S01:E07` dengan subtitle kuning | Ballad, Editorial, Soundtrack |
| 85 | `waveform-seekbar-zoom` | Waveform 32-bar menyala melewati playhead di atas lirik & kode | House, Rap, Electronic |
| 86 | `sniper-hud-reticle` | Reticle lock-on taktis menyempit & zoom 2.8x mengunci setiap lirik baru | Phonk, Cyberpunk, Techno |
| 87 | `figma-infinite-canvas` | Kanvas Figma bergrid titik dengan badge zoom `164%` menggeser artboard | UI Design, Indie Pop |
| 88 | `ai-slash-command-zoom` | Zoom ke command chip `/lyrics` yang membuka output sparkle & kode live | AI Reels, Dev Memes |
| 89 | `instant-polaroid-frame` | Frame instant-film berayun halus dengan jendela eksposur & stamp EXIF | Acoustic, Memories, Folk |
| 90 | `spatial-vision-glass` | Jendela kaca spasial 3D mengambang di depan terminal kode buram | Dream Pop, Future Bass |
| 91 | `wrapped-aura-photo` | Kartu foto `#1 TOP SONG` gaya Spotify Wrapped + lirik bertumpuk & percentile | Pop, R&B, Wrapped, Foto |
| 92 | `wrapped-artist-persona` | Slide `SOUND ERA` potret lingkaran halo + statistik audio 3 kartu | Indie Pop, TikTok, Wrapped |
| 93 | `ios-lockscreen-player` | Wallpaper foto Lockscreen iOS `02:17` + notifikasi lirik & Now Playing dock | Galau, R&B, Romantic |
| 94 | `apple-music-sing-cover` | Backdrop foto blur Apple Music + cover persegi & word-glow Sing mode | Karaoke, Pop, Ballad |
| 95 | `vogue-magazine-cover` | Sampul majalah fashion `LYTUNE ISSUE 09` di atas foto potret + barcode | Editorial, Fashion, Hip-Hop |
| 96 | `kpop-hologram-photocard` | Photocard kolektor 3D berayun dengan kilau foil hologram pelangi | K-Pop, Pop, Fandom Edit |
| 97 | `y2k-cyber-digicam` | LCD viewfinder digicam 2000-an `FINE 5.0MP`, AF hijau, & stamp tanggal | Y2K, Nostalgia, City Pop |
| 98 | `kodak-film-contact` | Roll film 35mm berlubang sprocket dengan dual exposure foto & subtitle | Film, Acoustic, Indie Folk |
| 99 | `scrapbook-ransom-collage` | Kolase zine kertas & masking tape dengan foto miring + kata potongan | Indie Pop, Alt, Collage |
| 100 | `newspaper-front-headline` | Halaman depan koran `THE MIDNIGHT CHRONICLE` dengan foto berita & tajuk serif | Storytelling, Indie Rock |
| 101 | `vinyl-gatefold-sleeve` | Sampul album foto + piringan vinyl beralur keluar berputar sesuai BPM | Vinyl, Lo-Fi, Jazzhop |
| 102 | `museum-gallery-plaque` | Dinding galeri sorotan bingkai foto museum + plakat pameran lirik serif | Classical, Ambient, Fine Art |
| 103 | `spotify-canvas-loop` | Story Canvas 9:16 foto full-bleed dengan Ken Burns zoom & lirik bawah | Pop, Chill, Spotify Canvas |
| 104 | `polaroid-clothesline-drop` | Foto instan tergantung berayun di tali jepit dengan tulisan lirik hangat | Memories, Folk, Romantic |
| 105 | `couple-chat-wallpaper` | Wallpaper foto redup di balik bubble chat kaca buram dua arah | Couple, Romantic, R&B |
| 106 | `festival-tour-poster` | Poster konser `WORLD TOUR` gaya Swiss membingkai foto & headline chorus | Rock, EDM, Live Tour |
| 107 | `vhs-camcorder-memory` | HUD rekaman VHS `PLAY ▶` 1998 di atas foto + subtitle kuning klasik | Retro 90s, Lo-Fi, Synthwave |
| 108 | `cd-jewel-case-insert` | Kotak mika CD transparan dengan spine engsel bergerigi & booklet foto | Y2K, Alt Rock, 2000s |
| 109 | `pinterest-moodboard-grid` | Moodboard bento vertikal memadukan foto potret, swatch warna, & BPM | Aesthetic, Dream Pop, Indie |
| 110 | `cinema-imax-poster` | Poster film IMAX dramatis dengan foto, kutipan miring, & blok kredit bawah | Soundtrack, Cinematic, Epic |

## 8 Camera & Frame FX Universal (`--fx`)

Bisa digabung ke **semua 110 varian**: `none`, `typing-zoom` (kamera zoom & geser mengikuti ketikan), `keystroke-shake`, `beat-punch`, `gimbal-3d`, `rec-viewfinder` (overlay kamera REC), `iphone-frame` (bezel iPhone + Dynamic Island), dan `cinema-239` (bingkai letterbox 2.39:1).

## 40 Tema Warna ([`assets/themes.json`](./assets/themes.json))

- **Dev / IDE Palettes (16)**: `vscode-neon-tokyo`, `vscode-catppuccin`, `vscode-dracula`, `vscode-gruvbox`, `vscode-nord-frost`, `vscode-monokai-pro`, `code-terminal`, `vscode-rose-pine`, `vscode-kanagawa-wave`, `vscode-github-dark`, `vscode-one-dark-pro`, `vscode-ayu-mirage`, `vscode-solarized-osaka`, `vscode-everforest`, `vscode-synthwave-84`, `vscode-vesper-amber`
- **Wrapped, Editorial, Film & Lifestyle Mood Palettes (24)**: `cyberpunk-glitch`, `editorial-film`, `liquid-glass`, `vaporwave-crt`, `lofi-cassette`, `spotify-emerald-stage`, `imessage-midnight-blue`, `matcha-latte-zen`, `cherry-blossom-night`, `matrix-phosphor-green`, `amber-crt-vintage`, `crimson-velvet-noir`, `arctic-aurora-borealis`, `sunset-miami-drive`, `wrapped-acid-lime`, `wrapped-ultraviolet-aura`, `wrapped-tangerine-pop`, `vogue-ivory-noir`, `kodak-portra-warm`, `kpop-pastel-holo`, `y2k-chrome-silver`, `vinyl-warm-walnut`, `newspaper-ink-sepia`, `polaroid-golden-hour`

---

## Cara Pakai

### Opsi 1: Google Colab 1-Click (Disarankan untuk GPU Whisper)
Klik tombol di bawah, pilih **Runtime → T4 GPU**, isi judul lagu / upload MP3, pilih durasi, varian, dan tema, lalu jalankan. Notebook otomatis meng-clone repo `https://github.com/josskixg/lytune` tanpa perlu upload ZIP manual:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/josskixg/lytune/blob/main/lytune_colab.ipynb)

### Opsi 2: Pasang & Update Sebagai Agent Skill (Antigravity / Claude Code / Opencode)

Cukup kirim prompt berikut ke AI agent kamu — baik untuk **install pertama kali** maupun **update ke versi terbaru** (agent akan mengikuti instruksi di `SKILL.md` secara otomatis tanpa perlu `git clone` manual):

```text
Baca https://raw.githubusercontent.com/josskixg/lytune/main/SKILL.md lalu ikuti instruksinya untuk install atau update skill Lytune.
```

### Opsi 3: Jalankan Lokal via CLI

#### Prasyarat
- **Python 3.10+** & **FFmpeg / FFprobe** di `PATH`
- Install paket Python:
  ```bash
  pip install numpy jsonschema playwright faster-whisper yt-dlp
  playwright install chromium
  ```

#### Pipeline Cepat (30 Detik)
```bash
# 1. Akuisisi audio & lirik .lrc (auto-search atau --input file.mp3)
python scripts/acquire_audio.py --query "Hindia - Evaluasi" --out ./work/media

# 2. Parse .lrc ke token kata + tempo vokal alami
python scripts/parse_lrc.py --lrc ./work/media/lyrics.lrc --out ./work/lyrics_tokens.json

# 3. Analisis BPM/energi & otomatis pilih jendela chorus 30 detik
python scripts/analyze_audio.py \
  --audio ./work/media/audio.mp3 \
  --lyrics ./work/lyrics_tokens.json \
  --title "Evaluasi" --artist "Hindia" \
  --variant vscode-cinema --theme vscode-neon-tokyo \
  --aspect 9:16 --clip-duration 30 \
  --out ./work/song_manifest.json

# 4. Kalibrasi & audit sinkronisasi vokal (wajib agar tidak meleset)
python scripts/sync_lyrics.py ./work/song_manifest.json --repace --audit
# Opsional: paksa sinkron ke vokal asli dengan Whisper (auto GPU/CPU)
# python scripts/sync_lyrics.py ./work/song_manifest.json --whisper-align --audio ./work/media/audio.mp3 --repace

# 5. Validasi manifest & render keyframe QA / MP4 30 detik
python scripts/validate_manifest.py ./work/song_manifest.json
python scripts/render_html_to_mp4.py --studio-dir ./work/studio --manifest ./work/studio/song_manifest.json --audio ./work/media/audio.mp3 --out ./work/final_30s.mp4 --fps 30 --max-duration 30
```

#### Batch Compile Banyak Varian (30 Detik per Varian)
```bash
python scripts/render_variants.py \
  --studio-dir ./work/studio \
  --manifest ./work/studio/song_manifest.json \
  --audio ./work/media/audio.mp3 \
  --out-dir ./work/variants_30s \
  --fps 30 --max-duration 30
```

---

## Struktur Proyek

```text
lytune/
├── SKILL.md                          # Instruksi utama Agent Skill
├── README.md                         # Dokumentasi & visual showcase
├── lytune_colab.ipynb                # Notebook Google Colab (auto-clone repo)
├── docs/
│   └── variants_showcase.png         # Grid preview 90 varian visual
├── scripts/
│   ├── acquire_audio.py              # Input MP3 lokal / auto-search LRCLIB + yt-dlp/iTunes
│   ├── parse_lrc.py                  # Parser LRC ke token kata & speak_end vokal
│   ├── analyze_audio.py              # Analisis BPM/energi + O(N) 30s peak window
│   ├── sync_lyrics.py                # Audit, offset/anchor, repace & Whisper GPU align
│   ├── validate_manifest.py          # Validasi JSON Schema, kontras, & --sync-skill-md / --check-catalogs
│   ├── render_html_to_mp4.py         # CDP fast Playwright (Vulkan/EGL + multi-worker) + FFmpeg NVENC/libx264
│   └── render_variants.py            # Parallel batch compiler 90 varian 30 detik
├── assets/
│   ├── variants.json                 # Katalog 90 varian layout visual
│   ├── themes.json                   # Katalog 30 tema warna & syntax palette
│   ├── manifest.schema.json          # JSON Schema resmi song_manifest.json
│   └── templates/
│       ├── html-studio/              # Multi-variant HTML5/CSS/Canvas studio engine
│       └── remotion-starter/         # Starter proyek video React/TypeScript Remotion
├── references/                       # Panduan arsitektur, tipografi, & troubleshooting
└── examples/                         # Contoh song_manifest.json & sample prompts
```

---

## Lisensi

Dirilis di bawah lisensi [MIT](./LICENSE.txt).
