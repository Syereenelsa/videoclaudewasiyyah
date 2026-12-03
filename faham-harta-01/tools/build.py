#!/usr/bin/env python3
"""Build index.html for Faham Harta EP01 (draft preview, no recorded VO yet).

Timing comes from the voice-over phrases below. Each phrase gets an estimated
duration (SEC_PER_WORD). When the real VO is recorded, replace the estimates
with measured [start, end] times in PHRASE_TIMES and rebuild: every scene,
animation cue, caption and sound effect follows.
"""
import json, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEC_PER_WORD = 0.33
PAUSE_SCALE = 0.85

PHRASES = [
    ("s1", "Kalau esok kita tiada…", 0.5),
    ("s1", "rumah, kereta, simpanan, ASB…", 0.4),
    ("s1", "boleh ke keluarga terus ambil dan bahagikan?", 0.5),
    ("s1", "Hakikatnya, tak semudah itu.", 0.7),
    ("s2", "Sebaik seseorang meninggal dunia, harta atas namanya menjadi harta pusaka,", 0.3),
    ("s2", "tertakluk kepada hak pihak lain, seperti pemilik bersama atau pihak bank.", 0.7),
    ("s3", "Rumah masih ada.", 0.3),
    ("s3", "Kereta masih ada.", 0.3),
    ("s3", "Simpanan pun masih ada.", 0.5),
    ("s3", "Tapi waris tak boleh sewenang-wenangnya ambil atau bahagikan.", 0.7),
    ("s4", "Sebelum diagihkan, ada urusan yang mesti selesai dahulu.", 0.4),
    ("s4", "Pertama, kenal pasti semua harta dan tanggungan si mati.", 0.4),
    ("s4", "Kedua, jelaskan kos pengurusan jenazah dan hutang si mati.", 0.5),
    ("s5", "Ketiga, selesaikan tuntutan harta sepencarian, jika ada.", 0.4),
    ("s5", "Keempat, laksanakan wasiat yang sah,", 0.2),
    ("s5", "tidak melebihi satu pertiga, dan pada asasnya bukan untuk waris.", 0.7),
    ("s6", "Harta yang telah sempurna dihibahkan semasa hidup pula", 0.2),
    ("s6", "bukan lagi sebahagian daripada harta pusaka.", 0.7),
    ("s7", "Barulah baki harta dibahagikan kepada waris yang berhak mengikut hukum faraid,", 0.3),
    ("s7", "dan bahagian setiap waris bergantung pada keadaan keluarga.", 0.4),
    ("s7", "Prosesnya melalui saluran rasmi, bergantung pada jenis dan nilai harta.", 0.7),
    ("s8", "Persoalannya…", 0.5),
    ("s8", "keluarga kita tahu tak apa harta yang kita ada?", 0.4),
    ("s8", "Di mana dokumen penting disimpan?", 0.4),
    ("s8", "Siapa yang akan uruskan?", 0.6),
    ("s8", "Jangan biar harta yang dikumpul bertahun-tahun jadi beban kepada keluarga.", 0.7),
    ("s9", "Pengurusan harta bukan bermula selepas kematian.", 0.3),
    ("s9", "Ia bermula ketika kita masih hidup.", 0.5),
    ("s9", "Kenali aset. Fahami hak waris. Rancang lebih awal.", 0.5),
    ("s9", "Nak semak keadaan harta keluarga anda?", 0.3),
    ("s9", "Hubungi Elsa Advisor untuk sesi konsultasi.", 0.6),
]
# Measured times from the recorded VO (tools/vo_phrases.json): [start, end] per phrase.
# Word-level cue overrides live in tools/vo_cues.json.
_vp = pathlib.Path(__file__).resolve().parent / "vo_phrases.json"
PHRASE_TIMES = json.loads(_vp.read_text()) if _vp.exists() else None
_vc = pathlib.Path(__file__).resolve().parent / "vo_cues.json"
VO_CUES = json.loads(_vc.read_text()) if _vc.exists() else {}
VOICE = (pathlib.Path(__file__).resolve().parent.parent / "assets" / "voice.wav").exists()
VOICE_DUR = 0
if VOICE:
    import wave
    with wave.open(str(pathlib.Path(__file__).resolve().parent.parent / "assets" / "voice.wav")) as _w:
        VOICE_DUR = round(_w.getnframes() / _w.getframerate(), 2)

