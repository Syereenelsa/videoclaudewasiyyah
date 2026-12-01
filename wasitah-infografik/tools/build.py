"""Build index.html (v3: dark navy explainer, highlighter captions, metaphor illustrations, SFX only).

- BEATS: one caption per beat. The caption slides in as a block, then a highlighter sweeps each keyword.
  Beat length comes from the word count.
- SCENES: which beats share an illustration. Illustrations are inline SVG/HTML built in scenes_html().
- tools/timeline.js animates everything with the beat times B[key] / E[key] and kt(key, i) (keyword i's sweep time).
Run: python3 tools/build.py
"""
import json
import re
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- beats
# (key, section index or None, caption, extra hold seconds)
# Caption markup: *gold highlight*  !red highlight!  +green highlight+
SECTIONS = ["SOALAN", "REALITI", "PENYELESAIAN", "BEZANYA", "6 MANFAAT", "RINGKASAN", "KENAPA", "HARGA", "MULAKAN"]
BEATS = [
    ("hook1", 0, "Kalau *esok* awak tiada…", 1.0),
    ("hook2", None, "Siapa yang akan uruskan *harta* awak?", 1.3),
    ("real1", 1, "Ramai sangka pusaka cuma soal *harta*.", 0.8),
    ("real2", None, "Hakikatnya, yang tersembunyi itu !lebih besar!.", 0.9),
    ("real3", None, "*Dokumen* perlu disusun,", 0.3),
    ("real4", None, "pelbagai *pihak* perlu dihubungi,", 0.3),
    ("real5", None, "dan ada proses !mahkamah! perlu dilalui.", 0.6),
    ("real6", None, "Semuanya ketika keluarga !masih berduka!.", 1.0),
    ("brand1", 2, "Di sinilah *Wasitah Khairiat Pusaka* melindungi,", 1.0),
    ("brand2", None, "dari mula +hingga selesai+.", 1.3),
    ("beza1", 3, "Ia dirancang semasa awak *masih hidup*.", 0.8),
    ("beza2", None, "Keputusan, dokumen dan dana +siap awal+.", 1.4),
    ("beza3", None, "Keluarga tak perlu !meraba-raba! nanti.", 1.6),
    ("m0", 4, "Ada *6 manfaat* utama, ikut pakej awak:", 1.0),
    ("m1", None, "1. *Sesi penerangan pusaka*, supaya keluarga tahu apa perlu dibuat.", 0.9),
    ("m2", None, "2. *Khairiat kematian*, bantu ringankan kos awal keluarga.", 1.1),
    ("m3", None, "3. *Peruntukan pusaka*: dana khas tampung kos urus pusaka.", 1.1),
    ("m4", None, "4. *Bilik kebal*: dokumen disimpan selamat, awak dapat +salinan+.", 1.1),
    ("m5", None, "5 & 6. *Dokumen wasi* dan *wasiat*, disediakan +percuma+.", 1.3),
    ("sum1", 5, "Semuanya dalam *satu pelan*.", 3.6),
    ("why1", 6, "Ia lindungi keluarga dari *dua sisi*:", 0.4),
    ("why2", None, "*dokumen* dan *kewangan*.", 1.4),
    ("why3", None, "Risiko harta !terbeku! pun +berkurang+.", 1.6),
    ("price1", 7, "Harga bermula *RM32.40* sebulan,", 1.3),
    ("price2", None, "untuk tempoh *180 bulan*.", 1.0),
    ("price3", None, "Meninggal awal? +Baki bayaran+ tak perlu dihabiskan,", 1.6),
    ("price4", None, "dan perlindungan +tetap berjalan+.", 1.4),
    ("cta1", 8, "Lebih baik +rancang awal+ daripada !menyesal!.", 1.6),
    ("cta2", None, "Mulakan hari ini bersama *Syarikat Wasiyyah Berhad*.", 3.2),
]
SWEEP_GAP = 0.2  # seconds per word position for the highlighter

SCENES = [
    ("s1", "hook1", "hook2"), ("s2", "real1", "real5"), ("s4", "beza1", "beza3"), ("s5", "m0", "m0"),
    ("s6", "m1", "m5"), ("s7", "sum1", "sum1"), ("s8", "why1", "why3"), ("s9", "price1", "price4"), ("s10", "cta1", "cta2"),
]
# the family frame + umbrella group lives outside the scene clips from real6 to brand2

# ---------------------------------------------------------------- palette
NAVY = "#0F2647"
NAVY2 = "#1C3D6B"
GOLD = "#E8AE3C"
GOLD2 = "#F6D27A"
GREEN = "#34B381"
GREEND = "#1E8A5E"
RED = "#E5604F"
SKY = "#8FC3F0"
CREAM = "#FFF6E3"
SKIN = "#F2C9A0"
LINE = "#C9D5E6"

ICON = {
    "check": '<path d="M20 6L9 17l-5-5"/>',
    "board": '<rect x="2" y="3" width="20" height="13" rx="2"/><path d="M12 16v4"/><path d="M8 21h8"/><path d="M6 8h6"/><path d="M6 11h9"/>',
    "heart": '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>',
    "battery": '<rect x="2" y="7" width="17" height="10" rx="2"/><path d="M22 11v2"/><path d="M11 9l-2 3h4l-2 3"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "usercheck": '<path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><path d="M17 11l2 2 4-4"/>',
    "scroll": '<path d="M8 21h12a2 2 0 0 0 2-2v-2H10v2a2 2 0 1 1-4 0V5a2 2 0 1 0-4 0v3h4"/><path d="M19 17V5a2 2 0 0 0-2-2H4"/><path d="M15 8h-5"/><path d="M15 12h-5"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z"/><path d="M14 2v5h5"/><path d="M16 13H8"/><path d="M16 17H8"/>',
    "phone": '<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M11 18h2"/>',
    "gavel": '<path d="M14 13l-7.5 7.5a2.12 2.12 0 0 1-3-3L11 10"/><path d="M16 16l6-6"/><path d="M8 8l6-6"/><path d="M9 7l8 8"/><path d="M21 11l-8-8"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "down": '<path d="M12 5v14"/><path d="M19 12l-7 7-7-7"/>',
}


