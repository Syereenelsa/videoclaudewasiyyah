# Faham Harta – 1 Minit Ilmu Aset & Pusaka (Elsa Advisor)

Siri video infografik harian 9:16. Sumber: chat perancangan pengguna (bank idea 30 hari).

## Senarai 30 hari
| Hari | Tajuk | Status |
|---|---|---|
| 1 | Apa sebenarnya berlaku kepada harta kita apabila meninggal dunia? | ✅ `faham-harta-hari1/` |
| 2 | 5 jenis aset yang keluarga perlu urus selepas kematian | ✅ `faham-harta-hari2/` |
| 3 | Kenapa akaun bank si mati tidak boleh terus digunakan? | ✅ `faham-harta-hari3/` |
| 4 | Rumah masih ada loan, apa berlaku apabila pemilik meninggal? | ✅ `faham-harta-hari4/` |
| 5 | Adakah semua harta si mati terus dibahagikan kepada waris? | ✅ `faham-harta-hari5/` |
| 6 | Apa beza harta pusaka, harta sepencarian dan harta hibah? | ✅ `faham-harta-hari6/` |
| 7 | 3 kesilapan orang ramai dalam merancang harta | ✅ `faham-harta-hari7/` |
| 8 | Faraid: Kenapa bahagian waris tidak semestinya sama? | ✅ `faham-harta-hari8/` |
| 9 | Adakah isteri hanya dapat 1/8 daripada harta suami? | ✅ `faham-harta-hari9/` |
| 10 | Anak perempuan sahaja: Bagaimana pembahagian pusaka? | ✅ `faham-harta-hari10/` |
| 11 | Bolehkah ibu bapa tidak memberikan harta kepada salah seorang anak melalui wasiat? | ✅ `faham-harta-hari11/` |
| 12 | Wasiat bolehkah diberikan kepada anak sendiri? | 🟡 draf `faham-harta-hari12/` |
| 13 | Kenapa wasiat biasanya terhad kepada 1/3? | 🟡 draf `faham-harta-hari13/` |
| 14 | Siapa sebenarnya yang layak menjadi pentadbir pusaka? | 🟡 draf `faham-harta-hari14/` |
| 15 | Apa beza hibah dengan wasiat? | 🟡 draf `faham-harta-hari15/` |
| 16 | Bolehkah rumah yang masih ada loan dibuat hibah? | 🟡 draf `faham-harta-hari16/` |
| 17 | Kalau dah ada penama, masih perlu hibah? | 🟡 draf `faham-harta-hari17/` |
| 18 | Hibah rumah kepada isteri: Apa yang perlu difahami? | 🟡 draf `faham-harta-hari18/` |
| 19 | Bolehkah hibah dibatalkan? | 🟡 draf `faham-harta-hari19/` |
| 20 | Apa itu hibah bersyarat? | 🟡 draf `faham-harta-hari20/` |
| 21 | Hibah takaful: Bagaimana ia membantu penerima manfaat? | 🟡 draf `faham-harta-hari21/` |
| 22 | Suami isteri sama-sama bayar rumah. Siapa sebenarnya pemilik? | 🟡 draf `faham-harta-hari22/` |
| 23 | Kalau meninggal tanpa anak, siapa waris kita? | 🟡 draf `faham-harta-hari23/` |
| 24 | Harta atas nama suami, bolehkah isteri terus memilikinya? | 🟡 draf `faham-harta-hari24/` |
| 25 | Kenapa keluarga boleh bergaduh kerana harta pusaka? | 🟡 draf `faham-harta-hari25/` |
| 26 | Ada 3 buah rumah, adakah semua akan dibahagikan secara sama rata? | 🟡 draf `faham-harta-hari26/` |
| 27 | Bila masa terbaik untuk mula merancang harta? | 🟡 draf `faham-harta-hari27/` |
| 28 | Adakah orang muda juga perlu buat hibah? | 🟡 draf `faham-harta-hari28/` |
| 29 | 5 dokumen penting yang keluarga patut tahu lokasi penyimpanannya | 🟡 draf `faham-harta-hari29/` |
| 30 | Kalau esok kita tiada, adakah keluarga tahu apa yang perlu dilakukan? | 🟡 draf `faham-harta-hari30/` |

## Format bergilir (supaya tak bosan)
- **A – Faham Warisan**: tajuk besar, fakta ringkas, diagram, carta, rumusan (faraid, wasiat, hibah, pentadbiran).
- **B – Kisah Sebuah Keluarga**: situasi keluarga beranimasi (awareness, emosi).
- **C – Betul atau Salah?**: mitos → fakta (penama, hibah, faraid, wasiat, rumah loan).
- **D – Bagaimana Prosesnya?**: flowchart bernombor (urusan pusaka, dokumen, tuntutan).

## Gaya visual (tetap) — ikut video rujukan pengguna
Latar putih kelabu + cahaya ungu lembut; fon JetBrains Mono tebal; ayat keluar perkataan demi perkataan
dengan kata kunci `{g:emas}` `{t:teal}` `{r:merah}`; label `// BAHAGIAN` di atas; karakter flat dengan ekspresi
(happy/neutral/worried) atas bayang lantai; baris senarai ✓, kotak garis putus, cop merah, odometer/digit emas.
Templat: `faham-harta-hari2/` (struktur `LINES` + `SECTIONS`).
**Watermark wajib (semua video):** `#wm` = `@elsaadvisor · 019-660 5789` (30px, tebal, #8A90A2, top 1466px) — jangan buang, untuk elak video ditiru.

## Aliran kerja harian
1. Skrip VO (blok satu perenggan, sedia copy-paste, 75–95 s, BM santai) — teks skrin = teks VO.
2. Video draf dengan masa anggaran (tanpa VO) → hantar.
3. Pengguna hantar VO → `tools/asr.py` → `tools/vo_sync.py` → `audio.py` → `render.js` → hantar video akhir.

## Prinsip ketepatan
Tiada angka faraid khusus melainkan kes jelas & betul; sertakan nota kecil "*tertakluk keadaan waris / prosedur institusi".
CTA berbentuk pendidikan (tiada promosi harga). Teaser hari seterusnya di kad akhir.
