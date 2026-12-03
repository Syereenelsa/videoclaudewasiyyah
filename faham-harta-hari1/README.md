# Faham Harta · Hari 01

Video infografik 9:16 (1080×1920, 82 s, 30 fps) untuk siri **Faham Harta – 1 Minit Ilmu Aset & Pusaka** (Elsa Advisor).
Topik: *Apa Sebenarnya Berlaku Kepada Harta Kita Apabila Meninggal Dunia?*

| Scene | Masa | Isi |
|---|---|---|
| 1 Hook | 0–10.6 s | Bayangkan… rumah, kereta, simpanan, ASB → skrin gelap, "?" → kad tajuk |
| 2 Harta pusaka | 10.6–21.4 s | Aset masuk peti HARTA PUSAKA, "masih ada", waris datang, kunci jatuh |
| 3 4 perkara | 21.4–40.5 s | Kenal pasti harta, hutang, harta sepencarian, hibah/wasiat sah |
| 4 Waris & faraid | 40.5–54.5 s | Carta waris, carta pai baki harta (ilustrasi), cop pentadbiran |
| 5 Realiti | 54.5–68.8 s | 3 soalan kepada penonton, "jangan bebankan keluarga" |
| 6 CTA | 68.8–82 s | Bermula ketika masih hidup, 3 langkah, kad akhir Elsa Advisor + teaser Hari 02 |

## Versi
- **v2 (semasa) – `index.html`**: gaya "explainer monospace" — latar putih kelabu, fon JetBrains Mono, ayat keluar perkataan demi perkataan dengan kata kunci berwarna (emas/teal/merah), label `// 01 · BAHAGIAN`, odometer RM, karakter kartun flat dengan ekspresi muka, senarai bertanda ✓ dan bar bertindan.
- **v1 – `v1-emerald.html`**: gaya kad emerald/burgundy dengan kapsyen bawah (`audio.py` kini ikut masa v2).

## Fail
- `index.html` – keseluruhan animasi (HTML + GSAP). Buka terus dalam browser untuk preview berulang. Teks skrip ada dalam senarai `LINES` (`{g:..}` emas, `{t:..}` teal, `{r:..}` merah).
- `render.js` – render bingkai dengan Playwright → `renders/video_silent.mp4` (`node render.js 30 4`).
- `audio.py` – muzik latar sintesis + SFX ikut babak → `renders/audio.wav`.
- `snap.js` – ambil still pada saat tertentu untuk semakan (`node snap.js <dir> 5 12 30`).

## Bina semula
```bash
node render.js 30 4
python3 audio.py
ffmpeg -y -i renders/video_silent.mp4 -i renders/audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart renders/FahamHarta_Hari01_v2.mp4
```
Tukar teks: edit `LINES` dalam `index.html`; masa visual setiap babak ada dalam blok timeline di bawahnya.
Voice-over belum dimasukkan — tiap kapsyen ikut skrip asal, jadi VO boleh dirakam ikut masa jadual di atas.

## Voice-over (VO)
- `assets/vo_hari01.wav` – suara VO; `assets/vo_words.json` – cap masa setiap perkataan (Whisper, `tools/asr.py`).
- `tools/vo_sync.py` – padankan setiap perkataan di skrin dengan perkataan yang disebut → `vo_sync.js` (peta masa video → masa animasi). `index.html` guna peta ini secara automatik; padam `vo_sync.js` untuk kembali ke masa asal tanpa VO.
- `audio.py` – bila `vo_sync.js` ada: VO + muzik yang diperlahankan bila ada suara (ducking) + SFX ikut masa baharu.

Tukar VO baharu:
```bash
python3 -I tools/asr.py assets/vo_hari01.wav assets/vo_words.json   # perlu: pip install faster-whisper
python3 tools/vo_sync.py && python3 audio.py && node render.js 30 4
ffmpeg -y -i renders/video_silent.mp4 -i renders/audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart renders/FahamHarta_Hari01_VO.mp4
```
