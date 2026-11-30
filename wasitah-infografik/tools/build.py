"""Build index.html (v2: illustrated, kinetic-caption infographic).

- BEATS: one caption per beat. Words appear one by one; beat length comes from the word count.
- Scenes group beats; each scene's illustration is drawn here as inline SVG/HTML.
- tools/timeline.js animates everything using the beat times B[key] / E[key] injected below.
Run: python3 tools/build.py
"""
import json
import re
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- beats
# (key, tag or None, caption, extra hold seconds)
# Caption markup: *gold*  !red!  +green+
BEATS = [
    ("hook1", "01 · SOALAN", "Kalau *esok* awak tiada…", 0.4),
    ("hook2", None, "Siapa yang akan uruskan *harta* awak?", 0.9),
    ("real1", "02 · REALITI", "Ramai sangka pusaka cuma soal *harta*.", 0.3),
    ("real2", None, "Hakikatnya, menguruskannya !bukan mudah!.", 0.5),
    ("real3", None, "Dokumen perlu *disusun*,", 0.2),
    ("real4", None, "pelbagai pihak perlu *dihubungi*,", 0.2),
    ("real5", None, "dan ada proses !mahkamah! perlu dilalui.", 0.3),
    ("real6", None, "Semuanya berlaku ketika keluarga !masih berduka!.", 0.8),
    ("brand1", "03 · PENYELESAIAN", "Di sinilah *Wasitah Khairiat Pusaka* membantu,", 0.6),
    ("brand2", None, "dari mula +hingga selesai+.", 0.9),
    ("beza1", "04 · BEZANYA", "Ia dirancang semasa awak *masih hidup*.", 0.5),
    ("beza2", None, "Keputusan, dokumen dan dana +siap awal+.", 1.0),
    ("beza3", None, "Keluarga tak perlu !meraba-raba! nanti.", 1.1),
    ("m0", "05 · 6 MANFAAT", "Ada *6 manfaat* utama, ikut pakej awak:", 1.0),
    ("m1", "MANFAAT 1/6", "*Sesi penerangan pusaka*, supaya keluarga tahu apa perlu dibuat.", 0.6),
    ("m2", "MANFAAT 2/6", "*Khairiat kematian*, untuk ringankan kos awal keluarga.", 0.9),
    ("m3", "MANFAAT 3/6", "*Peruntukan pusaka*: dana khas tampung kos urus pusaka.", 1.0),
    ("m4", "MANFAAT 4/6", "*Bilik kebal*: dokumen disimpan selamat, awak dapat +salinan+.", 0.9),
    ("m5", "MANFAAT 5 & 6", "*Dokumen wasi* dan *wasiat* disediakan +PERCUMA+.", 1.0),
    ("sum1", "06 · RINGKASAN", "Semuanya dalam *satu pelan*:", 4.2),
    ("why1", "07 · KENAPA", "Ia lindungi keluarga dari *dua sisi*:", 0.3),
    ("why2", None, "*dokumen* dan *kewangan*.", 1.0),
    ("why3", None, "Risiko harta !terbeku! pun +berkurang+.", 1.2),
    ("price1", "08 · HARGA", "Harga bermula *RM32.40* sebulan,", 1.0),
    ("price2", None, "untuk tempoh *180 bulan*.", 0.6),
    ("price3", None, "Meninggal awal? !Baki bayaran! tak perlu dihabiskan,", 1.0),
    ("price4", None, "dan perlindungan +tetap berjalan+.", 1.0),
    ("cta1", "09 · MULAKAN", "Lebih baik +rancang awal+ daripada !menyesal!.", 1.4),
    ("cta2", None, "Mulakan hari ini bersama *Syarikat Wasiyyah Berhad*.", 0.8),
    ("cta3", None, "*Save* & *Follow* untuk lebih banyak info pusaka.", 3.2),
]
WORD_GAP = 0.16  # seconds between words appearing