# ---------------------------------------------------------------- timing
P, caps = {}, []
t = 0.2
for i, (sc, text, pause) in enumerate(PHRASES):
    if PHRASE_TIMES:
        s, e = PHRASE_TIMES[i]
    else:
        n = len(text.replace("…", " ").split())
        s, e = t, t + max(0.7, n * SEC_PER_WORD)
        t = e + pause * PAUSE_SCALE
    P.setdefault(sc, []).append([round(s, 2), round(e, 2)])
    caps.append((round(s, 2), round(e, 2), text))

def p(sc, i): return P[sc][i][0]
def pe(sc, i): return P[sc][i][1]

SC = {"s1": 0.0}
SC["s2"] = p("s2", 0) - 0.3
SC["s3"] = p("s3", 0) - 0.3
SC["s45"] = p("s4", 0) - 0.3
SC["s6"] = p("s6", 0) - 0.3
SC["s7"] = p("s7", 0) - 0.3
SC["s8"] = p("s8", 0) - 0.3
SC["s9"] = p("s9", 0) - 0.3
SC["end"] = pe("s9", 4) + 0.5
TOTAL = round(SC["end"] + 3.3, 2)
order = ["s1", "s2", "s3", "s45", "s6", "s7", "s8", "s9", "end"]
SPAN = {}
for a, b in zip(order, order[1:] + [None]):
    end = SC[b] + 0.45 if b else TOTAL
    SPAN[a] = (round(SC[a], 2), round(end - SC[a], 2))

# ---------------------------------------------------------------- cues (absolute seconds)
K = {
    # S1
    "s1_w1": 0.15, "s1_w2": 0.6, "s1_dark_out": p("s1", 1) - 0.25,
    "s1_c0": p("s1", 1) + 0.0, "s1_c1": p("s1", 1) + 0.35, "s1_c2": p("s1", 1) + 0.75, "s1_c3": p("s1", 1) + 1.15,
    "s1_q": p("s1", 2), "s1_fam": p("s1", 2) + 0.25,
    "s1_qm": p("s1", 3) - 0.1, "s1_stamp": p("s1", 3) + 0.55,
    # S2
    "s2_head": SC["s2"] + 0.35, "s2_box": p("s2", 0) + 0.3,
    "s2_fly": p("s2", 0) + 1.1, "s2_label": pe("s2", 0) - 0.7,
    "s2_sub": p("s2", 1), "s2_tag1": p("s2", 1) + 1.9, "s2_tag2": p("s2", 1) + 2.8,
    # S3
    "s3_r0": p("s3", 0), "s3_r1": p("s3", 1), "s3_r2": p("s3", 2),
    "s3_chain": p("s3", 3), "s3_lock": p("s3", 3) + 0.55, "s3_txt": p("s3", 3) + 1.0,
    # S4/S5
    "s4_head": SC["s45"] + 0.35, "s4_line": SC["s45"] + 0.7,
    "s4_n1": p("s4", 1), "s4_n2": p("s4", 2),
    "s5_n3": p("s5", 0), "s5_n4": p("s5", 1), "s5_pie": p("s5", 2) + 0.2, "s5_waris": p("s5", 2) + 2.0,
    # S6
    "s6_head": SC["s6"] + 0.35, "s6_out": p("s6", 1), "s6_stamp": p("s6", 1) + 0.65, "s6_note": p("s6", 1) + 0.7,
    # S7
    "s7_unlock": SC["s7"] + 0.5, "s7_label": SC["s7"] + 0.95,
    "s7_tree": p("s7", 0) + 1.2, "s7_flow": p("s7", 0) + 2.1, "s7_faraid": pe("s7", 0) - 0.9,
    "s7_keadaan": p("s7", 1), "s7_b": p("s7", 2) - 0.1,
    # S8
    "s8_elsa": SC["s8"] + 0.35, "s8_b1": p("s8", 1), "s8_b2": p("s8", 2), "s8_drawer": p("s8", 2) + 0.3,
    "s8_b3": p("s8", 3), "s8_ban": p("s8", 4) + 0.4,
    # S9
    "s9_head": SC["s9"] + 0.35, "s9_l2": p("s9", 1), "s9_elsa": p("s9", 1) + 0.2,
    "s9_p1": p("s9", 2), "s9_p2": p("s9", 2) + 0.75, "s9_p3": p("s9", 2) + 1.6,
    "s9_cta": p("s9", 3) + 0.1,
    "end_in": SC["end"] + 0.1,
}
K.update(VO_CUES)
K = {k: round(v, 3) for k, v in K.items()}

