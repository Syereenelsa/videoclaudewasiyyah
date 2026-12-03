# Faham Harta · Hari 02

*5 Jenis Aset Yang Keluarga Perlu Urus Selepas Kematian* — 9:16, 1080×1920, ~98 s, gaya explainer monospace (sama seperti Hari 01 v2), diselaraskan dengan VO.

| Bahagian | Isi visual |
|---|---|
| // TAHUKAH ANDA? | Narator, rumah + tanah, cop "BUKAN INI SAHAJA", digit emas berguling ke 5 |
| // ASET 1/5 · HARTA TAK ALIH | Rumah, tanah, apartment/kondo, lot kedai · semak geran, bahagian pemilikan, baki pinjaman |
| // ASET 2/5 · KENDERAAN | Kereta & motosikal masuk · atas nama si mati · dokumen, baki pinjaman, tukar hak milik |
| // ASET 3/5 · SIMPANAN | Bank, simpanan tetap, Tabung Haji, KWSP, lain-lain · prosedur & penamaan berbeza |
| // ASET 4/5 · PELABURAN | ASB, unit amanah, saham, perniagaan · apa pelaburan, di mana rekod |
| // ASET 5/5 · BARANG BERNILAI | Emas, barang kemas, koleksi, duit dihutang, sewa, insurans/takaful · semak sijil & penamaan |
| // SENARAI ASET | Keluarga keliru (dokumen? institusi?) → senarai semak 6 item → Follow + teaser Hari 03 |

Bina semula (perlu `pip install faster-whisper` untuk langkah ASR):
```bash
python3 -I tools/asr.py assets/vo.wav assets/vo_words.json
python3 tools/vo_sync.py && python3 audio.py && node render.js 30 4
ffmpeg -y -i renders/video_silent.mp4 -i renders/audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart renders/FahamHarta_Hari02_VO.mp4
```
Teks skrin: `LINES` dalam `index.html`. Struktur setiap aset: `SECTIONS` (ikon, perkataan pencetus, senarai semak).