# (beat, word index or None, offset s, sound, volume)
SFX_SPEC = [
    ("hook1", None, 0.05, "pop", 0.22),
    ("hook2", None, 0.15, "swish", 0.2), ("hook2", 1, 0.0, "pop", 0.28), ("hook2", 3, 0.0, "pop", 0.28), ("hook2", 4, 0.1, "pop", 0.28),
    ("real1", None, 0.55, "impact", 0.22),
    ("real2", 1, 0.36, "stamp", 0.45),
    ("real3", 0, 0.1, "pop", 0.28), ("real4", None, 0.15, "pop", 0.28), ("real4", None, 0.6, "tick", 0.2), ("real5", 3, 0.0, "pop", 0.28),
    ("real6", None, 0.2, "swish", 0.18),
    ("brand1", None, 0.25, "impact", 0.28), ("brand1", None, 0.35, "ding", 0.22), ("brand1", None, 1.1, "pop", 0.2),
    ("brand2", None, 0.3, "swish", 0.16), ("brand2", None, 1.3, "ding", 0.24),
    ("beza1", None, 0.1, "pop", 0.26), ("beza1", None, 0.3, "clock", 0.12), ("beza1", 5, 0.0, "pop", 0.24),
    ("beza2", 0, 0.2, "tick", 0.32), ("beza2", 1, 0.2, "tick", 0.32), ("beza2", 3, 0.2, "tick", 0.32),
    ("beza3", None, 0.4, "pop", 0.2), ("beza3", 3, 0.42, "stamp", 0.38),
    ("m0", None, 0.1, "pop", 0.3),
] + [("m0", None, 0.6 + 0.15 * k, "tick", 0.22) for k in range(6)] + [
    ("m0", 4, 0.0, "ding", 0.2),
    ("m1", None, 0.1, "pop", 0.26), ("m1", None, 1.7, "ding", 0.22), ("m1", 4, 0.0, "swish", 0.16),
    ("m2", 2, 0.45, "impact", 0.2), ("m2", 3, 0.35, "swish", 0.2), ("m2", 3, 0.8, "pop", 0.24),
] + [("m3", 2, 0.4 + 0.4 * k, "tick", 0.32) for k in range(3)] + [
    ("m3", 5, 0.0, "pop", 0.24),
    ("m4", None, 0.4, "lock", 0.3), ("m4", 6, 0.0, "swish", 0.2), ("m4", 7, 0.2, "pop", 0.24),
    ("m5", 0, 0.3, "pop", 0.26), ("m5", 3, 0.3, "pop", 0.26), ("m5", 5, 0.52, "stamp", 0.45),
] + [("sum1", None, 1.0 + 0.5 * k, "pop", 0.26) for k in range(6)] + [
    ("sum1", None, 4.0, "ding", 0.22),
    ("why1", None, 0.2, "pop", 0.3), ("why2", 0, 0.0, "swish", 0.2), ("why2", 2, 0.0, "swish", 0.2), ("why2", 2, 0.7, "ding", 0.2),
    ("why3", 2, 0.2, "stamp", 0.24), ("why3", 4, 0.2, "whoosh", 0.18), ("why3", 4, 0.5, "lock", 0.26), ("why3", 4, 0.6, "ding", 0.22),
    ("price1", 2, -0.1, "clock", 0.16), ("price1", 3, 0.4, "cash", 0.3),
    ("price2", None, 0.2, "pop", 0.28), ("price2", 3, 0.3, "pop", 0.22),
    ("price3", None, 0.35, "swish", 0.18), ("price3", 4, 0.1, "stamp", 0.3), ("price3", 5, 0.33, "stamp", 0.4),
    ("price4", None, 0.2, "ding", 0.25), ("price4", None, 0.55, "pop", 0.2),
    ("cta1", 5, 0.45, "tick", 0.4), ("cta1", 5, 0.5, "pop", 0.3),
    ("cta2", None, 0.2, "impact", 0.24), ("cta2", None, 0.25, "ding", 0.22),
    ("cta3", 0, 0.5, "tick", 0.4), ("cta3", 0, 0.55, "ding", 0.2), ("cta3", 2, 0.7, "tick", 0.4), ("cta3", 2, 0.75, "ding", 0.2),
]

# scene -> first and last beat
SCENES = [
    ("s1", "hook1", "hook2"), ("s2", "real1", "real6"), ("s3", "brand1", "brand2"), ("s4", "beza1", "beza3"),
    ("s5", "m0", "m0"), ("s6", "m1", "m5"), ("s7", "sum1", "sum1"), ("s8", "why1", "why3"),
    ("s9", "price1", "price4"), ("s10", "cta1", "cta3"),
]

# ---------------------------------------------------------------- palette
NAVY = "#17325E"
NAVY2 = "#22467F"
GOLD = "#E3A33A"
GOLD2 = "#F3CB6B"
GREEN = "#2E9E73"
RED = "#D9473A"
BLUE = "#4D7EDB"
CREAM = "#FFF5DF"
SKIN = "#F2C9A0"
GREY = "#C9D1DE"

# ---------------------------------------------------------------- icons (24x24 stroke)
ICON = {
    "check": '<path d="M20 6L9 17l-5-5"/>',
    "x": '<path d="M18 6L6 18"/><path d="M6 6l12 12"/>',
    "board": '<rect x="2" y="3" width="20" height="13" rx="2"/><path d="M12 16v4"/><path d="M8 21h8"/><path d="M6 8h6"/><path d="M6 11h9"/>',
    "heart": '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>',
    "coins": '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="M16.71 13.88l.7.71-2.82 2.82"/>',
    "vault": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="12" cy="12" r="4.5"/><path d="M12 7.5v1.5M12 15v1.5M7.5 12H9M15 12h1.5"/>',
    "usercheck": '<path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><path d="M17 11l2 2 4-4"/>',
    "scroll": '<path d="M8 21h12a2 2 0 0 0 2-2v-2H10v2a2 2 0 1 1-4 0V5a2 2 0 1 0-4 0v3h4"/><path d="M19 17V5a2 2 0 0 0-2-2H4"/><path d="M15 8h-5"/><path d="M15 12h-5"/>',
    "help": '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
    "bookmark": '<path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>',
    "userplus": '<path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><path d="M20 8v6"/><path d="M23 11h-6"/>',
    "down": '<path d="M12 5v14"/><path d="M19 12l-7 7-7-7"/>',
    "arrow": '<path d="M5 12h14"/><path d="M12 5l7 7-7 7"/>',
    "snow": '<path d="M2 12h20"/><path d="M12 2v20"/><path d="M20 16l-4-4 4-4"/><path d="M4 8l4 4-4 4"/><path d="M16 4l-4 4-4-4"/><path d="M8 20l4-4 4 4"/>',
}


def ico(name, size, color, w=2.4):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')


