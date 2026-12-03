# Lytune — Lyric Code Studio Skill (`lyric-code-studio`)

Skill lengkap untuk menghasilkan **konten video musik & lirik berbasis kode** (*VS Code Cinema, Semantic Code-Lyric Translation, Kinetic Typography & Audio-Reactive Visuals*) dari file MP3/M4A/WAV lokal maupun pencarian lagu otomatis berdasarkan judul & artis.

## Fitur Utama

1. **Dual Input Mode**:
   - **MP3 / Audio Lokal**: Analisis BPM, *beat grid*, *onsets*, dan kurva energi RMS otomatis (`librosa` atau backend `ffmpeg` + `numpy` bawaan tanpa perlu instalasi berat).
   - **Auto-Search ("Dicariin")**: Cukup berikan judul lagu & artis — `acquire_audio.py` mencari lirik tersinkronisasi (`.lrc`) via LRCLIB API dan mengambil audio via `yt-dlp` (dengan fallback preview 30 detik iTunes Search API).
2. **VS Code Cinema Mode (`code-terminal`)**:
   - Lirik diterjemahkan menjadi sintaks TypeScript/JS puitis (`code_line`) yang diketik **karakter demi karakter** sinkron dengan vokal.
   - **Kamera 3D Macro Tracking**: Kamera men-zoom dan bergeser mengikuti kursor aktif dengan rotasi 3D sinematik, lalu *zoom-out* penuh di akhir sambil menjalankan `git add / commit / push` di panel terminal bawah.
   - **Inline VS Code Diagnostics**: Mendukung garis merah error (`squiggle-err`) + pill diagnosa (`! RangeError: "..."` atau `✓ 0 errors • resolved`), *git gutter bar*, dan efek *monitor phosphor glow*.
3. **12 Tema Warna × 6 Varian Layout Visual (72 Kombinasi)**:
   - **6 Varian Layout (`assets/variants.json`)**: `vscode-cinema`, `git-diff-story`, `terminal-cli-stream`, `chat-compiler-split`, `matrix-hacker-hud`, `notebook-markdown`.
   - **12 Tema Warna (`assets/themes.json`)**: `vscode-neon-tokyo`, `vscode-catppuccin`, `vscode-dracula`, `vscode-gruvbox`, `vscode-nord-frost`, `vscode-monokai-pro`, `code-terminal`, `cyberpunk-glitch`, `editorial-film`, `liquid-glass`, `vaporwave-crt`, `lofi-cassette`.
4. **Kompilasi Ringan 30 Detik, Batch Compiler & Siap Google Colab**:
   - Default durasi otomatis **30 detik** (memilih jendela chorus berenergi tertinggi) agar proses render ringan.
   - Gunakan `scripts/render_variants.py` untuk meng-compile banyak kombinasi `variant:theme` sekaligus (30 detik per varian atau `--keyframes-only`).
   - Gunakan `scripts/sync_lyrics.py` untuk kalibrasi offset (`--anchor-line` / `--offset`), repacing vokal (`--repace`), atau forced-alignment otomatis (`--whisper-align`, auto-detect GPU CUDA di Colab).
   - Tersedia notebook [lytune_colab.ipynb](./lytune_colab.ipynb) siap klik untuk menjalankan seluruh pipeline di **Google Colab (T4 GPU)**.

---

## Cara Pasang Skill

Salin folder `lytune/` (atau isi di dalamnya ke folder `lyric-code-studio/`) ke direktori skill agent:
- **Project-level**: `<project-root>/.agents/skills/lyric-code-studio/`
- **Global (Antigravity)**: `~/.gemini/config/skills/lyric-code-studio/`
- **Global (Universal `.agents`)**: `~/.agents/skills/lyric-code-studio/`

---

## Prasyarat Sistem

- **Python 3.10+**
- **FFmpeg & FFprobe** di `PATH` (untuk analisis audio `ffmpeg_numpy` dan ekspor MP4)
- Paket Python:
  ```bash
  pip install numpy playwright jsonschema
  playwright install chromium
  ```
  *(Opsional: `librosa` dan `yt-dlp` untuk analisis MIR lanjutan serta unduhan audio penuh.)*

---

## Quickstart CLI Pipeline

```bash
# 1. Cari lagu & lirik .lrc (atau pakai --input file.mp3)
python scripts/acquire_audio.py --query "Hindia - Evaluasi" --out ./workspace/media

# 2. Parse .lrc ke token per-kata
python scripts/parse_lrc.py --lrc ./workspace/media/lyrics.lrc --out ./workspace/lyrics_tokens.json

# 3. Analisis audio & hasilkan song_manifest.json
python scripts/analyze_audio.py --audio ./workspace/media/audio.mp3 --lyrics ./workspace/lyrics_tokens.json --title "Evaluasi" --artist "Hindia" --theme code-terminal --out ./workspace/song_manifest.json

# 4. Validasi manifest
python scripts/validate_manifest.py ./workspace/song_manifest.json

# 5. QA keyframe & render MP4
python scripts/render_html_to_mp4.py --studio-dir ./workspace/studio --manifest ./workspace/studio/song_manifest.json --audio ./workspace/media/audio.mp3 --out ./workspace/keyframes --keyframes-only
python scripts/render_html_to_mp4.py --studio-dir ./workspace/studio --manifest ./workspace/studio/song_manifest.json --audio ./workspace/media/audio.mp3 --out ./workspace/final.mp4 --width 1080 --height 1920 --fps 30
```