def ico(name, size, color, w=2.4):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')


def box(cid, x, y, w, h, inner, cls="", style=""):
    ign = " data-layout-ignore" if inner.startswith("<svg") else ""
    return f'<div class="abs {cls}" id="{cid}"{ign} style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}">{inner}</div>'


def tag(text, color, fg="#FFFFFF", size=30):
    return f'<span class="tag" style="background:{color};color:{fg};font-size:{size}px">{text}</span>'


# ---------------------------------------------------------------- family portrait
def bust(kind, mood="happy"):
    """Head-and-shoulders portrait, viewBox 100x110."""
    shirt = {"dad": "#2E6E9E", "mom": "#E9D3B4", "girl": "#F4C95D", "boy": "#5A8BE0", "host": GOLD}[kind]
    p = [f'<path d="M6 110 Q8 72 50 70 Q92 72 94 110 Z" fill="{shirt}"/>']
    if kind in ("mom", "girl", "host"):
        hij = {"mom": "#2F8C8C", "girl": "#E79BB1", "host": NAVY2}[kind]
        p.append(f'<circle cx="50" cy="42" r="29" fill="{hij}"/><path d="M20 48 Q50 96 80 48 L82 82 Q50 96 18 82 Z" fill="{hij}"/>'
                 f'<circle cx="50" cy="45" r="19" fill="{SKIN}"/>')
    else:
        p.append(f'<rect x="43" y="58" width="14" height="14" fill="{SKIN}"/><circle cx="50" cy="44" r="23" fill="{SKIN}"/>')
        if kind == "dad":
            p.append('<rect x="29" y="14" width="42" height="16" rx="4" fill="#1D1D33"/>')
        else:
            p.append('<path d="M27 42 Q28 18 50 18 Q72 18 73 42 Q63 30 50 32 Q37 30 27 42 Z" fill="#3B2A20"/>')
    p.append(f'<circle cx="43" cy="44" r="2.6" fill="{NAVY}"/><circle cx="57" cy="44" r="2.6" fill="{NAVY}"/>')
    p.append('<circle cx="39" cy="51" r="3.2" fill="#F29C9C" opacity=".55"/><circle cx="61" cy="51" r="3.2" fill="#F29C9C" opacity=".55"/>')
    hs = 1 if mood == "happy" else 0
    p.append(f'<path class="m-happy" opacity="{hs}" d="M43 53 Q50 60 57 53" fill="none" stroke="{NAVY}" stroke-width="2.6" stroke-linecap="round"/>')
    p.append(f'<path class="m-sad" opacity="{1 - hs}" d="M43 57 Q50 51 57 57" fill="none" stroke="{NAVY}" stroke-width="2.6" stroke-linecap="round"/>')
    return "".join(p)


def frame(px, mood="happy"):
    """Family photo frame 440x330. Dad has a solid and a ghost (dashed outline) layer."""
    ghost = ('<g id="{p}-dadg" opacity="0"><path d="M6 110 Q8 72 50 70 Q92 72 94 110 Z" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-dasharray="6 6"/>'
             '<circle cx="50" cy="44" r="23" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-dasharray="6 6"/>'
             '<rect x="29" y="14" width="42" height="16" rx="4" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-dasharray="6 6"/></g>').format(p=px)
    return (f'<svg viewBox="0 0 440 330" width="100%" height="100%">'
            f'<defs><linearGradient id="{px}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFDDF7"/><stop offset="1" stop-color="#E8F3FC"/></linearGradient></defs>'
            f'<rect x="0" y="0" width="440" height="330" rx="20" fill="{GOLD}"/><rect x="10" y="10" width="420" height="310" rx="14" fill="#C98E25"/>'
            f'<rect x="20" y="20" width="400" height="290" rx="8" fill="{CREAM}"/><rect x="36" y="36" width="368" height="258" rx="4" fill="url(#{px}-sky)"/>'
            f'<circle cx="350" cy="86" r="26" fill="#FFE9A8"/>'
            f'<g transform="translate(52 176) scale(1.08)"><g id="{px}-dad">{bust("dad", mood)}</g>{ghost}</g>'
            f'<g transform="translate(140 178) scale(1.06)">{bust("mom", mood)}</g>'
            f'<g transform="translate(232 200) scale(.86)">{bust("girl", mood)}</g>'
            f'<g transform="translate(312 206) scale(.8)">{bust("boy", mood)}</g></svg>')


def umbrella():
    pan = []
    xs = [10, 100, 190, 280, 370, 460]
    for i in range(5):
        a, b = xs[i], xs[i + 1]
        col = GOLD if i % 2 == 0 else CREAM
        pan.append(f'<path d="M230 20 L{a} 150 Q{(a + b) / 2} 118 {b} 150 Z" fill="{col}"/>')
    return (f'<svg viewBox="0 0 470 190" width="100%" height="100%"><rect x="226" y="6" width="8" height="20" rx="3" fill="{GOLD}"/>'
            f'{"".join(pan)}<path d="M10 150 Q230 -60 460 150" fill="none" stroke="#C98E25" stroke-width="4"/>'
            f'<rect x="227" y="140" width="6" height="50" fill="#C98E25"/>'
            f'<text x="235" y="112" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="34" fill="{NAVY}" letter-spacing="2">WASITAH</text></svg>')


def cloud():
    return (f'<svg viewBox="0 0 300 120" width="100%" height="100%"><g fill="#7E8DA8"><circle cx="80" cy="70" r="40"/><circle cx="140" cy="50" r="50"/>'
            f'<circle cx="210" cy="66" r="42"/><rect x="60" y="66" width="190" height="46" rx="23"/></g></svg>')


