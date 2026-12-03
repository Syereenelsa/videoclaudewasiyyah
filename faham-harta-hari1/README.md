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

## Fail
- `index.html` – keseluruhan animasi (HTML + GSAP). Buka terus dalam browser untuk preview berulang.
- `render.js` – render bingkai dengan Playwright → `renders/video_silent.mp4` (`node render.js 30 4`).
- `audio.py` – muzik latar sintesis + SFX ikut babak → `renders/audio.wav`.
- `snap.js` – ambil still pada saat tertentu untuk semakan (`node snap.js <dir> 5 12 30`).

## Bina semula
```bash
node render.js 30 4
python3 audio.py
ffmpeg -y -i renders/video_silent.mp4 -i renders/audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart renders/FahamHarta_Hari01.mp4
```
Tukar teks: edit `#cap1`–`#cap18` (kapsyen) dan elemen scene dalam `index.html`; masa setiap babak ada dalam blok `<script>`.
Voice-over belum dimasukkan — tiap kapsyen ikut skrip asal, jadi VO boleh dirakam ikut masa jadual di atas.
