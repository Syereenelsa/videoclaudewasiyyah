# Faham Harta · EP01: draft preview (HyperFrames)

Vertical 1080×1920 animated infographic for **"Apa sebenarnya berlaku kepada harta kita apabila meninggal dunia?"**.
Script and storyboard: [`../skrip/hari-01-apa-berlaku-kepada-harta.md`](../skrip/hari-01-apa-berlaku-kepada-harta.md).

## Status: DRAF

- **No voice-over yet.** Timing is estimated at 0.33 s per word. The VO lines appear as on-screen captions so the pacing can be reviewed.
- Sound: synthesized SFX only (copied from `wasiyyah-reel/assets/sfx`). No music.
- Length: ±85.6 s (9 scenes + end card).

## Rebuild

```bash
python3 tools/build.py          # writes index.html from tools/template.html
npx --yes hyperframes@0.9.66 check
npx --yes hyperframes@0.9.66 snapshot --at 1,7.7,20,31
npx --yes hyperframes@0.9.66 render -q draft -o renders/faham-harta-ep01-draf.mp4
```

## After recording the VO

1. Put the file at `assets/voice.wav`.
2. Transcribe it with word timestamps and fill `PHRASE_TIMES` in `tools/build.py` with the measured `[start, end]` of each phrase (same order as `PHRASES`).
3. Add `<audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="…" data-volume="1">` to the template.
4. Rebuild. Scenes, animation cues, captions and SFX all follow the phrase times.

## Files

- `tools/template.html`: layout, icon library (inline SVG symbols), GSAP timeline
- `tools/build.py`: phrase timing, scene spans, cue times, captions, SFX placement
- `index.html`: generated, do not edit by hand
