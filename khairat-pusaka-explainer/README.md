# Khairat Pusaka explainer (light, mono, flat-illustration style)

A vertical (1080×1920, 30 fps, 78 s) explainer for **Khairat Pusaka** by Wasiyyah Berhad, in a calm
"explainer post" look: light background, monospace captions that type in word by word with
coloured keywords, `// 01 · HOOK` style section labels, and flat illustrations that pop in and float.

Sections: 01 Hook → 02 Fakta (RM90 bilion beku) → 03 Proses biasa (1 TAHUN+) → 04 Masalah →
05 Penyelesaian (Khairat Pusaka) → 06 Cara ia berfungsi (call Wasiyyah, A–Z, Surat Kuasa Tadbir +
Perintah Pembahagian, zero cost RM0) → 07 Tak perlu lagi → 08 Caj (RM30/65/85, 15 tahun, di-waive) → 09 Hubungi.

## Editing

All text, timing and illustration actions live in `tools/build.py` (`BEATS`). After editing:

```bash
cd khairat-pusaka-explainer
python3 tools/build.py                       # index.html + tools/timing.json
python3 tools/music.py                       # music bed matched to the new length
ffmpeg -y -i assets/music_raw.wav -af loudnorm=I=-18:TP=-2:LRA=11 assets/music.wav && rm assets/music_raw.wav
npx hyperframes@0.9.66 render -o renders/raw.mp4
ffmpeg -y -i renders/raw.mp4 -c:v copy -af loudnorm=I=-15:TP=-1.5:LRA=11 -c:a aac -b:a 192k renders/khairat-pusaka-explainer.mp4
```

Caption markup: `*teal*`, `!orange!`, `~blue~`, and ` / ` for a line break.

- Illustrations are inline SVG drawn for this project; music is synthesised (no licensed audio).
- Voiceover: `assets/voice.wav`. Its word timings (Whisper, pause-corrected) are in `tools/vo_words.json`;
  `build.py` aligns every caption word to the moment it is spoken, so a new recording only needs a new
  `vo_words.json` and matching captions.
- Font: JetBrains Mono (SIL OFL, licence in `assets/fonts/`).