SFX = [  # (file, cue or seconds, volume, duration)
    ("riser", 0.0, 0.18, 1.6), ("whoosh", "s1_dark_out", 0.28, 0.55),
    ("pop", "s1_c0", 0.3, 0.12), ("pop", "s1_c1", 0.3, 0.12), ("pop", "s1_c2", 0.3, 0.12), ("pop", "s1_c3", 0.3, 0.12),
    ("impact", "s1_qm", 0.32, 1.4), ("stamp", "s1_stamp", 0.45, 0.35),
    ("whoosh", SC["s2"], 0.24, 0.55), ("swish", "s2_fly", 0.24, 0.32), ("ding", "s2_label", 0.22, 1.2),
    ("pop", "s2_tag1", 0.26, 0.12), ("pop", "s2_tag2", 0.26, 0.12),
    ("whoosh", SC["s3"], 0.22, 0.55), ("tick", "s3_r0", 0.3, 0.05), ("tick", "s3_r1", 0.3, 0.05), ("tick", "s3_r2", 0.3, 0.05),
    ("swish", "s3_chain", 0.26, 0.32), ("lock", "s3_lock", 0.45, 0.5),
    ("whoosh", SC["s45"], 0.22, 0.55), ("tick", "s4_n1", 0.32, 0.05), ("tick", "s4_n2", 0.32, 0.05),
    ("tick", "s5_n3", 0.32, 0.05), ("tick", "s5_n4", 0.32, 0.05), ("swish", "s5_pie", 0.22, 0.32),
    ("whoosh", SC["s6"], 0.22, 0.55), ("swish", "s6_out", 0.26, 0.32), ("stamp", "s6_stamp", 0.45, 0.35),
    ("whoosh", SC["s7"], 0.22, 0.55), ("lock", "s7_unlock", 0.3, 0.5), ("pop", "s7_tree", 0.26, 0.12),
    ("swish", "s7_b", 0.24, 0.32),
    ("whoosh", SC["s8"], 0.22, 0.55), ("pop", "s8_b1", 0.26, 0.12), ("pop", "s8_b2", 0.26, 0.12), ("pop", "s8_b3", 0.26, 0.12),
    ("impact", "s8_ban", 0.24, 1.4),
    ("whoosh", SC["s9"], 0.22, 0.55), ("pop", "s9_p1", 0.26, 0.12), ("pop", "s9_p2", 0.26, 0.12), ("pop", "s9_p3", 0.26, 0.12),
    ("ding", "s9_cta", 0.24, 1.2), ("riser", SC["end"] - 1.2, 0.14, 1.6),
]

def cue(x): return K[x] if isinstance(x, str) else round(x, 3)

# ---------------------------------------------------------------- html pieces
# On-screen VO captions. Off for the final: the infographic text already carries the key words.
SHOW_CAPTIONS = False
cap_html = "" if not SHOW_CAPTIONS else "\n".join(
    f'        <div class="cap" id="cap{i}"><span>{html.escape(txt)}</span></div>'
    for i, (s, e, txt) in enumerate(caps)
)
cap_js = json.dumps([[s, e] for s, e, _ in caps] if SHOW_CAPTIONS else [])
sfx_html = "\n".join(
    f'      <audio id="sfx{i:02d}" class="clip" src="assets/sfx/{f}.wav" data-start="{cue(c)}" data-duration="{d}" '
    f'data-volume="{v}" data-audio-group="sfx" data-track-index="{4 + i % 2}"></audio>'
    for i, (f, c, v, d) in enumerate(SFX)
)

def scene_attrs(k):
    s, d = SPAN[k]
    return f'class="clip scene" data-start="{s}" data-duration="{d}" data-track-index="2"'

tpl = (ROOT / "tools" / "template.html").read_text()
out = (tpl.replace("%%TOTAL%%", str(TOTAL))
          .replace("%%CAPS%%", cap_html)
          .replace("%%CAPJS%%", cap_js)
          .replace("%%K%%", json.dumps(K))
          .replace("%%SFX%%", sfx_html)
          .replace("%%VOICE%%", f'<audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{VOICE_DUR}" data-volume="1" data-track-index="1"></audio>' if VOICE else ""))
for k in order:
    out = out.replace(f"%%A_{k}%%", scene_attrs(k))
    out = out.replace(f"%%S_{k}%%", str(SPAN[k][0]))
    out = out.replace(f"%%E_{k}%%", str(round(SPAN[k][0] + SPAN[k][1], 2)))
assert "%%" not in out, [l for l in out.splitlines() if "%%" in l][:5]
(ROOT / "index.html").write_text(out)
print("total", TOTAL)
for k in order: print(k, SPAN[k])