def rain(px, n=9, x0=40, w=360, h=120):
    out = []
    for i in range(n):
        x = x0 + i * (w // n)
        out.append(f'<span class="drop {px}-drop" style="left:{x}px;top:{(i * 37) % 60}px"></span>')
    return "".join(out)


# ---------------------------------------------------------------- scene illustrations
def scenes_html():
    S = {}
    # ---- S1 hook: photo frame (visible at frame 0), key rack
    keys = (f'<svg viewBox="0 0 520 250" width="100%" height="100%"><rect x="0" y="0" width="520" height="46" rx="12" fill="#8B5E34"/>'
            f'<rect x="0" y="34" width="520" height="12" rx="6" fill="#6E4826"/>'
            + "".join(f'<circle cx="{x}" cy="24" r="8" fill="{GOLD2}"/>' for x in (110, 260, 410))
            # house key
            + f'<g id="k1"><rect x="107" y="30" width="6" height="40" fill="#B8C3D6"/><path d="M110 70 L150 104 L150 160 L70 160 L70 104 Z" fill="{GOLD}"/>'
              f'<rect x="98" y="126" width="24" height="34" fill="#C98E25"/><rect x="104" y="160" width="12" height="70" fill="{GOLD}"/>'
              f'<rect x="116" y="196" width="14" height="8" fill="{GOLD}"/><rect x="116" y="214" width="10" height="8" fill="{GOLD}"/></g>'
            # car fob
            + f'<g id="k2"><rect x="257" y="30" width="6" height="40" fill="#B8C3D6"/><circle cx="260" cy="82" r="14" fill="none" stroke="#B8C3D6" stroke-width="5"/>'
              f'<rect x="222" y="94" width="76" height="116" rx="30" fill="{NAVY2}"/><circle cx="260" cy="128" r="12" fill="#5A8BE0"/>'
              f'<circle cx="260" cy="168" r="12" fill="{RED}"/></g>'
            # bank card
            + f'<g id="k3"><rect x="407" y="30" width="6" height="40" fill="#B8C3D6"/><rect x="350" y="70" width="120" height="80" rx="10" fill="{GREEN}"/>'
              f'<rect x="366" y="88" width="26" height="20" rx="4" fill="{GOLD2}"/><rect x="366" y="122" width="84" height="8" rx="4" fill="#D5F3E6"/></g></svg>')
    S["s1"] = (
        box("f1", 260, 690, 440, 330, frame("f1"))
        + box("rack", 220, 1050, 520, 250, keys)
        + box("qmark", 690, 1000, 90, 90, "?", "qmark")
    )
    # ---- S2 iceberg
    berg = (f'<svg viewBox="0 0 600 620" width="100%" height="100%">'
            f'<rect x="0" y="200" width="600" height="420" rx="26" fill="#2B5E9C" opacity=".55"/>'
            f'<path d="M0 200 Q50 186 100 200 T200 200 T300 200 T400 200 T500 200 T600 200" fill="none" stroke="{SKY}" stroke-width="5"/>'
            f'<g id="berg-low" opacity=".18"><path d="M150 200 L470 200 L560 400 L470 590 L170 600 L60 410 Z" fill="#DCEBFA"/>'
            f'<path d="M150 200 L470 200 L500 260 L120 262 Z" fill="#C6DCF2"/></g>'
            f'<path d="M190 200 L270 70 L310 118 L350 40 L430 200 Z" fill="#F4F9FF"/><path d="M350 40 L430 200 L360 200 L330 120 Z" fill="#D4E6F7"/></svg>')
    chip = lambda cid, y, icon, label: box(cid, 290, y, 380, 78, f'<span class="ci">{ico(icon, 38, NAVY, 2.4)}</span><b>{label}</b>', "chip")
    S["s2"] = (
        box("berg", 180, 640, 600, 620, berg)
        + box("harta-tag", 140, 720, 160, 60, tag("harta", GOLD, NAVY), "center")
        + box("hidden-tag", 330, 860, 300, 50, '<span class="ital">urusan sebenar</span>', "center")
        + chip("ch1", 930, "file", "dokumen") + chip("ch2", 1022, "phone", "pihak berkaitan") + chip("ch3", 1114, "gavel", "mahkamah")
    )
    # ---- S4 bezanya: calendar with drawn circle, PELAN box, maze
    cal = (f'<svg viewBox="0 0 340 330" width="100%" height="100%"><rect x="0" y="0" width="340" height="330" rx="22" fill="#FFFFFF"/>'
           f'<rect x="0" y="0" width="340" height="70" rx="22" fill="{RED}"/><rect x="0" y="40" width="340" height="30" fill="{RED}"/>'
           + "".join(f'<rect x="{26 + c * 60}" y="{96 + r * 56}" width="44" height="40" rx="8" fill="{LINE}"/>' for r in range(4) for c in range(5)
                     if not (r == 1 and c == 2))
           + f'<rect x="146" y="152" width="44" height="40" rx="8" fill="{GOLD}"/>'
           f'<ellipse id="calring" cx="168" cy="172" rx="44" ry="38" fill="none" stroke="{GREEN}" stroke-width="6" stroke-dasharray="260" stroke-dashoffset="260"/></svg>')
    items = (box("it1", 330, 640, 90, 110, f'<svg viewBox="0 0 90 110" width="100%" height="100%"><rect x="4" y="4" width="82" height="102" rx="8" fill="#FFFFFF"/>'
                 f'<rect x="16" y="20" width="58" height="6" rx="3" fill="{LINE}"/><rect x="16" y="34" width="58" height="6" rx="3" fill="{LINE}"/>'
                 f'<path d="M18 84 Q30 66 40 84 T62 80" stroke="{NAVY2}" stroke-width="4" fill="none"/></svg>')
             + box("it2", 440, 650, 110, 90, f'<svg viewBox="0 0 110 90" width="100%" height="100%"><path d="M4 14 Q4 6 12 6 H44 L54 16 H98 Q106 16 106 24 V80 Q106 86 98 86 H12 Q4 86 4 78 Z" fill="{GOLD}"/></svg>')
             + box("it3", 580, 660, 80, 80, f'<svg viewBox="0 0 80 80" width="100%" height="100%"><circle cx="40" cy="40" r="36" fill="{GOLD}"/><circle cx="40" cy="40" r="26" fill="{GOLD2}"/>'
                   f'<text x="40" y="48" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="20" fill="#9A6512">RM</text></svg>'))
    pbox = (f'<svg viewBox="0 0 340 250" width="100%" height="100%"><path id="flapL" d="M20 70 L170 70 L130 10 L-10 10 Z" fill="#B97F2A"/>'
            f'<path id="flapR" d="M170 70 L320 70 L350 10 L210 10 Z" fill="#B97F2A"/>'
            f'<rect x="20" y="70" width="300" height="170" rx="10" fill="#D79A3A"/><rect x="20" y="70" width="300" height="26" fill="#C38830"/></svg>')
    walls = [((20, 20), (416, 20)), ((20, 20), (20, 220)), ((20, 286), (20, 416)), ((20, 416), (416, 416)), ((416, 20), (416, 154)),
             ((416, 220), (416, 416)), ((86, 20), (86, 220)), ((20, 286), (152, 286)), ((152, 220), (152, 416)), ((152, 86), (284, 86)),
             ((218, 220), (218, 416)), ((284, 86), (284, 284)), ((284, 352), (416, 352)), ((350, 20), (350, 152)), ((86, 352), (86, 416))]
    wl = "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"/>' for a, b in walls)
    maze = (f'<svg viewBox="0 0 440 440" width="100%" height="100%"><rect x="0" y="0" width="440" height="440" rx="26" fill="#FFFFFF"/>'
            f'<g stroke="{NAVY2}" stroke-width="12" stroke-linecap="round">{wl}</g>'
            f'<polyline id="mazepath" points="0,253 119,253 119,187 251,187 251,319 383,319 383,187 440,187" fill="none" stroke="{GREEN}" stroke-width="12" '
            f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1100" stroke-dashoffset="1100"/></svg>')
    S["s4"] = (
        box("cal", 310, 660, 340, 330, cal) + box("cal-lbl", 310, 668, 340, 56, "HARI INI", "callbl")
        + box("cal-heart", 600, 640, 56, 56, ico("heart", 56, RED, 0).replace('fill="none"', f'fill="{RED}"'))
        + items + box("pbox", 310, 900, 340, 250, pbox) + box("pbox-lbl", 330, 1060, 300, 60, "PELAN", "boxlbl")
        + box("pbox-ok", 600, 900, 84, 84, ico("check", 48, "#FFFFFF", 4), "okdot")
        + box("maze", 260, 660, 440, 440, maze)
        + "".join(box(f"mq{i}", x, y, 60, 60, "?", "mq") for i, (x, y) in enumerate([(200, 720), (690, 760), (210, 1010), (700, 1040)]))
        + box("maze-ok", 690, 820, 76, 76, ico("check", 44, "#FFFFFF", 4), "okdot")
    )
    # ---- S5 hexes
    hexes = []
    for i in range(6):
        cx, cy = (330 + (i % 3) * 150, 760 + (i // 3) * 170)
        hexes.append(box(f"hx{i}", cx - 70, cy - 78, 140, 156,
                         f'<svg viewBox="0 0 140 156" width="100%" height="100%"><path d="M70 4 L134 40 L134 116 L70 152 L6 116 L6 40 Z" fill="{NAVY2}" stroke="{GOLD}" stroke-width="5"/></svg>'
                         f'<span class="hxn">{i + 1}</span>', "hex"))
    S["s5"] = "".join(hexes) + box("pakej", 360, 1110, 240, 56, "ikut pakej", "pillgold")
    # ---- S6 benefits
    laptop = (f'<svg viewBox="0 0 540 380" width="100%" height="100%"><rect x="40" y="0" width="460" height="300" rx="20" fill="{NAVY2}"/>'
              f'<rect x="58" y="18" width="424" height="264" rx="8" fill="#0B1C36"/>'
              f'<rect x="66" y="26" width="200" height="120" rx="8" fill="#2B5E9C"/><rect x="274" y="26" width="200" height="120" rx="8" fill="#355E8E"/>'
              f'<rect x="66" y="154" width="200" height="120" rx="8" fill="#355E8E"/><rect x="274" y="154" width="200" height="120" rx="8" fill="#355E8E"/>'
              f'<g transform="translate(116 36) scale(1)">{bust("host")}</g>'
              f'<g transform="translate(330 46) scale(.9)">{bust("mom")}</g><g transform="translate(126 172) scale(.9)">{bust("girl")}</g>'
              f'<g transform="translate(334 174) scale(.88)">{bust("boy")}</g>'
              f'<rect id="mic" x="76" y="116" width="58" height="22" rx="11" fill="{GREEN}"/>'
              + "".join(f'<rect class="sbar" x="{86 + k * 10}" y="120" width="6" height="14" rx="3" fill="#FFFFFF"/>' for k in range(4))
              + f'<path d="M0 300 H540 L510 340 Q506 350 494 350 H46 Q34 350 30 340 Z" fill="#C9D5E6"/><rect x="230" y="300" width="80" height="10" rx="5" fill="#9AABC4"/></svg>')
    receipt = (f'<svg viewBox="0 0 300 400" width="100%" height="100%"><path d="M0 0 H300 V380 L275 400 L250 380 L225 400 L200 380 L175 400 L150 380 L125 400 L100 380 L75 400 L50 380 L25 400 L0 380 Z" fill="#FFFFFF"/>'
               f'<text x="150" y="58" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="30" fill="{NAVY}">KOS AWAL</text>'
               + "".join(f'<rect x="30" y="{96 + k * 44}" width="{150 - k * 12}" height="12" rx="6" fill="{LINE}"/><rect x="220" y="{96 + k * 44}" width="50" height="12" rx="6" fill="{LINE}"/>' for k in range(5))
               + f'<rect x="30" y="324" width="240" height="4" fill="{NAVY}"/></svg>')
    seal = (f'<svg viewBox="0 0 170 170" width="100%" height="100%"><circle cx="85" cy="85" r="80" fill="{GREEN}"/>'
            f'<circle cx="85" cy="85" r="66" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-dasharray="5 6"/>'
            f'<path d="M85 112 C64 96 54 86 60 74 C66 62 78 64 85 74 C92 64 104 62 110 74 C116 86 106 96 85 112 Z" fill="#FFFFFF"/></svg>')
    battery = (f'<svg viewBox="0 0 380 190" width="100%" height="100%"><rect x="6" y="6" width="340" height="178" rx="30" fill="none" stroke="#FFFFFF" stroke-width="10"/>'
               f'<rect x="350" y="62" width="24" height="66" rx="8" fill="#FFFFFF"/>'
               f'<rect id="batfill" x="24" y="24" width="304" height="142" rx="18" fill="{GREEN}"/></svg>')
    folderlock = (f'<svg viewBox="0 0 230 200" width="100%" height="100%"><path d="M6 30 Q6 16 20 16 H86 L106 36 H210 Q224 36 224 50 V180 Q224 194 210 194 H20 Q6 194 6 180 Z" fill="{GOLD}"/>'
                  f'<rect x="80" y="96" width="70" height="56" rx="10" fill="{NAVY}"/><path d="M92 96 V80 Q92 60 115 60 Q138 60 138 80 V96" fill="none" stroke="{NAVY}" stroke-width="10"/>'
                  f'<circle cx="115" cy="122" r="8" fill="{GOLD2}"/></svg>')
    phone = (f'<svg viewBox="0 0 190 340" width="100%" height="100%"><rect x="4" y="4" width="182" height="332" rx="30" fill="#0B1C36" stroke="#FFFFFF" stroke-width="6"/>'
             f'<rect x="18" y="24" width="154" height="292" rx="18" fill="#E8F1FB"/><rect x="70" y="12" width="50" height="8" rx="4" fill="#2B3E5C"/></svg>')
    mini = (f'<svg viewBox="0 0 70 86" width="100%" height="100%"><rect x="3" y="3" width="64" height="80" rx="8" fill="#FFFFFF" stroke="{GOLD}" stroke-width="4"/>'
            f'<rect x="14" y="18" width="42" height="6" rx="3" fill="{LINE}"/><rect x="14" y="32" width="42" height="6" rx="3" fill="{LINE}"/><rect x="14" y="46" width="30" height="6" rx="3" fill="{LINE}"/></svg>')

    def doc(cid, x, title):
        return box(cid, x, 670, 200, 250,
                   f'<svg viewBox="0 0 200 250" width="100%" height="100%"><rect x="4" y="4" width="192" height="242" rx="14" fill="#FFFFFF"/>'
                   + "".join(f'<rect x="24" y="{88 + k * 26}" width="{150 - (k % 2) * 40}" height="10" rx="5" fill="{LINE}"/>' for k in range(4))
                   + f'<rect x="24" y="214" width="150" height="3" fill="{NAVY}"/>'
                   f'<path class="sig" d="M30 206 Q44 176 56 204 T86 196 Q96 186 104 204 T140 196" stroke="{NAVY2}" stroke-width="5" fill="none" stroke-linecap="round" stroke-dasharray="260" stroke-dashoffset="260"/></svg>'
                   f'<span class="doct">{title}</span>', "docw")
    pricetag = (f'<svg viewBox="0 0 260 130" width="100%" height="100%"><path d="M40 6 H250 Q256 6 256 12 V118 Q256 124 250 124 H40 L4 65 Z" fill="{GOLD}"/>'
                f'<circle cx="40" cy="65" r="10" fill="{NAVY}"/></svg>')
    S["s6"] = (
        box("bn1", 0, 0, 1080, 1920,
            box("laptop", 210, 680, 540, 380, laptop)
            + box("bub", 640, 630, 140, 90, '<i></i><i></i><i></i>', "bubble"), "grp")
        + box("bn2", 0, 0, 1080, 1920,
              box("printer", 300, 660, 360, 40, "", "printer")
              + box("rcwrap", 330, 690, 300, 420, box("rc", 0, 0, 300, 400, receipt), "clipbox")
              + box("seal", 560, 860, 170, 170, seal) + box("seal-lbl", 545, 1032, 200, 50, tag("DIBANTU", GREEND), "center")
              + box("rc-tag", 250, 1140, 460, 60, tag("beban lebih ringan", GOLD, NAVY), "center"), "grp")
        + box("bn3", 0, 0, 1080, 1920,
              box("bat-lbl", 290, 690, 380, 50, "DANA PUSAKA", "goldlbl")
              + box("battery", 290, 760, 380, 190, battery)
              + box("bat-pct", 310, 790, 320, 130, "0%", "pct")
              + box("bat-tag", 240, 1000, 480, 60, tag("tampung kos urus pusaka", GREEND), "center"), "grp")
        + box("bn4", 0, 0, 1080, 1920,
              box("flock", 170, 760, 230, 200, folderlock)
              + box("fly", 250, 800, 70, 86, mini)
              + box("phone", 556, 650, 214, 384, phone)
              + box("notif", 572, 760, 182, 150, f'<span class="ni">{ico("file", 34, GOLD, 2.4)}</span><b>Salinan</b><small>untuk awak</small>', "notif"), "grp")
        + box("bn5", 0, 0, 1080, 1920,
              doc("dw1", 250, "WASI") + doc("dw2", 510, "WASIAT")
              + box("ptag", 350, 960, 260, 130, pricetag) + box("ptag-t", 390, 960, 220, 130, "RM0", "ptagt")
              + box("free", 350, 1110, 260, 60, tag("PERCUMA*", GREEND, size=34), "center")
              + box("free-note", 200, 1185, 560, 50, '<span class="ital">*ikut pakej yang diambil</span>', "center"), "grp")
    )
    # ---- S7 ring of badges
    cx, cy, R = 480, 900, 236
    import math
    labels = [("board", "Penerangan"), ("heart", "Khairiat"), ("battery", "Dana pusaka"), ("lock", "Bilik kebal"), ("usercheck", "Wasi"), ("scroll", "Wasiat")]
    ring = [f'<svg class="abs" data-layout-ignore style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">']
    pts = []
    for i in range(6):
        a = math.radians(-90 + i * 60)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        pts.append((x, y))
        ring.append(f'<line class="spoke" id="sp{i}" x1="{cx}" y1="{cy}" x2="{x:.0f}" y2="{y:.0f}" stroke="{GOLD}" stroke-width="4" stroke-dasharray="6 8" opacity="0"/>')
    ring.append("</svg>")
    badges = "".join(
        box(f"bd{i}", round(x - 60), round(y - 60), 120, 120, ico(n, 54, NAVY, 2.2), "badge")
        + box(f"bl{i}", round(x - 100), round(y + 64), 200, 40, lbl, "blbl")
        for i, ((x, y), (n, lbl)) in enumerate(zip(pts, labels)))
    S["s7"] = "".join(ring) + badges + box("emb", cx - 95, cy - 95, 190, 190,
                                             f'{ico("check", 40, NAVY, 4)}<b>WASITAH</b>', "emblem")
    # ---- S8 balance + ice cube
    scale_svg = (f'<svg viewBox="0 0 560 440" width="100%" height="100%"><rect x="270" y="60" width="20" height="330" rx="8" fill="{GOLD}"/>'
                 f'<path d="M200 420 H360 L330 386 H230 Z" fill="{GOLD}"/>'
                 f'<g id="beam"><rect x="60" y="56" width="440" height="14" rx="7" fill="{GOLD2}"/>'
                 f'<g id="panL"><line x1="80" y1="64" x2="40" y2="210" stroke="#C9D5E6" stroke-width="3"/><line x1="80" y1="64" x2="120" y2="210" stroke="#C9D5E6" stroke-width="3"/>'
                 f'<path d="M20 210 H140 Q130 250 80 250 Q30 250 20 210 Z" fill="#C9D5E6"/>'
                 f'<g id="w-doc" opacity="0"><rect x="52" y="140" width="56" height="70" rx="6" fill="#FFFFFF"/><rect x="62" y="156" width="36" height="5" rx="2" fill="{LINE}"/>'
                 f'<rect x="62" y="168" width="36" height="5" rx="2" fill="{LINE}"/><rect x="62" y="180" width="26" height="5" rx="2" fill="{LINE}"/></g></g>'
                 f'<g id="panR"><line x1="480" y1="64" x2="440" y2="210" stroke="#C9D5E6" stroke-width="3"/><line x1="480" y1="64" x2="520" y2="210" stroke="#C9D5E6" stroke-width="3"/>'
                 f'<path d="M420 210 H540 Q530 250 480 250 Q430 250 420 210 Z" fill="#C9D5E6"/>'
                 f'<g id="w-coin" opacity="0">' + "".join(f'<ellipse cx="480" cy="{200 - k * 14}" rx="34" ry="10" fill="{GOLD if k % 2 else GOLD2}" stroke="#B9801F" stroke-width="2"/>' for k in range(4))
                 + '</g></g></g>'
                 f'<circle cx="280" cy="63" r="16" fill="{GOLD}"/></svg>')
    house = (f'<svg viewBox="0 0 200 170" width="100%" height="100%"><path d="M100 10 L190 80 L10 80 Z" fill="{RED}"/><rect x="28" y="78" width="144" height="86" rx="4" fill="{CREAM}"/>'
             f'<rect x="86" y="108" width="28" height="56" rx="3" fill="{GREEN}"/><rect x="42" y="96" width="30" height="26" rx="3" fill="{GOLD2}"/><rect x="128" y="96" width="30" height="26" rx="3" fill="{GOLD2}"/></svg>')
    ice = (f'<svg viewBox="0 0 360 360" width="100%" height="100%"><rect x="10" y="10" width="340" height="340" rx="40" fill="#BFE3FF" opacity=".72"/>'
           f'<path d="M40 60 L120 40" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" opacity=".8"/>'
           f'<path d="M40 90 L60 84" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" opacity=".8"/>'
           f'<g id="cracks" opacity="0" stroke="#FFFFFF" stroke-width="5" fill="none" stroke-linecap="round"><path d="M180 10 L160 80 L200 130 L170 190"/><path d="M350 200 L290 220 L260 270"/><path d="M10 250 L70 240 L90 300"/></g></svg>')
    S["s8"] = (
        box("scale", 200, 660, 560, 440, scale_svg)
        + box("sc-l", 160, 930, 220, 50, "DOKUMEN", "goldlbl") + box("sc-r", 580, 930, 220, 50, "KEWANGAN", "goldlbl")
        + box("sc-ok", 444, 600, 72, 72, ico("check", 42, "#FFFFFF", 4), "okdot")
        + box("house", 360, 780, 240, 204, house)
        + box("ice", 300, 700, 360, 360, ice)
        + box("beku", 330, 1090, 300, 60, tag("TERBEKU", "#3D7FBF"), "center")
        + box("lega", 330, 1090, 300, 60, tag("risiko berkurang", GREEND), "center")
        + "".join(box(f"spk{i}", x, y, 40, 40, f'<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 Q23 17 40 20 Q23 23 20 40 Q17 23 0 20 Q17 17 20 0 Z" fill="{GOLD2}"/></svg>')
                  for i, (x, y) in enumerate([(330, 760), (620, 800), (640, 980)]))
    )
    # ---- S9 harga
    ticket = (f'<svg viewBox="0 0 600 260" width="100%" height="100%"><path d="M20 0 H580 Q600 0 600 20 V100 A30 30 0 0 0 600 160 V240 Q600 260 580 260 H20 Q0 260 0 240 V160 A30 30 0 0 0 0 100 V20 Q0 0 20 0 Z" fill="{GOLD}"/>'
              f'<rect x="40" y="18" width="520" height="224" rx="14" fill="none" stroke="{NAVY}" stroke-width="3" stroke-dasharray="10 10" opacity=".3"/></svg>')
    dots = "".join(f'<i id="dt{k}"></i>' for k in range(180))
    donut = (f'<svg viewBox="0 0 240 240" width="100%" height="100%"><circle cx="120" cy="120" r="96" fill="none" stroke="{NAVY2}" stroke-width="26"/>'
             f'<circle id="donutc" cx="120" cy="120" r="96" fill="none" stroke="{GOLD}" stroke-width="26" stroke-linecap="round" '
             f'stroke-dasharray="604" stroke-dashoffset="604" transform="rotate(-90 120 120)"/></svg>')
    S["s9"] = (
        box("ticket", 180, 650, 600, 260, ticket)
        + box("tk-from", 180, 676, 600, 40, "bermula dari", "tkfrom")
        + box("tk-price", 180, 714, 600, 126, "RM32.40", "tkprice") + box("tk-unit", 180, 842, 600, 46, "sebulan", "tkunit")
        + box("perday", 180, 932, 600, 50, '<span class="ital">≈ RM1.08 sehari</span>', "center")
        + box("donut", 360, 990, 240, 240, donut) + box("dn-t", 360, 1060, 240, 110, '<b>180</b><small>bulan</small>', "dnt")
        + box("dn-tag", 150, 1080, 190, 60, tag("15 tahun", NAVY2), "center")
        + box("dgrid", 222, 650, 536, 430, dots, "dotgrid")
        + box("lg1", 222, 1092, 260, 40, '<i class="sw a"></i>sudah dibayar', "legend")
        + box("lg2", 500, 1092, 260, 40, '<i class="sw b"></i>baki', "legend")
        + box("gr-tag", 222, 1150, 536, 64, tag("baki tak perlu dihabiskan ✓", GREEND, size=32), "center")
    )
    # ---- S10 toggle + end card
    S["s10"] = (
        box("toggle", 230, 720, 500, 130, '<span class="tg-l">menyesal</span><span class="tg-r">rancang awal</span><span class="knob" id="knob"></span>', "toggle")
        + box("ripple", 0, 0, 90, 90, "", "ripple")
        + box("cursor", 640, 1100, 46, 60, f'<svg viewBox="0 0 40 52" width="100%" height="100%"><path d="M4 2 L4 40 L14 31 L21 48 L28 45 L21 29 L34 29 Z" fill="#fff" stroke="{NAVY}" stroke-width="3.4" stroke-linejoin="round"/></svg>')
        + box("end-umb", 300, 660, 360, 146, umbrella())
        + box("end-wm", 120, 830, 720, 120, "WASITAH", "endwm")
        + box("end-sub", 120, 950, 720, 50, "KHAIRIAT PUSAKA", "endsub")
        + box("end-line", 380, 1022, 200, 4, "", "endline")
        + box("end-co", 120, 1044, 720, 50, "Syarikat Wasiyyah Berhad", "endco")
    )
    return S


def fam_group(px, y0=640):
    """Cloud + rain + umbrella + frame (frame top at y0+220)."""
    return (box(f"{px}-cloud", 330, y0 - 20, 300, 120, cloud())
            + box(f"{px}-rain", 290, y0 + 90, 400, 130, rain(px), "rainbox")
            + box(f"{px}-umb", 245, y0 + 40, 470, 190, umbrella())
            + box(f"{px}-frame", 260, y0 + 220, 440, 330, frame(px, "sad")))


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
        for i, part in enumerate(seg.split(" ")):
            if part == "":
                continue
            if i == 0 and not seg.startswith(" ") and words and not cls and not part[0].isalnum():
                words[-1].append((part, cls))
            else:
                words.append([(part, cls)])
    marks = []
    out = []
    for wi, w in enumerate(words):
        inner = ""
        for t, c in w:
            if c:
                inner += f'<span class="mk {c}"><i></i><b>{t}</b></span>'
                marks.append(wi)
            else:
                inner += t
        out.append(f'<span class="w">{inner}</span>')
    return " ".join(out), len(words), marks


def wav_len(name):
    with wave.open(str(ROOT / "assets" / "sfx" / f"{name}.wav")) as w:
        return w.getnframes() / w.getframerate()


# (beat, keyword index or None, offset s, sound, volume)  keyword index -> time of that highlight sweep
SFX_SPEC = [
    ("hook1", None, 1.2, "swish", 0.16),
    ("hook2", None, 0.25, "whoosh", 0.18), ("hook2", 0, 0.1, "ding", 0.16),
    ("real1", None, 0.2, "whoosh", 0.2), ("real2", None, 0.3, "riser", 0.2), ("real2", 0, 0.1, "impact", 0.26),
    ("real3", None, 0.3, "pop", 0.28), ("real4", None, 0.3, "pop", 0.28), ("real5", None, 0.3, "pop", 0.28), ("real5", 0, 0.2, "stamp", 0.3),
    ("real6", None, 0.25, "swish", 0.18),
    ("brand1", None, 0.3, "whoosh", 0.24), ("brand1", None, 0.75, "impact", 0.24), ("brand1", None, 0.85, "ding", 0.24),
    ("brand2", None, 0.3, "swish", 0.18), ("brand2", None, 1.1, "ding", 0.22),
    ("beza1", None, 0.2, "pop", 0.24), ("beza1", None, 0.9, "swish", 0.16), ("beza1", 0, 0.3, "pop", 0.2),
    ("beza2", None, 0.5, "tick", 0.3), ("beza2", None, 0.8, "tick", 0.3), ("beza2", None, 1.1, "tick", 0.3), ("beza2", None, 1.7, "lock", 0.3),
    ("beza2", None, 1.9, "ding", 0.2),
    ("beza3", None, 0.2, "whoosh", 0.18), ("beza3", None, 0.8, "riser", 0.14), ("beza3", None, 2.1, "ding", 0.24),
    ("m0", None, 0.2, "pop", 0.22),
] + [("m0", None, 0.3 + 0.12 * k, "tick", 0.22) for k in range(6)] + [
    ("m1", None, 0.15, "whoosh", 0.2), ("m1", None, 0.6, "pop", 0.22),
    ("m2", None, 0.3, "riser", 0.12), ("m2", None, 1.5, "stamp", 0.4), ("m2", None, 1.9, "pop", 0.22),
    ("m3", None, 0.3, "riser", 0.2), ("m3", None, 1.8, "ding", 0.24),
    ("m4", None, 0.2, "lock", 0.28), ("m4", None, 1.0, "swish", 0.2), ("m4", None, 1.6, "ding", 0.22),
    ("m5", None, 0.6, "swish", 0.16), ("m5", None, 1.2, "swish", 0.16), ("m5", None, 1.9, "cash", 0.3), ("m5", None, 2.2, "pop", 0.26),
] + [("sum1", None, 0.6 + 0.4 * k, "pop", 0.24) for k in range(6)] + [
    ("sum1", None, 3.2, "ding", 0.24),
    ("why1", None, 0.25, "whoosh", 0.18), ("why2", None, 0.45, "pop", 0.26), ("why2", None, 0.95, "pop", 0.26), ("why2", None, 1.5, "ding", 0.24),
    ("why3", None, 0.3, "lock", 0.2), ("why3", None, 1.2, "impact", 0.2), ("why3", None, 1.4, "whoosh", 0.18), ("why3", None, 1.8, "ding", 0.22),
    ("price1", None, 0.2, "whoosh", 0.2), ("price1", None, 0.5, "clock", 0.14), ("price1", None, 1.6, "cash", 0.3),
    ("price2", None, 0.3, "riser", 0.14), ("price2", None, 1.6, "ding", 0.22),
    ("price3", None, 0.3, "clock", 0.16), ("price3", None, 2.3, "whoosh", 0.18), ("price3", None, 3.2, "ding", 0.24),
    ("price4", None, 0.3, "whoosh", 0.22), ("price4", None, 0.8, "ding", 0.24),
    ("cta1", None, 2.5, "tick", 0.4), ("cta1", None, 2.55, "pop", 0.3),
    ("cta2", None, 0.3, "riser", 0.18), ("cta2", None, 1.0, "impact", 0.26), ("cta2", None, 1.05, "ding", 0.24),
]


def main():
    B, E, MK = {}, {}, {}
    t = 0.0
    caps = []
    for key, sec, text, extra in BEATS:
        html, n, marks = caption_html(text)
        dur = 0.7 + 0.3 * n + extra
        B[key], E[key] = round(t, 3), round(t + dur, 3)
        MK[key] = [round(t + 0.45 + m * SWEEP_GAP, 3) for m in marks]
        caps.append(f'<div class="cap" id="cap-{key}">{html}</div>')
        t += dur
    DUR = round(t + 0.2, 2)

    secs = [(key, sec) for key, sec, *_ in BEATS if sec is not None]
    seg_html = "".join(f'<span class="seg"><i id="seg{i}"></i></span>' for i in range(len(SECTIONS)))
    lbl_html = "".join(f'<span class="slbl" id="slbl{i}">{i + 1:02d} / {len(SECTIONS):02d}  ·  {name}</span>' for i, name in enumerate(SECTIONS))

    S = scenes_html()
    clips = []
    for sid, first, last in SCENES:
        start, end = B[first], E[last]
        clips.append(f'<div id="{sid}" class="clip scene" data-start="{start:g}" data-duration="{round(end - start, 3):g}" data-track-index="1">{S[sid]}</div>')
    g0, g1 = B["real6"], E["brand2"]
    clips.append(f'<div id="fg" class="clip scene" data-start="{g0:g}" data-duration="{round(g1 - g0, 3):g}" data-track-index="2">{fam_group("g1")}'
                 + box("route", 250, 1196, 460, 48, '<span class="rt"><i id="rt-fill"></i></span><span class="pin" id="pin"></span><span class="flag" id="flag"></span>', "route")
                 + box("rt-a", 200, 1150, 140, 36, "MULA", "rtl") + box("rt-b", 620, 1150, 140, 36, "SELESAI", "rtl r") + "</div>")
    p0, p1 = B["price4"], E["price4"]
    clips.append(f'<div id="fg2" class="clip scene" data-start="{p0:g}" data-duration="{round(p1 - p0, 3):g}" data-track-index="2">{fam_group("g2")}</div>')

    cues = []
    for key, idx, off, name, vol in SFX_SPEC:
        base = MK[key][idx] if idx is not None else B[key]
        cues.append((round(base + off, 3), name, vol))
    for key, _ in secs[1:]:
        cues.append((round(max(0, B[key] - 0.1), 3), "whoosh", 0.12))
    lines, lanes = [], []
    for i, (st, name, vol) in enumerate(sorted(cues)):
        d = round(min(wav_len(name), DUR - st), 3)
        lane = next((k for k, end in enumerate(lanes) if end <= st), None)
        if lane is None:
            lanes.append(0)
            lane = len(lanes) - 1
        lanes[lane] = st + d
        lines.append(f'      <audio id="sfx{i:02d}" class="clip" src="assets/sfx/{name}.wav" data-start="{st}" data-duration="{d}" '
                     f'data-volume="{vol}" data-audio-group="sfx" data-track-index="{4 + lane}"></audio>')

    src = (ROOT / "tools" / "page.src.html").read_text()
    js = (ROOT / "tools" / "timeline.js").read_text()
    out = (src.replace("[[SCENES]]", "\n".join(clips)).replace("[[CAPTIONS]]", "\n".join(caps))
           .replace("[[SEGS]]", seg_html).replace("[[SLBLS]]", lbl_html)
           .replace("[[SFX]]", "\n".join(lines)).replace("[[TIMELINE]]", js)
           .replace("[[B]]", json.dumps(B)).replace("[[E]]", json.dumps(E)).replace("[[MK]]", json.dumps(MK))
           .replace("[[SECS]]", json.dumps([k for k, _ in secs])).replace("[[DUR]]", f"{DUR:g}"))
    assert not re.search(r"\[\[[A-Z0-9_]+\]\]", out), re.findall(r"\[\[[A-Z0-9_]+\]\]", out)[:5]
    (ROOT / "index.html").write_text(out)
    (ROOT / "tools" / "beats.json").write_text(json.dumps({"B": B, "E": E, "DUR": DUR}, indent=1))
    print(f"index.html written: {len(BEATS)} beats, {DUR}s, {len(cues)} sfx on {len(lanes)} lanes")


if __name__ == "__main__":
    main()
