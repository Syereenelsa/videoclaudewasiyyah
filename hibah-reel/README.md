# Hibah reel: HyperFrames edit (draft)

A vertical (1080×1920) reel, "Wasiat vs Hibah: 4 perbezaan", built from a 2:51 talking-head recording and tightened to **2:34**.

## Look

The style matches the Wasiat vs Hibah infographic (`../infografik/`): a paper-white dot grid, black and yellow only, Anton headlines, Space Mono labels, and boxes with hard black drop shadows.

- **Top half:** a graphics card for each beat of the script.
- **Bottom half:** the A-roll.
- **Captions:** yellow boxes at the seam, with keywords in black.

All text sits inside the TikTok / Reels / Shorts safe area. The graphics are scaled to 0.8 and placed in x 120–888, y 288–808. Captions sit in x 120–780.

## Rebuild

```bash
python3 tools/cut.py     # needs assets/source.mp4 (original recording); writes aroll.mp4, voice.wav, words_edit.json, pieces.json
python3 tools/build.py   # writes index.html, compositions/*.html
npx --yes hyperframes@0.9.66 check
npx --yes hyperframes@0.9.66 render --workers 2 -o renders/hibah-reel.mp4
```

## How it was built

1. **Transcribe:** Whisper `medium` (Malay) with word timestamps, saved as `tools/words_raw.json`. Unclear words were re-run with a script-aware prompt. `FIX` in `cut.py` corrects them, for example magik, pusaka, pemilikan, penyerahan, dipertikaikan and bincangkan.
2. **Cut:** every pause longer than 0.30 s is removed, leaving 33 pieces. The video is resampled to a constant 30 fps (the phone recorded at 29.97 fps, which drifted). Each piece is encoded with an exact frame count so picture and voice stay in sync.
3. **Audio:** highpass 80 Hz, FFT denoise, EQ (−2.5 dB at 250 Hz, +2.5 dB at 3.2 kHz), compressor, loudness normalised to −15 LUFS. Sound effects are reused from `../wasiyyah-reel/assets/sfx`.
4. **Picture:** the same skin-soft grade as the first reel (`tools/grade.json`). Framing alternates between 1.00× and 1.13× at every cut to hide jump cuts, with a slow push-in.
5. **Scenes:** 14 cards (hook, belum, beza, empat, bab 1–4, contoh, magik, penting, lengkap, soalan, cta). Every animation is tied to a spoken word by its index in the original transcript (`{rN}` in `build.py`).

Large media (`assets/source.mp4`, `aroll.mp4`, `voice.wav`, `renders/`) is kept out of git.
