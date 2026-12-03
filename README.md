<div align="center">

<img src="./docs/brand/lytune-mark.svg" alt="Lytune Logo" width="88" height="88" />

# Lytune — Code-Lyric Motion Video Studio

**Skill & pipeline pembuat video musik/lirik berbasis kodingan yang sinkron dengan vokal & beat — jalan di lokal maupun Google Colab (GPU T4).**

[![Live Site](https://img.shields.io/badge/GitHub%20Pages-Live%20Playground-38bdf8?style=flat-square&logo=github)](https://josskixg.github.io/lytune/)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/josskixg/lytune/blob/main/lytune_colab.ipynb)
![Variants](https://img.shields.io/badge/Visual%20Variants-10-38bdf8?style=flat-square)
![Themes](https://img.shields.io/badge/Color%20Themes-12-f472b6?style=flat-square)
![Combos](https://img.shields.io/badge/Combinations-120-4ade80?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-94a3b8?style=flat-square)

</div>

---

![Lytune 10 Visual Variants Showcase](./docs/variants_showcase.png)

---

## Kenapa Lytune?

- **Dual Input Mode**: Masukkan file audio lokal (`.mp3`, `.m4a`, `.wav`, `.flac`) **atau** cukup beri judul lagu & artis — pipeline otomatis mencari lirik tersinkronisasi (`.lrc`) via LRCLIB dan audio via `yt-dlp` (dengan fallback preview 30 detik iTunes).
- **10 Varian Layout × 12 Tema Warna (120 Kombinasi)**: Dari **VS Code Cinema 3D Macro** + `git push` terminal outro, **Git Diff PR Story**, **API Postman JSON**, **Git Commit Graph**, **AI Code Agent Stream**, hingga **Liquid Glass Vinyl Player**.
- **Sinkronisasi Vokal Presisi (`sync_lyrics.py`)**:
  - Durasi ketik mengikuti tempo vokal alami (`speak_end`) — tidak mulur di jeda instrumental.
  - Dilengkapi kalibrasi `--offset`, `--anchor-line`, `--repace`, dan **Whisper forced-alignment** (`--whisper-align`, auto-detect CUDA GPU `float16` di Colab).
- **Kompilasi Ringan 30 Detik**: Secara default otomatis memilih jendela **30 detik dengan energi chorus tertinggi** dan merender cepat lewat Playwright + FFmpeg `image2pipe` (tanpa menumpuk ribuan PNG di disk).

---

## 10 Varian Layout Visual ([`assets/variants.json`](./assets/variants.json))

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

## 12 Tema Warna ([`assets/themes.json`](./assets/themes.json))

- **Dev / IDE Palettes**: `vscode-neon-tokyo`, `vscode-catppuccin`, `vscode-dracula`, `vscode-gruvbox`, `vscode-nord-frost`, `vscode-monokai-pro`, `code-terminal`
- **Artistic Mood Palettes**: `cyberpunk-glitch`, `editorial-film`, `liquid-glass`, `vaporwave-crt`, `lofi-cassette`

---

## Cara Pakai

### Opsi 1 — Google Colab 1-Click (Disarankan untuk GPU Whisper)
Klik tombol di bawah, pilih **Runtime → T4 GPU**, isi judul lagu / upload MP3, pilih varian & tema, lalu **Run All** — notebook otomatis meng-clone repo `https://github.com/josskixg/lytune` tanpa perlu upload ZIP manual:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/josskixg/lytune/blob/main/lytune_colab.ipynb)

### Opsi 2 — Pasang Sebagai Agent Skill (Antigravity / Claude Code / Opencode)
```bash
# Global skill
git clone https://github.com/josskixg/lytune.git ~/.agents/skills/lyric-code-studio

# Atau project-level
git clone https://github.com/josskixg/lytune.git .agents/skills/lyric-code-studio
```

### Opsi 3 — Jalankan Lokal via CLI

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
│   └── variants_showcase.png         # Grid preview 10 varian visual
├── scripts/
│   ├── acquire_audio.py              # Input MP3 lokal / auto-search LRCLIB + yt-dlp/iTunes
│   ├── parse_lrc.py                  # Parser LRC ke token kata & speak_end vokal
│   ├── analyze_audio.py              # Analisis BPM/energi + auto 30s peak window
│   ├── sync_lyrics.py                # Audit, offset/anchor, repace & Whisper GPU align
│   ├── validate_manifest.py          # Validasi JSON Schema & kontras warna
│   ├── render_html_to_mp4.py         # Playwright + FFmpeg image2pipe renderer
│   └── render_variants.py            # Batch compiler 10 varian 30 detik
├── assets/
│   ├── variants.json                 # Katalog 10 varian layout visual
│   ├── themes.json                   # Katalog 12 tema warna & syntax palette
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
