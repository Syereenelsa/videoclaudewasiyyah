# Hibah anim: animated infographic reel (draft)

"Wasiat vs Hibah: 4 perbezaan", 1080×1920, 2:34. It has no on-camera footage and is 100% animated infographics.

- **Voice-over:** the cleaned and tightened voice track from `../hibah-reel` (`assets/voice.wav`, not in git).
- **Kinetic text:** a mono font, revealed word by word in sync with the voice. Keywords are coloured: gold for hibah, harta and aset; indigo for wasiat; green for good outcomes; red for warnings.
- **Illustrations:** flat pastel people, a house, documents (Surat Wasiat / Surat Hibah), gifts, pills and stamps. All are drawn as inline SVG/CSS in `tools/build.py`, with no images. Each moves in on the spoken word it belongs to (`{rN}` = original transcript word index).
- **Scenes:** 00 mitos, 4 perbezaan, 01 bila berkuat kuasa, 02 kepada siapa, 03 berapa banyak, 04 proses pusaka, 05 contoh Encik Ali, 06 hibah bukan magik, 07 wasiat tetap penting, 08 kesimpulan, 09 yang penting tahu, 10 komen HIBAH.

## Rebuild

```bash
cp ../hibah-reel/assets/voice.wav assets/   # produced by ../hibah-reel/tools/cut.py
python3 tools/build.py
npx --yes hyperframes@0.9.66 check
npx --yes hyperframes@0.9.66 render --workers 2 -o renders/hibah-anim.mp4
```

To make a silent version (text and sound effects only), drop the `<audio id="voice">` line in `build.py`, or set its `data-volume` to 0.
