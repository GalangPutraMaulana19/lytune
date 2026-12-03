# Sample Prompts for Lyric Code Studio

## 1. Local MP3 → Coding/Terminal Aesthetic Reel (9:16)
> "Buatin konten TikTok 9:16 berbentuk kodingan IDE dari file `lagu_saya.mp3` (judul: Evaluasi - Hindia), ambil bagian reff 30 detik aja, visualnya dark mode syntax highlight yang sinkron sama beat."

Expected flow:
1. `acquire_audio.py --input ./lagu_saya.mp3 --query "Hindia - Evaluasi"`
2. `parse_lrc.py` + `analyze_audio.py --theme code-terminal --aspect 9:16 --clip-start 62 --clip-end 92`
3. `validate_manifest.py`
4. Copy `assets/templates/html-studio/` → `render_html_to_mp4.py --keyframes-only` → QA → full MP4 export.

---

## 2. Auto-Search Song → Mood-Matched Editorial Lyric Video
> "Carikan lagu 'NIKI - Oceans & Engines', buatkan video lirik 16:9 dengan tipografi serif yang melankolis dan efek film grain yang cocok sama nuansa lagunya."

Expected flow:
1. `acquire_audio.py --query "NIKI - Oceans & Engines"`
2. `analyze_audio.py` detects slow BPM + low energy → selects `editorial-film` (`Instrument Serif` + `Inter`, warm charcoal/cream palette, `film_dust` particles).
3. Render `1920x1080` MP4 + deliver reproducible code folder.

---

## 3. High-BPM Phonk / EDM → Remotion Project
> "Build a Remotion React video project for `phonk_drop.mp3` with cyberpunk neon glitch typography snapping to every kick drum."

Expected flow:
1. `analyze_audio.py --theme cyberpunk-glitch --aspect 9:16`
2. Scaffold `assets/templates/remotion-starter/`, inject `song_manifest.json` + `audio.mp3`, and verify with `npx remotion studio`.