# ---------------------------------------------------------------- illustrations
def person(kind, cid, w, x, y, wave=False, mood="sad"):
    """Flat character. viewBox 100x220. kind: mom, girl, boy, atuk, host."""
    shirt = {"mom": "#E8D3B6", "girl": "#F4C95D", "boy": BLUE, "atuk": "#2F8A86", "host": GOLD}[kind]
    hij = {"mom": "#2F6F8F", "girl": "#E79BB1", "host": NAVY}.get(kind)
    legs = {"boy": NAVY, "atuk": "#6B4E37"}.get(kind, NAVY2)
    p = []
    p.append(f'<rect x="33" y="150" width="13" height="58" rx="6" fill="{legs}"/><rect x="54" y="150" width="13" height="58" rx="6" fill="{legs}"/>')
    p.append(f'<rect x="22" y="88" width="56" height="74" rx="16" fill="{shirt}"/>')
    if kind == "host":
        p.append(f'<path d="M50 92 L40 160 L60 160 Z" fill="#FFFFFF" opacity=".9"/><rect x="45" y="118" width="10" height="14" rx="2" fill="{NAVY}"/>')
    # back arm
    p.append(f'<rect x="16" y="94" width="12" height="52" rx="6" fill="{shirt}" opacity=".8"/>')
    if hij:
        p.append(f'<circle cx="50" cy="52" r="31" fill="{hij}"/><path d="M19 58 Q50 112 81 58 L82 96 Q50 112 18 96 Z" fill="{hij}"/>')
        p.append(f'<circle cx="50" cy="55" r="20" fill="{SKIN}"/>')
    else:
        p.append(f'<circle cx="50" cy="54" r="24" fill="{SKIN}"/>')
        if kind == "boy":
            p.append('<path d="M26 50 Q28 26 50 26 Q72 26 74 50 Q64 38 50 40 Q36 38 26 50 Z" fill="#3B2A20"/>')
        if kind == "atuk":
            p.append('<rect x="31" y="24" width="38" height="14" rx="5" fill="#FFFFFF"/>')
            p.append('<path d="M34 62 Q50 92 66 62 Q60 72 50 72 Q40 72 34 62 Z" fill="#F4F4F4"/>')
    p.append(f'<circle cx="43" cy="53" r="2.6" fill="{NAVY}"/><circle cx="57" cy="53" r="2.6" fill="{NAVY}"/>')
    p.append('<circle cx="39" cy="61" r="3.2" fill="#F29C9C" opacity=".55"/><circle cx="61" cy="61" r="3.2" fill="#F29C9C" opacity=".55"/>')
    hs = 1 if mood == "happy" else 0
    p.append(f'<path class="m-happy" opacity="{hs}" d="M43 63 Q50 70 57 63" fill="none" stroke="{NAVY}" stroke-width="2.6" stroke-linecap="round"/>')
    p.append(f'<path class="m-sad" opacity="{1 - hs}" d="M43 67 Q50 61 57 67" fill="none" stroke="{NAVY}" stroke-width="2.6" stroke-linecap="round"/>')
    if wave:
        p.append(f'<g class="arm"><rect x="72" y="70" width="12" height="40" rx="6" fill="{shirt}" transform="rotate(30 78 106)"/>'
                 f'<circle cx="97" cy="68" r="7" fill="{SKIN}"/></g>')
    else:
        p.append(f'<rect x="72" y="94" width="12" height="52" rx="6" fill="{shirt}"/>')
    h = round(w * 2.2)
    svg = f'<svg viewBox="0 0 100 220" width="{w}" height="{h}">{"".join(p)}</svg>'
    return f'<div class="abs person" id="{cid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{svg}</div>'


def box(cid, x, y, w, h, inner, cls="", style=""):
    ign = " data-layout-ignore" if inner.startswith("<svg") else ""
    return f'<div class="abs {cls}" id="{cid}"{ign} style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}">{inner}</div>'


HOUSE = (f'<svg viewBox="0 0 200 170" width="100%" height="100%"><rect x="140" y="30" width="18" height="40" fill="#A33A2F"/>'
         f'<path d="M100 10 L190 80 L10 80 Z" fill="{RED}"/><rect x="28" y="78" width="144" height="86" rx="4" fill="{CREAM}"/>'
         f'<rect x="86" y="108" width="28" height="56" rx="3" fill="{GREEN}"/><circle cx="108" cy="137" r="2.4" fill="{CREAM}"/>'
         f'<rect x="42" y="96" width="30" height="26" rx="3" fill="{GOLD2}"/><rect x="128" y="96" width="30" height="26" rx="3" fill="{GOLD2}"/></svg>')
CAR = (f'<svg viewBox="0 0 200 110" width="100%" height="100%"><path d="M50 22 Q56 8 74 8 H126 Q142 8 150 22 L162 44 H50 Z" fill="{BLUE}"/>'
       f'<rect x="64" y="16" width="30" height="24" rx="5" fill="#DDE8FA"/><rect x="104" y="16" width="34" height="24" rx="5" fill="#DDE8FA"/>'
       f'<rect x="14" y="40" width="172" height="44" rx="18" fill="{BLUE}"/><rect x="170" y="52" width="14" height="10" rx="3" fill="{GOLD2}"/>'
       f'<circle cx="56" cy="86" r="18" fill="{NAVY}"/><circle cx="56" cy="86" r="7" fill="{GREY}"/>'
       f'<circle cx="146" cy="86" r="18" fill="{NAVY}"/><circle cx="146" cy="86" r="7" fill="{GREY}"/></svg>')
CASH = (f'<svg viewBox="0 0 160 90" width="100%" height="100%"><rect x="4" y="10" width="152" height="74" rx="8" fill="#3C9A5F"/>'
        f'<rect x="12" y="18" width="136" height="58" rx="5" fill="none" stroke="#9FE0B5" stroke-width="2"/>'
        f'<circle cx="80" cy="47" r="20" fill="#9FE0B5"/><text x="80" y="54" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="18" fill="#1F5E38">RM</text></svg>')
