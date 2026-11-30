# Wasitah Khairiat Pusaka: video infografik (v2)

A vertical (1080×1920) ~1:44 illustrated explainer with no voice. Captions appear word by word with coloured keywords,
and every line has a flat illustration that reacts to it (characters, stamps, vault, coin jar, rolling price, a toggle and
Save/Follow buttons pressed by a cursor). Music is synthesised and the sound effects are reused from `../wasiyyah-reel`.
The on-screen script is in `../skrip/infografik-wasitah.md`.

## Build, check, render

```bash
cd wasitah-infografik
python3 tools/build.py                       # writes index.html and tools/beats.json (prints the total length)
python3 tools/music.py assets/music.wav 104.25   # use the length build.py printed
ffmpeg -y -i assets/music.wav -af loudnorm=I=-18:TP=-2:LRA=11 -ar 44100 assets/music_n.wav && mv assets/music_n.wav assets/music.wav
npm run check
npx --yes hyperframes@0.9.66 render -q looks -o renders/raw.mp4
ffmpeg -y -i renders/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k renders/wasitah-infografik-v2.mp4
```

`assets/music.wav` and `renders/` stay out of git. The music script is deterministic.

## Files

- `tools/build.py`: everything you would normally edit.
  - `BEATS`: one caption per beat (`*gold*`, `!red!`, `+green+`), section tag, extra hold. Each beat's length comes from its word count, so editing a caption retimes the video by itself.
  - `SCENES`: which beats share an illustration.
  - `scenes_html()`: the illustrations (inline SVG/HTML), with `person()` for characters.
  - `SFX_SPEC`: sound cues, tied to a beat and a word index.
- `tools/timeline.js`: the GSAP choreography. It uses `B[beat]` / `E[beat]` (beat start/end) and `wt(beat, wordIndex)` (when a word appears).
- `tools/page.src.html`: the page shell and CSS.
- `tools/music.py`: a calm 92 BPM music bed.

## Layout

Captions sit centred on x = 480 inside the social safe area (y 288–840: x 120–888). Illustrations are drawn on a stage
centred on x = 480 and scaled 1.24×, so the lower part of the frame is used without putting captions under the
TikTok/Reels caption and like/share overlays.
