# Khairat Pusaka reel (motion graphics, 50 s)

A vertical (1080×1920, 30 fps) reel for **Khairat Pusaka** by Wasiyyah Berhad. It rebuilds the earlier
90 s slide video, which had no sound and slow fades, as a 50 s cut timed to the music.

## Scenes (120 BPM, one bar = 2 s)

| Time | Scene | Key motion |
|---|---|---|
| 0–4 s | Hook: harta arwah **TAK BOLEH** terus diguna waris | slam + shake + speed lines |
| 4–10 s | Lock + **RM66.6 BILION** counter, harta **BEKU** | count-up, impact, frost |
| 10–18 s | Proses biasa: 5 steps | cards fly in, month counter, **1 TAHUN+** stamp |
| 18–22 s | Kenapa ramai tersangkut? | three X cards slam in |
| 22–28 s | Ada cara yang lebih mudah → **KHAIRAT PUSAKA** | music drop, flash, rays, confetti |
| 28–34 s | Dengan Khairat Pusaka: 3 steps, phone rings | Surat Kuasa Tadbir + Perintah Pembahagian, “Hanya 1 panggilan” |
| 34–38 s | Waris TAK PERLU lagi | items struck through |
| 38–44 s | Caj serendah RM30 / RM65 / RM85 | card flips + count-ups |
| 44–50 s | CTA: Contact Advisor Elsa, 019-660 5789 | pulsing phone pill |

## Commands

```bash
cd khairat-pusaka-reel
npx hyperframes@0.9.66 preview --background   # preview
npx hyperframes@0.9.66 render -o renders/khairat-pusaka-reel.mp4
python3 tools/music.py   # writes assets/music_raw.wav + assets/sfx/ring.wav
# then: ffmpeg -i assets/music_raw.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 assets/music.wav
```

- Music is synthesised by `tools/music.py` (no licensed tracks): tense minor groove up to 22 s, a build, then a bright drop at 24 s on the brand reveal.
- Sound effects are reused from `../wasiyyah-reel/assets/sfx`, plus the synthesised phone ring.
- Fonts: Inter Display (SIL OFL, licence in `assets/fonts/`).