FOLDER = (f'<svg viewBox="0 0 300 250" width="100%" height="100%">'
          f'<path d="M14 30 Q14 16 28 16 H110 L130 36 H272 Q286 36 286 50 V210 Q286 224 272 224 H28 Q14 224 14 210 Z" fill="{NAVY2}"/>'
          f'<rect x="40" y="46" width="220" height="80" rx="6" fill="#FFFFFF"/><rect x="58" y="62" width="120" height="8" rx="4" fill="{GREY}"/>'
          f'<rect x="58" y="78" width="160" height="8" rx="4" fill="{GREY}"/>'
          f'<path d="M14 98 Q14 84 28 84 H272 Q286 84 286 98 V222 Q286 236 272 236 H28 Q14 236 14 222 Z" fill="{GOLD}"/>'
          f'<rect x="88" y="132" width="124" height="44" rx="10" fill="{CREAM}"/>'
          f'<text x="150" y="162" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="24" fill="{NAVY}">PUSAKA</text></svg>')
COURT = (f'<svg viewBox="0 0 120 100" width="100%" height="100%"><path d="M60 8 L112 34 H8 Z" fill="{NAVY}"/>'
         f'<rect x="16" y="38" width="10" height="44" fill="{NAVY2}"/><rect x="40" y="38" width="10" height="44" fill="{NAVY2}"/>'
         f'<rect x="70" y="38" width="10" height="44" fill="{NAVY2}"/><rect x="94" y="38" width="10" height="44" fill="{NAVY2}"/>'
         f'<rect x="6" y="84" width="108" height="10" rx="3" fill="{NAVY}"/></svg>')
PHONE = (f'<svg viewBox="0 0 80 120" width="100%" height="100%"><rect x="12" y="4" width="56" height="108" rx="12" fill="{NAVY}"/>'
         f'<rect x="18" y="16" width="44" height="80" rx="4" fill="#E9F0FB"/><circle cx="40" cy="104" r="4" fill="{GREY}"/>'
         f'<circle cx="40" cy="54" r="15" fill="{GREEN}"/><path d="M33 52 Q36 62 47 60" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/></svg>')
DOCICON = (f'<svg viewBox="0 0 90 110" width="100%" height="100%"><rect x="6" y="4" width="78" height="102" rx="8" fill="#FFFFFF" stroke="{GREY}" stroke-width="3"/>'
           f'<rect x="16" y="14" width="34" height="14" rx="4" fill="{NAVY}"/><text x="33" y="25" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="10" fill="#fff">DOK</text>'
           f'<rect x="16" y="40" width="58" height="6" rx="3" fill="{GREY}"/><rect x="16" y="54" width="58" height="6" rx="3" fill="{GREY}"/>'
           f'<rect x="16" y="68" width="40" height="6" rx="3" fill="{GREY}"/><rect x="16" y="82" width="50" height="6" rx="3" fill="{GREY}"/></svg>')
