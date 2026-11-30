# Wasitah Khairiat Pusaka: video infografik

A vertical (1080×1920) 1:31.5 motion infographic with no voice: text, icons, a synthesised music bed and sound effects.
It is based on the script in `../skrip/atikah-pusaka-wasitah.md`, reworded and reordered (new hook). The on-screen script is in
`../skrip/infografik-wasitah.md`.

## Build, check, render

```bash
cd wasitah-infografik
python3 tools/music.py assets/music.wav 91.5
ffmpeg -y -i assets/music.wav -af loudnorm=I=-18:TP=-2:LRA=11 -ar 44100 assets/music_n.wav && mv assets/music_n.wav assets/music.wav
python3 tools/build.py          # writes index.html from tools/index.src.html
npm run check
npx --yes hyperframes@0.9.66 render -q looks -o renders/wasitah-infografik.mp4
```

`assets/music.wav` and `renders/` stay out of git. The music script is deterministic, so the first command rebuilds the same file.

## Files

- `tools/index.src.html`: the source for all 10 scenes (layout, CSS, GSAP timeline). Edit this, not `index.html`.
- `tools/build.py`: scene start times (`SCENES`, `BEN`), total length (`DUR`), icon set, and the sound-effect cue list (times relative to each scene). To retime a scene, change `SCENES`, and everything inside it moves with it.
- `tools/music.py`: a calm 92 BPM music bed (pad, bell arpeggio, bass, shaker), synthesised with no samples.
- `assets/sfx/`: sound effects, reused from `../wasiyyah-reel`.
- `assets/fonts/Montserrat.ttf`: Montserrat variable font (SIL Open Font License).

## Layout rules

Everything is left-aligned at x = 120 inside the safe area shared by TikTok, Reels and Shorts:
y 288–840 → x 120–888; y 840–1248 → x 120–780 (this clears the like/comment/share rail). The lower third has only the
decorative motif, so the caption and username overlay never cover text.
