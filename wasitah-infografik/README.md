# Wasitah Khairiat Pusaka: video infografik (v3)

A vertical (1080×1920) ~1:47 explainer with no voice and no music, only sound effects. It uses a dark navy look with
left-aligned captions, a highlighter sweep on keywords and a 9-part progress bar. Every line has a metaphor
illustration: a family photo frame, an iceberg, an umbrella in the rain, a maze, a battery, a balance scale, an ice cube,
a 180-dot payment grid, and a toggle switch. The on-screen script is in `../skrip/infografik-wasitah.md`.

## Build, check, render

```bash
cd wasitah-infografik
python3 tools/build.py          # writes index.html and tools/beats.json, prints the total length
npm run check
npx --yes hyperframes@0.9.66 render -q looks -o renders/raw.mp4
ffmpeg -y -i renders/raw.mp4 -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k renders/wasitah-infografik-v3.mp4
```

`renders/` stays out of git.

## Files

- `tools/build.py`: everything you would normally edit.
  - `BEATS`: one caption per beat (`*gold*`, `!red!`, `+green+` highlights), the section it starts, and the extra hold. Each beat's length comes from its word count.
  - `SCENES`: which beats share an illustration. The family frame + umbrella group runs from `real6` to `brand2`, and again in `price4`.
  - `scenes_html()`: the illustrations (inline SVG/HTML), with `bust()` / `frame()` for the family portrait.
  - `SFX_SPEC`: sound cues, tied to a beat (or a keyword's highlight time) plus an offset.
- `tools/timeline.js`: the GSAP choreography. It uses `B[beat]` / `E[beat]` (beat start/end) and `MK[beat][i]` (when keyword i is highlighted).
- `tools/page.src.html`: the page shell and CSS.
- `tools/music.py`: an optional music bed (not used in v3).

## Layout

Captions sit left-aligned at x = 120 inside the social safe area (y 288–840: x 120–888). Illustrations are centred on
x = 480 between y 620 and y 1250, so the TikTok/Reels caption and like/share overlays never cover the text.