SHIELD = (f'<svg viewBox="0 0 120 140" width="100%" height="100%"><path d="M60 6 L110 24 V66 Q110 112 60 134 Q10 112 10 66 V24 Z" fill="{GREEN}"/>'
          f'<path d="M60 18 L98 32 V66 Q98 102 60 120 Z" fill="#fff" opacity=".12"/>'
          f'<path d="M38 70 L54 86 L84 54" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
SPARK = f'<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 Q23 17 40 20 Q23 23 20 40 Q17 23 0 20 Q17 17 20 0 Z" fill="{GOLD}"/></svg>'
COIN = (f'<svg viewBox="0 0 60 60" width="100%" height="100%"><circle cx="30" cy="30" r="27" fill="{GOLD}"/><circle cx="30" cy="30" r="20" fill="{GOLD2}"/>'
        f'<text x="30" y="36" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="15" fill="#9A6512">RM</text></svg>')
CURSOR = (f'<svg viewBox="0 0 40 52" width="100%" height="100%"><path d="M4 2 L4 40 L14 31 L21 48 L28 45 L21 29 L34 29 Z" fill="#fff" stroke="{NAVY}" stroke-width="3.4" stroke-linejoin="round"/></svg>')
TEAR = f'<svg viewBox="0 0 20 28" width="100%" height="100%"><path d="M10 0 Q20 16 10 28 Q0 16 10 0 Z" fill="#7FB6F2"/></svg>'


def tag(text, color, extra=""):
    return f'<span class="tag" style="background:{color};{extra}">{text}</span>'


def icard(cid, x, y, art, label, color):
    inner = f'<div class="art" data-layout-ignore>{art}</div>{tag(label, color)}'
    return box(cid, x, y, 180, 210, inner, "icard")


def stamp(cid, x, y, text, color, w, rot=-6, size=46):
    return (f'<div class="abs stamp" id="{cid}" style="left:{x}px;top:{y}px;width:{w}px;color:{color};font-size:{size}px;'
            f'--rot:{rot}deg"><span class="si">{text}</span></div>')


def sparks(prefix, pts):
    return "".join(box(f"{prefix}{i}", x, y, s, s, SPARK, "spark") for i, (x, y, s) in enumerate(pts))


def family(prefix, y=990, mood="sad"):
    return (person("mom", f"{prefix}-mom", 120, 300, y - 24, mood=mood) + person("girl", f"{prefix}-girl", 100, 434, y + 20, mood=mood)
            + person("boy", f"{prefix}-boy", 86, 552, y + 54, mood=mood))


def brandcard(cid, x, y, w=500, sub="khairiat pusaka"):
    inner = (f'<div class="bc-h"><span class="bc-shield">{ico("check", 30, NAVY, 3.6)}</span>WASITAH</div>'
             f'<div class="bc-b">{sub}</div>')
    return box(cid, x, y, w, 210, inner, "brandcard")


def checkcard(cid, x, y, w, head, color, rows, mark):
    rws = "".join(
        f'<div class="cr" id="{cid}-r{i}"><span class="cdot" style="border-color:{color};color:{color}">{mark}</span>{r}</div>'
        for i, r in enumerate(rows))
    return box(cid, x, y, w, 330, f'<div class="cc-h" style="background:{color}">{head}</div><div class="cc-b">{rws}</div>', "ccard")


def odometer():
    cells = []
    for ch in "RM32.40":
        if ch.isdigit():
            strip = "".join(f"<span>{d}</span>" for d in list(range(10)) + [0])
            cells.append(f'<span class="cell"><span class="strip" data-digit="{ch}" data-layout-ignore>{strip}</span></span>')
        elif ch == ".":
            cells.append('<span class="dotc">.</span>')
        else:
            cells.append(f'<span class="cell"><span class="fixed">{ch}</span></span>')
    return "".join(cells)


def scenes_html():
    S = {}
    # S1 hook
    S["s1"] = (
        box("cal", 300, 640, 220, 230, f'<div class="cal-h"><i></i><i></i></div><div class="cal-b">ESOK</div>', "calendar")
        + box("qb", 540, 610, 120, 120, "?", "qbubble")
        + box("cloud", 170, 620, 620, 360, "", "cloud")
        + box("cl-t1", 470, 990, 34, 34, "", "cloud dot") + box("cl-t2", 448, 1036, 20, 20, "", "cloud dot")
        + box("h-house", 210, 700, 200, 170, HOUSE) + box("h-car", 430, 760, 200, 110, CAR) + box("h-cash", 330, 880, 150, 84, CASH)
        + sparks("h-sp", [(196, 640, 40), (700, 650, 34), (720, 900, 28)])
        + person("atuk", "h-atuk", 110, 410, 1000, mood="sad")
    )
    # S2 realiti
    S["s2"] = (
        box("folder", 310, 650, 300, 250, FOLDER)
        + stamp("st-bm", 300, 840, "BUKAN MUDAH", RED, 320)
        + icard("rc1", 160, 640, DOCICON, "susun", NAVY) + icard("rc2", 370, 640, PHONE, "hubungi", NAVY)
        + icard("rc3", 580, 640, COURT, "mahkamah", RED)
        + box("tear1", 360, 1050, 14, 20, TEAR) + box("tear2", 470, 1090, 12, 18, TEAR) + box("tear3", 570, 1118, 11, 16, TEAR)
    )
    # S3 brand
    S["s3"] = (
        brandcard("bcard", 230, 630)
        + sparks("b-sp", [(206, 610, 44), (700, 620, 36), (740, 800, 26)])
        + box("track", 190, 880, 580, 70,
              '<div class="tr-l"><span>MULA</span><span>SELESAI</span></div><div class="tr"><i id="tr-fill"></i>'
              f'<span class="tr-n"></span><span class="tr-n end" id="tr-end">{ico("check", 22, "#fff", 4)}</span></div>')
        + box("heart1", 300, 960, 40, 40, ico("heart", 40, RED, 0) .replace('fill="none"', f'fill="{RED}"'))
        + box("heart2", 600, 990, 32, 32, ico("heart", 32, RED, 0).replace('fill="none"', f'fill="{RED}"'))
    )
    # S4 bezanya
    clock = (f'<svg viewBox="0 0 160 160" width="100%" height="100%"><circle cx="80" cy="80" r="70" fill="#fff" stroke="{GREEN}" stroke-width="10"/>'
             + "".join(f'<rect x="77" y="18" width="6" height="14" rx="3" fill="{NAVY}" transform="rotate({a} 80 80)"/>' for a in range(0, 360, 90))
             + f'<rect id="ck-h" x="76" y="44" width="8" height="40" rx="4" fill="{NAVY}"/>'
             f'<rect id="ck-m" x="77" y="30" width="6" height="54" rx="3" fill="{RED}"/><circle cx="80" cy="80" r="7" fill="{NAVY}"/></svg>')
    S["s4"] = (
        box("clock", 380, 630, 170, 170, clock)
        + box("ck-heart", 530, 620, 46, 46, ico("heart", 46, RED, 0).replace('fill="none"', f'fill="{RED}"'))
        + person("atuk", "b-atuk", 120, 405, 860, wave=True, mood="happy")
        + checkcard("cardA", 150, 650, 300, "DIRANCANG AWAL", GREEN, ["keputusan", "dokumen", "dana"], ico("check", 26, GREEN, 3.6))
        + checkcard("cardB", 480, 650, 300, "TANPA PELAN", "#8C96A8", ["siapa urus?", "dokumen?", "kos?"], "?")
        + box("bigx", 590, 1010, 90, 90, ico("x", 54, "#fff", 4.4), "bigx")
    )
    # S5 6 manfaat
    slots = ["board", "heart", "coins", "vault", "usercheck", "scroll"]
    S["s5"] = (
        box("m-six", 380, 640, 200, 200, "6", "six")
        + "".join(box(f"m-sl{i}", 180 + i * 98, 890, 84, 84, ico(n, 40, NAVY, 2.2), "slot") for i, n in enumerate(slots))
        + box("m-pk", 380, 1000, 200, 56, "ikut pakej", "pillgold")
    )
    # S6 benefits
    board = (f'<svg viewBox="0 0 360 290" width="100%" height="100%"><rect x="60" y="200" width="12" height="86" rx="5" fill="#8B5E34"/>'
             f'<rect x="288" y="200" width="12" height="86" rx="5" fill="#8B5E34"/><rect x="8" y="8" width="344" height="210" rx="12" fill="#8B5E34"/>'
             f'<rect x="22" y="22" width="316" height="182" rx="6" fill="#fff"/>'
             f'<text x="180" y="66" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="26" fill="{NAVY}">PENERANGAN</text>'
             f'<rect class="bl" x="50" y="96" width="200" height="12" rx="6" fill="{GREY}"/><rect class="bl" x="50" y="122" width="250" height="12" rx="6" fill="{GREY}"/>'
             f'<rect class="bl" x="50" y="148" width="170" height="12" rx="6" fill="{GREY}"/></svg>')
    weight = (f'<svg viewBox="0 0 260 210" width="100%" height="100%"><path d="M100 40 Q100 10 130 10 Q160 10 160 40" stroke="{NAVY}" stroke-width="14" fill="none"/>'
              f'<path d="M50 50 H210 L250 200 H10 Z" fill="{NAVY}"/>'
              f'<text x="130" y="142" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="34" fill="{GOLD2}">KOS AWAL</text></svg>')
    envelope = (f'<svg viewBox="0 0 140 100" width="100%" height="100%"><rect x="4" y="10" width="132" height="86" rx="8" fill="{CREAM}" stroke="{GOLD}" stroke-width="3"/>'
                f'<path d="M6 14 L70 60 L134 14" fill="none" stroke="{GOLD}" stroke-width="3"/>'
                f'<path d="M70 72 C58 62 52 56 56 50 C60 44 66 46 70 51 C74 46 80 44 84 50 C88 56 82 62 70 72 Z" fill="{RED}"/></svg>')
    jar = (f'<svg viewBox="0 0 200 250" width="100%" height="100%"><rect x="20" y="40" width="160" height="200" rx="30" fill="{GREEN}"/>'
           f'<rect x="10" y="18" width="180" height="40" rx="12" fill="#23805C"/><rect x="70" y="30" width="60" height="10" rx="5" fill="{NAVY}"/>'
           f'<rect x="20" y="110" width="160" height="56" fill="{CREAM}"/>'
           f'<text x="100" y="148" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="28" fill="#23805C">PUSAKA</text></svg>')
    wallet = (f'<svg viewBox="0 0 160 120" width="100%" height="100%"><rect x="6" y="20" width="148" height="94" rx="14" fill="#8B5E34"/>'
              f'<rect x="96" y="46" width="62" height="40" rx="10" fill="#A8743F"/><circle cx="116" cy="66" r="7" fill="{GOLD2}"/>'
              f'<rect x="20" y="8" width="90" height="20" rx="6" fill="#4FAF76"/></svg>')
    vault = (f'<svg viewBox="0 0 220 230" width="100%" height="100%"><rect x="6" y="6" width="208" height="200" rx="16" fill="#5E6E8C"/>'
             f'<rect x="22" y="22" width="176" height="168" rx="10" fill="#7384A5"/><rect x="180" y="80" width="10" height="52" rx="5" fill="{GOLD}"/>'
             f'<g id="dial"><circle cx="104" cy="106" r="46" fill="#C9D3E4"/><circle cx="104" cy="106" r="30" fill="{NAVY}"/>'
             + "".join(f'<circle cx="104" cy="70" r="6" fill="{NAVY}" transform="rotate({a} 104 106)"/>' for a in range(0, 360, 60))
             + f'<circle cx="104" cy="106" r="10" fill="#C9D3E4"/></g>'
             f'<rect x="30" y="204" width="34" height="18" rx="4" fill="#3E4A61"/><rect x="156" y="204" width="34" height="18" rx="4" fill="#3E4A61"/></svg>')

    def doc(cid, x, y, title, w=180, h=230, seal=True):
        lines = "".join(f'<i style="width:{v}%"></i>' for v in (80, 92, 70, 86))
        sealh = f'<span class="seal"></span>' if seal else ""
        return box(cid, x, y, w, h, f'<div class="doc-h">{title}</div><div class="doc-l">{lines}</div>{sealh}', "doc")

    S["s6"] = (
        # m1
        box("bn1", 0, 0, 1080, 1920,
            box("board", 300, 640, 360, 290, board)
            + box("b1-ck", 600, 830, 70, 70, ico("check", 40, "#fff", 4), "okdot")
            + person("mom", "aud1", 70, 330, 980, mood="happy") + person("boy", "aud2", 62, 450, 1010, mood="happy")
            + person("girl", "aud3", 66, 560, 996, mood="happy"), "grp")
        # m2
        + box("bn2", 0, 0, 1080, 1920,
              box("weight", 330, 720, 260, 210, weight)
              + box("env", 390, 600, 140, 100, envelope)
              + box("w-arrow", 440, 950, 40, 40, ico("down", 40, GREEN, 3.4))
              + box("w-tag", 350, 1000, 220, 60, tag("lebih ringan", GREEN, "font-size:30px"), "center"), "grp")
        # m3
        + box("bn3", 0, 0, 1080, 1920,
              box("jar", 260, 690, 200, 250, jar)
              + box("coin1", 335, 560, 56, 56, COIN) + box("coin2", 335, 560, 56, 56, COIN) + box("coin3", 335, 560, 56, 56, COIN)
              + box("wallet", 540, 770, 160, 120, wallet)
              + box("nolock", 600, 740, 44, 44, ico("x", 30, "#fff", 4), "bigx sm")
              + box("j-tag", 230, 960, 260, 60, tag("dana khas", GREEN, "font-size:30px"), "center")
              + box("wl-tag", 500, 910, 240, 100, '<span class="note">tak perlu keluar<br>poket sendiri</span>', "center"), "grp")
        # m4
        + box("bn4", 0, 0, 1080, 1920,
              box("vault", 200, 680, 220, 230, vault)
              + box("v-arrow", 440, 760, 50, 50, ico("arrow", 50, NAVY, 3.4))
              + doc("salinan", 510, 680, "SALINAN", seal=False)
              + box("v-tag", 500, 930, 200, 60, tag("untuk awak", GOLD, "font-size:30px;color:#3B2A08"), "center"), "grp")
        # m5
        + box("bn5", 0, 0, 1080, 1920,
              doc("dwasi", 230, 660, "WASI") + doc("dwasiat", 470, 660, "WASIAT")
              + stamp("st-free", 270, 920, "PERCUMA", GREEN, 380, rot=-4, size=58)
              + box("free-note", 200, 1060, 520, 50, '<span class="note">*ikut pakej yang diambil</span>', "center"), "grp")
    )
    # S7 summary
    rows = [("Sesi penerangan pusaka", "keluarga faham langkahnya"), ("Khairiat kematian", "ringankan kos awal"),
            ("Peruntukan pusaka", "dana kos urus pusaka"), ("Simpanan bilik kebal", "dokumen + salinan"),
            ("Dokumen pelantikan wasi", "percuma*"), ("Dokumen wasiat", "percuma*")]
    rws = "".join(f'<div class="sr" id="sr{i}"><span class="sn">{i + 1}</span><span class="st"><b>{a}</b><small>{b}</small></span>'
                  f'<span class="sc" id="sc{i}">{ico("check", 24, "#fff", 4)}</span></div>' for i, (a, b) in enumerate(rows))
    S["s7"] = box("sumcard", 170, 600, 610, 640, f'<div class="sum-h">WASITAH KHAIRIAT PUSAKA</div><div class="sum-b">{rws}</div>', "sumcard")
    # S8 kenapa
    coins = (f'<svg viewBox="0 0 150 130" width="100%" height="100%">'
             + "".join(f'<ellipse cx="75" cy="{110 - k * 18}" rx="60" ry="16" fill="{GOLD if k % 2 else GOLD2}" stroke="#B9801F" stroke-width="3"/>' for k in range(5))
             + '</svg>')
    lock = (f'<svg viewBox="0 0 80 100" width="100%" height="100%"><path id="shackle" d="M22 46 V30 Q22 10 40 10 Q58 10 58 30 V46" stroke="{NAVY}" stroke-width="9" fill="none"/>'
            f'<rect x="10" y="44" width="60" height="50" rx="10" fill="{GOLD}"/><circle cx="40" cy="66" r="7" fill="{NAVY}"/></svg>')
    S["s8"] = (
        box("w-shield", 390, 640, 180, 210, SHIELD)
        + box("w-doc", 180, 680, 150, 180, DOCICON) + box("w-coins", 620, 700, 150, 130, coins)
        + box("w-tag2", 280, 900, 400, 64, tag("keluarga terlindung", GREEN, "font-size:32px"), "center")
        + box("house2", 330, 660, 300, 255, HOUSE)
        + box("ice", 310, 640, 340, 295, f'<span class="ice-ico">{ico("snow", 70, "#fff", 2.6)}</span>', "ice")
        + box("beku", 250, 960, 220, 60, tag("BEKU", "#3D7FBF", "font-size:30px"), "center")
        + box("lock", 600, 880, 80, 100, lock)
        + box("selamat", 490, 1000, 260, 60, tag("berkurang", GREEN, "font-size:30px"), "center")
    )
    # S9 harga
    segs = "".join('<i></i>' for _ in range(8))
    S["s9"] = (
        box("p-from", 230, 620, 500, 40, "bermula dari", "plabel")
        + box("odo", 200, 670, 560, 140, odometer(), "odo")
        + box("p-bln", 400, 830, 160, 54, "/ bulan", "pillgold")
        + box("cal180", 370, 920, 220, 230, '<div class="cal-h"><i></i><i></i></div><div class="cal-b n">180</div><div class="cal-s">bulan</div>', "calendar")
        + box("p-15", 610, 1020, 180, 54, "= 15 tahun", "pillnavy")
        + box("paybar", 170, 680, 610, 120,
              f'<div class="pb-l"><span>dibayar</span><span>baki</span></div><div class="pb"><b id="pb-fill"></b><span class="pb-segs">{segs}</span></div>', "paybar")
        + box("pb-x", 560, 716, 84, 84, ico("x", 50, "#fff", 4.4), "bigx")
        + stamp("st-tp", 470, 820, "TAK PERLU", RED, 280, rot=-5, size=40)
        + family("f2", 990, "sad")
        + box("p-shield", 410, 800, 140, 165, SHIELD)
    )
    # S10 cta
    S["s10"] = (
        box("toggle", 230, 700, 500, 130, '<span class="tg-l">menyesal</span><span class="tg-r">rancang awal</span><span class="knob" id="knob"></span>', "toggle")
        + brandcard("bcard2", 230, 640, sub="Syarikat Wasiyyah Berhad")
        + sparks("c-sp", [(206, 620, 40), (704, 628, 34)])
        + person("host", "host", 120, 420, 930, wave=True, mood="happy")
        + box("btn-save", 200, 660, 560, 120,
              f'<span class="bi">{ico("bookmark", 44, NAVY, 2.6)}</span><span class="bt"><b>SAVE</b><small>simpan untuk rujukan</small></span>'
              f'<span class="bk" id="bk-save">{ico("check", 30, "#fff", 4)}</span>', "btn")
        + box("btn-follow", 200, 810, 560, 120,
              f'<span class="bi">{ico("userplus", 44, NAVY, 2.6)}</span><span class="bt"><b>FOLLOW</b><small>info pusaka terkini</small></span>'
              f'<span class="bk" id="bk-follow">{ico("check", 30, "#fff", 4)}</span>', "btn")
        + box("ripple", 0, 0, 90, 90, "", "ripple") + box("ripple2", 0, 0, 90, 90, "", "ripple") + box("ripple3", 0, 0, 90, 90, "", "ripple")
        + box("cursor", 640, 1100, 46, 60, CURSOR) + box("cursor2", 640, 1100, 46, 60, CURSOR)
    )
    return S


# ---------------------------------------------------------------- captions
MARK = re.compile(r"(\*[^*]+\*|![^!]+!|\+[^+]+\+)")


def caption_html(text):
    words = []  # each word: list of (text, cls)
    for seg in MARK.split(text):
        if not seg:
            continue
        cls = ""
        if seg[0] in "*!+" and seg[-1] == seg[0] and len(seg) > 2:
            cls = {"*": "hg", "!": "hr", "+": "hgr"}[seg[0]]
            seg = seg[1:-1]
        parts = seg.split(" ")
        for i, part in enumerate(parts):
            if part == "":
                continue
            if i == 0 and not seg.startswith(" ") and words and not cls and not part[0].isalnum():
                words[-1].append((part, cls))  # trailing punctuation sticks to the previous word
            else:
                words.append([(part, cls)])
    html = " ".join(
        '<span class="w">' + "".join(f'<span class="{c}">{t}</span>' if c else t for t, c in w) + "</span>" for w in words)
    return html, len(words)


SFX_FILES = {p.stem for p in (ROOT / "assets" / "sfx").glob("*.wav")}


def wav_len(name):
    with wave.open(str(ROOT / "assets" / "sfx" / f"{name}.wav")) as w:
        return w.getnframes() / w.getframerate()


def main():
    B, E, NW = {}, {}, {}
    t = 0.0
    caps = []
    for key, tg, text, extra in BEATS:
        html, n = caption_html(text)
        dur = 0.3 + n * WORD_GAP + 0.8 + 0.09 * n + extra
        B[key], E[key], NW[key] = round(t, 3), round(t + dur, 3), n
        caps.append(f'<div class="cap" id="cap-{key}">{html}</div>')
        t += dur
    DUR = round(t + 0.2, 2)

    tags, cur = [], None
    for key, tg, *_ in BEATS:
        if tg:
            cur = key
            tags.append((key, tg))
    tag_html = "".join(f'<div class="chip" id="tag-{k}"><span>{tg}</span></div>' for k, tg in tags)
    tag_keys = [k for k, _ in tags]

    S = scenes_html()
    clips = []
    for sid, first, last in SCENES:
        start, end = B[first], E[last]
        clips.append(f'<div id="{sid}" class="clip scene" data-start="{start:g}" data-duration="{round(end - start, 3):g}" data-track-index="1"><div class="stage">{S[sid]}</div></div>')

    def wt(k, i):
        return B[k] + 0.15 + i * WORD_GAP
    cues = []
    for key, idx, off, name, vol in SFX_SPEC:
        cues.append((round((wt(key, idx) if idx is not None else B[key]) + off, 3), name, vol))
    for sid, first, _ in SCENES[1:]:
        cues.append((round(max(0, B[first] - 0.15), 3), "whoosh", 0.16))
    lines, lanes = [], []
    for i, (st, name, vol) in enumerate(sorted(cues)):
        d = round(min(wav_len(name), DUR - st), 3)
        lane = next((k for k, end in enumerate(lanes) if end <= st), None)
        if lane is None:
            lanes.append(0)
            lane = len(lanes) - 1
        lanes[lane] = st + d
        lines.append(f'      <audio id="sfx{i:02d}" class="clip" src="assets/sfx/{name}.wav" data-start="{st}" data-duration="{d}" '
                     f'data-volume="{vol}" data-audio-group="sfx" data-track-index="{3 + lane}"></audio>')

    src = (ROOT / "tools" / "page.src.html").read_text()
    js = (ROOT / "tools" / "timeline.js").read_text()
    out = (src.replace("[[SCENES]]", "\n".join(clips)).replace("[[CAPTIONS]]", "\n".join(caps)).replace("[[TAGS]]", tag_html).replace("[[FAM1]]", '<div class="stage">' + family("f1", 990, "sad") + "</div>")
           .replace("[[SFX]]", "\n".join(lines)).replace("[[TIMELINE]]", js)
           .replace("[[B]]", json.dumps(B)).replace("[[E]]", json.dumps(E)).replace("[[NW]]", json.dumps(NW))
           .replace("[[TAGKEYS]]", json.dumps(tag_keys)).replace("[[WORD_GAP]]", str(WORD_GAP)).replace("[[DUR]]", f"{DUR:g}"))
    assert "[[" not in out, re.findall(r"\[\[[^\]]*\]\]", out)[:5]
    (ROOT / "index.html").write_text(out)
    (ROOT / "tools" / "beats.json").write_text(json.dumps({"B": B, "E": E, "DUR": DUR}, indent=1))
    print(f"index.html written: {len(BEATS)} beats, {DUR}s, {len(cues)} sfx on {len(lanes)} lanes")


if __name__ == "__main__":
    main()
