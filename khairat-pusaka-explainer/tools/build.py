"""Build index.html for the Khairat Pusaka explainer (light, mono, flat-illustration style).

Everything is driven by BEATS: each beat is one caption line that types in word by word,
plus the illustration actions it triggers. Edit a caption or an action, then run:

    python3 tools/build.py            # writes index.html + tools/timing.json
    python3 tools/music.py            # re-makes the music bed to the new length

Caption markup: *teal*  !orange!  ~blue~  and " / " forces a line break.
Action timing: a number = seconds after the beat starts; "w3" = when word 3 (0-based) appears;
"end" = when the whole line has appeared; "w3+0.2" adds an offset.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

WPS = 0.14          # seconds between words
LEAD = 0.25         # gap before the first beat of a new scene
NAVY, TEAL, ORANGE, BLUE = "#1F2B45", "#1E8C7E", "#E0561B", "#3B82C4"

# ---------------------------------------------------------------- illustrations (SVG)
HOUSE = """<svg width="210" height="180" viewBox="0 0 210 180"><rect x="140" y="22" width="20" height="40" fill="#B84A3E"/>
<polygon points="12,86 105,12 198,86" fill="#D9564A"/><rect x="32" y="80" width="146" height="92" rx="6" fill="#FFF4DA"/>
<rect x="48" y="100" width="34" height="28" rx="4" fill="#F6CF62"/><rect x="128" y="100" width="34" height="28" rx="4" fill="#F6CF62"/>
<rect x="90" y="116" width="30" height="56" rx="4" fill="#1E8C7E"/><circle cx="113" cy="146" r="3" fill="#fff"/></svg>"""
CAR = """<svg width="220" height="140" viewBox="0 0 220 140"><rect x="52" y="14" width="112" height="56" rx="18" fill="#5B7FDB"/>
<rect x="64" y="24" width="40" height="30" rx="6" fill="#DCE6FF"/><rect x="112" y="24" width="40" height="30" rx="6" fill="#DCE6FF"/>
<rect x="10" y="54" width="200" height="56" rx="22" fill="#6A8CE6"/><circle cx="58" cy="112" r="22" fill="#1F2B45"/><circle cx="58" cy="112" r="8" fill="#C9D3E6"/>
<circle cx="162" cy="112" r="22" fill="#1F2B45"/><circle cx="162" cy="112" r="8" fill="#C9D3E6"/><rect x="190" y="68" width="14" height="10" rx="4" fill="#FFE08A"/></svg>"""
MONEY = """<svg width="180" height="110" viewBox="0 0 180 110"><rect x="16" y="4" width="158" height="84" rx="12" fill="#3FA06A"/>
<rect x="4" y="18" width="158" height="84" rx="12" fill="#6BCB8B"/><circle cx="83" cy="60" r="26" fill="#3FA06A"/>
<text x="83" y="69" text-anchor="middle" font-family="KPM" font-weight="800" font-size="24" fill="#E9FFF0">RM</text></svg>"""
LOCK = """<svg width="240" height="270" viewBox="0 0 240 270"><path d="M62 118V82a58 58 0 0 1 116 0v36" fill="none" stroke="#8C98AD" stroke-width="26" stroke-linecap="round"/>
<rect x="22" y="110" width="196" height="150" rx="30" fill="#E0561B"/><rect x="22" y="110" width="196" height="30" rx="15" fill="#F07A44"/>
<circle cx="120" cy="178" r="20" fill="#1F2B45"/><rect x="111" y="186" width="18" height="40" rx="8" fill="#1F2B45"/></svg>"""
SNOW = """<svg width="100%" height="100%" viewBox="0 0 100 100"><g stroke="#8CC8F2" stroke-width="8" stroke-linecap="round" fill="none">
<path d="M50 8v84M14 29l72 42M14 71l72-42"/><path d="M38 14l12 10 12-10M38 86l12-10 12 10"/></g></svg>"""
CAL = """<svg width="170" height="170" viewBox="0 0 170 170"><rect x="10" y="22" width="150" height="138" rx="18" fill="#fff" stroke="#E3E8F0" stroke-width="4"/>
<rect x="10" y="22" width="150" height="44" rx="18" fill="#E0561B"/><rect x="10" y="48" width="150" height="18" fill="#E0561B"/>
<rect x="42" y="8" width="12" height="32" rx="6" fill="#1F2B45"/><rect x="116" y="8" width="12" height="32" rx="6" fill="#1F2B45"/>
<g fill="#C7D0DE"><circle cx="45" cy="92" r="8"/><circle cx="85" cy="92" r="8"/><circle cx="125" cy="92" r="8"/><circle cx="45" cy="128" r="8"/><circle cx="85" cy="128" r="8"/></g>
<circle cx="125" cy="128" r="11" fill="#E0561B"/></svg>"""
PEOPLE = """<svg width="170" height="150" viewBox="0 0 170 150"><circle cx="40" cy="48" r="22" fill="#F2C9A5"/><rect x="14" y="76" width="52" height="66" rx="22" fill="#5B7FDB"/>
<circle cx="130" cy="48" r="22" fill="#F2C9A5"/><rect x="104" y="76" width="52" height="66" rx="22" fill="#E0A33B"/>
<circle cx="85" cy="40" r="24" fill="#E9BB95"/><rect x="57" y="70" width="56" height="74" rx="24" fill="#1E8C7E"/>
<path d="M62 18l14 10M108 18l-14 10" stroke="#E0561B" stroke-width="6" stroke-linecap="round"/></svg>"""
TANGLE = """<svg width="150" height="160" viewBox="0 0 150 160"><rect x="18" y="8" width="114" height="144" rx="14" fill="#fff" stroke="#D7DEE9" stroke-width="5"/>
<path d="M36 40h60M36 60h78" stroke="#C7D0DE" stroke-width="7" stroke-linecap="round"/>
<path d="M36 96c20-26 40 26 58 0s-30-30-36 0 40 34 56 10" fill="none" stroke="#E0561B" stroke-width="6" stroke-linecap="round"/></svg>"""
WALLET = """<svg width="170" height="150" viewBox="0 0 170 150"><rect x="14" y="36" width="142" height="100" rx="18" fill="#A86B3C"/>
<rect x="14" y="36" width="142" height="26" rx="13" fill="#C3864F"/><rect x="104" y="72" width="52" height="38" rx="12" fill="#8A5530"/>
<circle cx="124" cy="91" r="7" fill="#F6CF62"/><circle cx="52" cy="26" r="20" fill="#F6CF62" stroke="#E0A33B" stroke-width="5"/>
<path d="M30 112h46" stroke="#E0561B" stroke-width="7" stroke-linecap="round"/><path d="M64 100l14 12-14 12" fill="none" stroke="#E0561B" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
BULB = """<svg width="230" height="290" viewBox="0 0 230 290"><g stroke="#F2C14E" stroke-width="10" stroke-linecap="round">
<path d="M115 6v26M24 44l18 18M206 44l-18 18M4 128h26M200 128h26"/></g>
<path d="M115 52a74 74 0 0 0-44 134c10 8 14 18 14 30h60c0-12 4-22 14-30a74 74 0 0 0-44-134z" fill="#FFD35C"/>
<path d="M92 124c10 16 36 16 46 0" fill="none" stroke="#E0A33B" stroke-width="7" stroke-linecap="round"/>
<rect x="85" y="222" width="60" height="22" rx="8" fill="#8C98AD"/><rect x="92" y="248" width="46" height="20" rx="8" fill="#6B778D"/></svg>"""
SPARK = """<svg width="100%" height="100%" viewBox="0 0 40 40"><path d="M20 0c2 12 8 18 20 20-12 2-18 8-20 20-2-12-8-18-20-20C12 18 18 12 20 0z" fill="#F2C14E"/></svg>"""
PHONE = """<svg width="300" height="540" viewBox="0 0 300 540"><rect x="10" y="10" width="280" height="520" rx="46" fill="#1F2B45"/>
<rect x="28" y="56" width="244" height="430" rx="22" fill="#EEF4FB"/><rect x="118" y="26" width="64" height="12" rx="6" fill="#3A4660"/>
<circle cx="150" cy="170" r="62" fill="#1E8C7E"/><text x="150" y="194" text-anchor="middle" font-family="KPM" font-weight="800" font-size="66" fill="#fff">W</text>
<text x="150" y="282" text-anchor="middle" font-family="KPM" font-weight="800" font-size="31" fill="#1F2B45">Wasiyyah</text>
<text x="150" y="318" text-anchor="middle" font-family="KPM" font-weight="600" font-size="21" fill="#7A879C">memanggil...</text>
<circle cx="150" cy="420" r="40" fill="#2FB36B"/><path d="M134 410c4 14 14 24 28 28l8-8c2-2 5-2 7-1l9 5c2 1 3 4 1 6l-6 8c-24 2-56-30-54-54l8-6c2-2 5-1 6 1l5 9c1 2 1 5-1 7z" fill="#fff" transform="translate(-14 -18) scale(1.05)"/></svg>"""
WAVE_L = """<svg width="110" height="220" viewBox="0 0 110 220"><g fill="none" stroke="#1E8C7E" stroke-width="10" stroke-linecap="round">
<path d="M80 70a50 50 0 0 0 0 80"/><path d="M50 40a90 90 0 0 0 0 140"/></g></svg>"""
WAVE_R = WAVE_L.replace('<g fill', '<g transform="translate(110 0) scale(-1 1)" fill')
DOC = """<div class="dhd">{title}</div><div class="dln" style="width:82%"></div><div class="dln" style="width:64%"></div>
<div class="dln" style="width:74%"></div><div class="dln" style="width:50%"></div>"""
SEAL = """<svg width="100%" height="100%" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="#1E8C7E"/><circle cx="50" cy="50" r="36" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="4 6"/>
<path d="M32 51l12 12 24-26" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
BUILDING = """<svg width="84" height="84" viewBox="0 0 84 84"><polygon points="6,30 42,8 78,30" fill="#5B6B85"/><rect x="10" y="30" width="64" height="8" fill="#7A879C"/>
<g fill="#9AA6BA"><rect x="16" y="40" width="9" height="30"/><rect x="31" y="40" width="9" height="30"/><rect x="45" y="40" width="9" height="30"/><rect x="59" y="40" width="9" height="30"/></g>
<rect x="8" y="70" width="68" height="8" rx="2" fill="#5B6B85"/></svg>"""
SCALE = """<svg width="84" height="84" viewBox="0 0 84 84"><g stroke="#5B6B85" stroke-width="5" stroke-linecap="round" fill="none"><path d="M42 12v60M22 72h40M14 24h56"/>
<path d="M14 24L4 50h20zM70 24l-10 26h20z" fill="#C7D0DE"/></g><circle cx="42" cy="12" r="6" fill="#5B6B85"/></svg>"""
ROUTE = """<svg width="84" height="84" viewBox="0 0 84 84"><path d="M18 64c20 0 6-40 48-40" fill="none" stroke="#9AA6BA" stroke-width="5" stroke-dasharray="6 7" stroke-linecap="round"/>
<path d="M18 46a12 12 0 0 1 12 12c0 9-12 20-12 20S6 67 6 58a12 12 0 0 1 12-12z" fill="#5B6B85"/><circle cx="18" cy="58" r="4" fill="#fff"/>
<path d="M66 6a12 12 0 0 1 12 12c0 9-12 20-12 20S54 27 54 18A12 12 0 0 1 66 6z" fill="#E0561B"/><circle cx="66" cy="18" r="4" fill="#fff"/></svg>"""
SHIELD = """<svg width="200" height="230" viewBox="0 0 200 230"><path d="M100 8l84 30v62c0 62-38 102-84 122C54 202 16 162 16 100V38z" fill="#1E8C7E"/>
<path d="M100 8l84 30v62c0 62-38 102-84 122z" fill="#18766A"/><path d="M60 114l28 28 54-58" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
HAND = """<svg width="150" height="170" viewBox="0 0 150 170"><path d="M58 18c0-10 16-10 16 0v58l6-2c0-10 16-10 16 0v6c2-9 16-9 16 1v6c3-8 16-6 16 3v34c0 26-18 44-44 44-20 0-32-10-42-26L26 104c-6-10 6-20 14-12l18 18z" fill="#FFE0C4" stroke="#1F2B45" stroke-width="6" stroke-linejoin="round"/></svg>"""
XB = """<svg width="100%" height="100%" viewBox="0 0 60 60"><circle cx="30" cy="30" r="28" fill="#E0561B"/><path d="M20 20l20 20M40 20L20 40" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>"""
CHK = """<svg width="100%" height="100%" viewBox="0 0 60 60"><circle cx="30" cy="30" r="28" fill="#1E8C7E"/><path d="M17 31l9 9 17-19" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
PHONE_ICO = """<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>"""


def odo(id_, chars, w=118, h=164, fs=112):
    out = []
    for i, c in enumerate(chars):
        if c.isdigit():
            strip = "".join(f'<b style="height:{h}px;line-height:{h}px">{d % 10}</b>' for d in range(20))
            out.append(f'<div class="ob" style="width:{w}px;height:{h}px"><div class="os" data-layout-ignore id="{id_}-d{i}" style="font-size:{fs}px">{strip}</div></div>')
        else:
            ww = w if c != "." else int(w * 0.55)
            out.append(f'<div class="ob st" style="width:{ww}px;height:{h}px;font-size:{fs}px;line-height:{h}px">{c}</div>')
    return f'<div class="odo" id="{id_}">' + "".join(out) + "</div>"


def ctr(top, inner, cls=""):
    return f'<div class="ctr {cls}" style="top:{top}px">{inner}</div>'


SCENES = {}
SCENES["harta"] = (
    ctr(650, f'''<div class="fl"><div class="card" id="h-card" style="width:700px;height:480px">
  <div class="chd" style="background:{NAVY}">HARTA ARWAH</div>
  <div class="ab" id="h-house" style="left:50px;top:112px">{HOUSE}</div>
  <div class="ab" id="h-car" style="left:430px;top:160px">{CAR}</div>
  <div class="ab" id="h-money" style="left:262px;top:330px">{MONEY}</div></div></div>''')
    + f'<div class="ab sp" id="h-sp1" style="left:150px;top:610px;width:54px;height:54px">{SPARK}</div>'
    + f'<div class="ab sp" id="h-sp2" style="left:880px;top:640px;width:38px;height:38px">{SPARK}</div>'
    + ctr(760, f'<div id="h-lock">{LOCK}</div>')
    + ctr(1190, f'<span class="pill" id="h-pill" style="background:#fff;color:{TEAL};border:4px solid {TEAL}">proses tuntutan wajib</span>')
)
SCENES["beku"] = (
    ctr(740, f'<div class="fl" style="position:relative">{odo("b-odo", "RM90")}<div id="b-frost"></div></div>')
    + ctr(940, f'<span class="pill" id="b-bil" style="background:{NAVY};color:#fff;font-size:50px;letter-spacing:.12em">BILION</span>')
    + "".join(f'<div class="ab" id="b-s{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px">{SNOW}</div>'
              for i, (x, y, s) in enumerate([(70, 620, 110), (890, 640, 90), (110, 950, 80), (880, 930, 110)]))
    + ctr(1130, f'<span class="pill" id="b-pill" style="background:{ORANGE};color:#fff">tak dapat diurus waris</span>')
)
ROWS_P = ["sijil kematian &amp; dokumen", "kumpul <i style='color:%s'>semua</i> waris" % ORANGE, "pilih saluran ikut nilai harta",
          "bicara, bon, letter admin", "baru dapat surat kuasa"]
SCENES["proses"] = (
    ctr(640, '<div class="fl"><div class="card" id="p-card" style="width:780px">'
        f'<div class="chd" style="background:{ORANGE}">PROSES BIASA</div>'
        + "".join(f'<div class="row" id="p-r{i}"><span class="nb">{i + 1}</span><span>{t}</span></div>' for i, t in enumerate(ROWS_P))
        + '</div></div>')
    + f'<div class="ab" id="p-cal" style="left:800px;top:570px">{CAL}</div>'
    + ctr(840, f'<div id="p-stamp" data-layout-allow-overlap><small>6 BULAN –</small>1 TAHUN+</div>')
)
TILES = [("s-t0", PEOPLE, "tiada<br>muafakat"), ("s-t1", TANGLE, "prosedur<br>rumit"), ("s-t2", WALLET, "kos &amp;<br>ulang-alik")]
SCENES["sangkut"] = (
    ctr(800, f'<div id="s-q">?</div>')
    + "".join(f'<div class="ab tile card" id="{tid}" style="left:{90 + i * 310}px;top:760px"><div class="ti">{svg}</div>'
              f'<div class="tl">{lab}</div><div class="xb" id="{tid}x">{XB}</div></div>' for i, (tid, svg, lab) in enumerate(TILES))
)
SCENES["brand"] = (
    ctr(720, f'<div id="br-bulb">{BULB}</div>')
    + ctr(720, f'''<div class="fl"><div class="card" id="br-card" style="width:680px;overflow:hidden">
  <div style="background:{NAVY};color:#fff;font-weight:800;font-size:64px;letter-spacing:.02em;padding:48px 0 40px;text-align:center">KHAIRAT<br>PUSAKA</div>
  <div style="height:12px;background:{TEAL}"></div>
  <div style="padding:34px 0 38px;text-align:center;font-size:34px;font-weight:600;color:#6B778D">oleh Wasiyyah Berhad</div></div></div>''')
    + "".join(f'<div class="ab sp" id="br-sp{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px">{SPARK}</div>'
              for i, (x, y, s) in enumerate([(160, 680, 64), (850, 660, 48), (880, 1090, 58), (130, 1060, 40)]))
)
SCENES["call"] = (
    ctr(640, f'<div class="fl"><div id="c-phone">{PHONE}</div></div>')
    + f'<div class="ab" id="c-wl" style="left:240px;top:780px;visibility:hidden">{WAVE_L}</div>'
    + f'<div class="ab" id="c-wr" style="left:730px;top:780px;visibility:hidden">{WAVE_R}</div>'
    + ctr(1215, f'<span class="pill" id="c-pill" style="background:{TEAL};color:#fff">1 panggilan sahaja</span>')
)
SCENES["az"] = (
    f'''<div class="ab" style="left:90px;top:800px;width:900px;height:320px">
<svg class="ab" style="left:0;top:0" width="900" height="320" viewBox="0 0 900 320">
  <path id="az-line" d="M90 130 C 250 30, 330 230, 450 130 S 650 30, 810 130" pathLength="1" fill="none" stroke="#C7D0DE" stroke-width="10" stroke-linecap="butt" stroke-dasharray="1" stroke-dashoffset="1"/></svg>
<div class="ab node" id="az-a" style="left:30px;top:70px;background:{NAVY}">A</div>
<div class="ab node" id="az-z" style="left:750px;top:70px;background:{TEAL}">Z</div>
<div class="ab azc" id="az-c0" style="left:236px;top:72px"><div class="cb">{CHK}</div><span>dokumen</span></div>
<div class="ab azc" id="az-c1" style="left:410px;top:112px"><div class="cb">{CHK}</div><span>permohonan</span></div>
<div class="ab azc" id="az-c2" style="left:590px;top:72px"><div class="cb">{CHK}</div><span>perbicaraan</span></div>
</div>'''
    + ctr(1180, f'<span class="pill" id="az-pill" style="background:{NAVY};color:#fff">Wasiyyah uruskan semua</span>')
)
SCENES["docs"] = (
    f'<div class="ab doc card" id="d-1" style="left:120px;top:700px;transform:rotate(-4deg)">{DOC.format(title="SURAT KUASA<br>TADBIR")}'
    f'<div class="seal" id="d-s1">{SEAL}</div></div>'
    + f'<div class="ab doc card" id="d-2" style="left:580px;top:690px;transform:rotate(4deg)">{DOC.format(title="PERINTAH<br>PEMBAHAGIAN")}'
    f'<div class="seal" id="d-s2">{SEAL}</div></div>'
)
SCENES["zero"] = (
    ctr(610, f'<span class="pill" id="z-lbl" style="background:#fff;color:{NAVY};border:4px solid #DCE3EE">kos dari syarikat kami</span>')
    + ctr(750, f'<div class="fl">{odo("z-odo", "RM0", w=150, h=210, fs=150)}</div>')
    + ctr(935, '<div id="z-stamp" data-layout-allow-overlap>ZERO COST</div>')
    + "".join(f'<div class="ab sp" id="z-sp{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px">{SPARK}</div>'
              for i, (x, y, s) in enumerate([(150, 700, 60), (860, 690, 46), (870, 1080, 56), (140, 1060, 40)]))
    + ctr(1200, f'<span class="pill" id="z-pill" style="background:{TEAL};color:#fff">tiada kos langsung</span>')
)
ROWS_T = [(BUILDING, "pergi ke Amanah Raya"), (SCALE, "cari peguam sendiri"), (ROUTE, "ke sana sini")]
SCENES["taklagi"] = ctr(660, '<div class="fl"><div class="card" id="t-card" style="width:780px">'
                        f'<div class="chd" style="background:{ORANGE}">WARIS TAK PERLU LAGI</div>'
                        + "".join(f'<div class="trow" id="t-r{i}">{ico}<span class="tt">{txt}<i class="sk" id="t-k{i}"></i></span>'
                                  f'<span class="xs" id="t-x{i}">{XB}</span></div>' for i, (ico, txt) in enumerate(ROWS_T))
                        + '</div></div>')
TIERS = [("RM30", "aset &lt; RM2 juta", "umur &lt; 60"), ("RM65", "aset &lt; RM5 juta", "umur &lt; 60"), ("RM85", "aset &lt; RM5 juta", "umur 60+")]
SCENES["harga"] = (
    ctr(600, f'<span class="pill" id="g-lbl" style="background:#FFE7A3;color:{NAVY}">serendah</span>')
    + ctr(700, odo("g-odo", "RM30", w=130, h=180, fs=124))
    + ctr(960, f'<span class="pill" id="g-p0" style="background:#fff;color:{NAVY};border:4px solid #DCE3EE">ikut nilai aset</span>'
               f'<span style="width:24px"></span><span class="pill" id="g-p1" style="background:#fff;color:{NAVY};border:4px solid #DCE3EE">ikut umur</span>')
)
PAKEJ = [("RM30", 30, "aset &lt; RM2 juta", "umur &lt; 60 tahun"), ("RM65", 65, "aset &lt; RM5 juta", "umur &lt; 60 tahun"),
         ("RM85", 85, "aset &lt; RM5 juta", "umur 60 tahun ke atas")]
SCENES["pakej"] = "".join(
    f'<div class="ab pk card" id="pk{i}" style="left:110px;top:{690 + i * 214}px"><span class="ptag">PAKEJ {i + 1}</span>'
    f'<div class="pa" id="pk-n{i}">{a}</div><div><div class="pd">{c}</div><div class="pu">{d}</div></div></div>'
    for i, (a, v, c, d) in enumerate(PAKEJ))
SCENES["bayar"] = (
    ctr(660, f'<span class="pill" id="y-lbl" style="background:#fff;color:{NAVY};border:4px solid #DCE3EE">tahun <b id="y-n" style="color:{TEAL}">0</b> / 15</span>')
    + ctr(800, '<div id="y-bar">' + "".join(f'<i class="sg" id="y-g{i}"></i>' for i in range(15)) + "</div>")
    + f'<div class="ab" id="y-pin" style="left:{124 + 5 * 56 + 24 - 32}px;top:722px"><div class="pin"><span style="transform:rotate(45deg)">!</span></div></div>'
    + ctr(930, f'<div id="y-sh">{SHIELD}</div>')
    + ctr(1190, f'<span class="pill" id="y-pill" style="background:{TEAL};color:#fff">baki tak perlu dibayar</span>')
)
SCENES["cta"] = (
    ctr(800, '<div id="k-q" class="card"><i class="dot" id="k-d0"></i><i class="dot" id="k-d1"></i><i class="dot" id="k-d2"></i></div>')
    + ctr(640, f'''<div class="fl"><div class="card" id="k-card" style="width:760px;padding:46px 50px 50px;text-align:center">
  <div id="k-av">E</div>
  <div style="font-weight:800;font-size:58px;color:{NAVY};margin-top:24px">Advisor Elsa</div>
  <div style="font-weight:600;font-size:27px;color:#6B778D;margin-top:10px">Khairat Pusaka · Wasiyyah Berhad</div>
  <div id="k-btn">{PHONE_ICO}<span>019-660 5789</span><i id="k-rip"></i></div></div></div>''')
    + f'<div class="ab" id="k-hand" style="left:720px;top:1115px">{HAND}</div>'
    + ctr(1250, f'<span class="pill" id="k-save" style="background:#FFE7A3;color:{NAVY}">save &amp; kongsi</span>')
)

# ---------------------------------------------------------------- script
BEATS = [
    dict(sec="01 · HOOK", scene="harta", cap="Bila berlaku !kematian!,",
         acts=[("bump", "#h-house", "w2"), ("bump", "#h-car", "w2+0.12"), ("bump", "#h-money", "w2+0.24", "pop"),
               ("twinkle", "#h-sp1,#h-sp2", "w2")]),
    dict(sec="01 · HOOK", scene="harta", cap="harta arwah !tak! !boleh! / terus diguna waris,",
         acts=[("slam", "#h-lock", "w2", "stamp"), ("grey", "#h-house,#h-car,#h-money", "w2+0.1"), ("shake", None, "w2+0.18")]),
    dict(sec="01 · HOOK", scene="harta", cap="kena *tuntut* ikut / proses dulu.",
         acts=[("pop", "#h-pill", "w1", "pop")]),

    dict(sec="02 · FAKTA", scene="beku", cap="Hari ini, lebih / !RM90! !bilion!",
         acts=[("pop", "#b-odo", 0.0, "pop"), ("odo", "b-odo:RM90", "w3-0.3", "tick"), ("pop", "#b-bil", "w4", "pop")]),
    dict(sec="02 · FAKTA", scene="beku", cap="harta pusaka / masih ~beku~,",
         acts=[("spin", "#b-s0,#b-s1,#b-s2,#b-s3", "w3"), ("frost", "#b-frost", "w3", "ding")]),
    dict(sec="02 · FAKTA", scene="beku", cap="tak dapat diuruskan / oleh waris.",
         acts=[("pop", "#b-pill", "w2", "pop")]),

    dict(sec="03 · PROSES BIASA", scene="proses", cap="Kalau waris urus !sendiri!, / prosesnya panjang:",
         acts=[("pop", "#p-card", 0.0, "pop")]),
    dict(sec="03 · PROSES BIASA", scene="proses", cap="sijil kematian, / kumpul semua waris,",
         acts=[("row", "#p-r0", "w0", "tick"), ("row", "#p-r1", "w2", "tick")]),
    dict(sec="03 · PROSES BIASA", scene="proses", cap="pilih saluran ikut nilai harta, / bicara, bon, letter admin,",
         acts=[("row", "#p-r2", "w0", "tick"), ("row", "#p-r3", "w5", "tick")]),
    dict(sec="03 · PROSES BIASA", scene="proses", cap="baru dapat / surat kuasa.",
         acts=[("row", "#p-r4", "w0", "tick")]),
    dict(sec="03 · PROSES BIASA", scene="proses", cap="Biasanya makan masa / !6! !bulan! ke !1! !tahun!, / atau lebih.",
         acts=[("pop", "#p-cal", 0.0, "pop"), ("dim", "#p-card", "w3"), ("seal", "#p-stamp", "w3", "stamp"), ("shake", None, "w3+0.18")]),

    dict(sec="04 · MASALAH", scene="sangkut", cap="Kenapa ramai / !tersangkut?!",
         acts=[("pop", "#s-q", 0.0, "pop"), ("wig", "#s-q", "w2")]),
    dict(sec="04 · MASALAH", scene="sangkut", cap="Tiada !muafakat!, / prosedur !rumit!, / kos !ulang-alik!.",
         acts=[("out", "#s-q", 0.0), ("popy", "#s-t0", "w1", "pop"), ("x", "#s-t0x", "w1+0.25"),
               ("popy", "#s-t1", "w3", "pop"), ("x", "#s-t1x", "w3+0.25"), ("popy", "#s-t2", "w4", "pop"), ("x", "#s-t2x", "w4+0.25")]),

    dict(sec="05 · PENYELESAIAN", scene="brand", cap="Sebab itu ada cara / yang lebih *mudah*:",
         acts=[("pop", "#br-bulb", 0.0, "pop"), ("glow", "#br-bulb", "w6")]),
    dict(sec="05 · PENYELESAIAN", scene="brand", cap="*Khairat* *Pusaka*, / oleh Wasiyyah Berhad.",
         acts=[("out", "#br-bulb", 0.0), ("pop", "#br-card", "w0", "ding"), ("twinkle", "#br-sp0,#br-sp1,#br-sp2,#br-sp3", "w1")]),

    dict(sec="06 · CARA IA BERFUNGSI", scene="call", cap="Bila berlaku kematian, / waris cuma perlu *call* / syarikat *Wasiyyah*.",
         acts=[("popy", "#c-phone", 0.0, "pop"), ("ring", "#c-phone", "w6", "ring"), ("waves", "#c-wl,#c-wr", "w6")]),
    dict(sec="06 · CARA IA BERFUNGSI", scene="call", cap="*Satu* *panggilan* / sahaja.",
         acts=[("bump", "#c-phone", "w0"), ("pop", "#c-pill", "w1", "pop")]),
    dict(sec="06 · CARA IA BERFUNGSI", scene="az", cap="*Wasiyyah* *uruskan* / sampai waris terima",
         acts=[("pop", "#az-a", 0.0, "pop"), ("draw", "#az-line", 0.05), ("pop", "#az-c0", "w0+0.25", "ding"), ("pop", "#az-c1", "w0+0.5"),
               ("pop", "#az-c2", "w0+0.75"), ("pop", "#az-z", "w1+0.4", "pop"), ("pop", "#az-pill", "w0+0.4")]),
    dict(sec="06 · CARA IA BERFUNGSI", scene="docs", cap="*Surat* *Kuasa* *Tadbir*",
         acts=[("popy", "#d-1", 0.0, "pop"), ("seal", "#d-s1", "w2+0.15", "stamp")]),
    dict(sec="06 · CARA IA BERFUNGSI", scene="docs", cap="dan *Perintah* / *Pembahagian*.",
         acts=[("popy", "#d-2", 0.0, "pop"), ("seal", "#d-s2", "w2+0.3", "stamp")]),
    dict(sec="06 · CARA IA BERFUNGSI", scene="zero", cap="Dan semua ni, / *zero* *cost* / dari syarikat kami.",
         acts=[("pop", "#z-lbl", 0.0, "pop"), ("pop", "#z-odo", 0.08), ("odo", "z-odo:RM0", 0.1, "tick"),
               ("seal", "#z-stamp", "w3", "stamp"), ("shake", None, "w3+0.18")]),
    dict(sec="06 · CARA IA BERFUNGSI", scene="zero", cap="*Tiada* *kos* *langsung* / dari syarikat kami.",
         acts=[("pop", "#z-pill", "w2", "pop"), ("twinkle", "#z-sp0,#z-sp1,#z-sp2,#z-sp3", "w2")]),

    dict(sec="07 · TAK PERLU LAGI", scene="taklagi", cap="Waris !tak! !perlu! lagi:",
         acts=[("pop", "#t-card", 0.0, "pop")] + [("row", f"#t-r{i}", f"w1+{i * 0.25:.2f}", "tick") for i in range(3)]),
    dict(sec="07 · TAK PERLU LAGI", scene="taklagi", cap="pergi ke Amanah Raya, / cari peguam, / ke sana sini.",
         acts=[("strike", "0", "w3+0.15", "swish"), ("strike", "1", "w5+0.1", "swish"), ("strike", "2", "w8+0.1", "swish")]),

    dict(sec="08 · CAJ", scene="harga", cap="Caj serendah / *RM30* sahaja,",
         acts=[("pop", "#g-lbl", 0.0), ("pop", "#g-odo", 0.1, "pop"), ("odo", "g-odo:RM30", "w2-0.3", "cash")]),
    dict(sec="08 · CAJ", scene="harga", cap="ikut nilai aset / dan umur anda.",
         acts=[("pop", "#g-p0", "w2", "pop"), ("pop", "#g-p1", "w5", "pop")]),
    dict(sec="08 · CAJ", scene="pakej", cap="Ada *3* *pakej*.",
         acts=[("popy", "#pk0", 0.0, "pop"), ("popy", "#pk1", 0.12), ("popy", "#pk2", 0.24, "pop"), ("dimall", ".pk", "w2+0.3")]),
    dict(sec="08 · CAJ", scene="pakej", cap="*RM30* untuk aset / bawah RM2 juta, / umur bawah 60 tahun.",
         acts=[("pkon", "0:30", "w0", "cash")]),
    dict(sec="08 · CAJ", scene="pakej", cap="*RM65* untuk aset / bawah RM5 juta, / umur bawah 60 tahun.",
         acts=[("pkon", "1:65", "w0", "cash")]),
    dict(sec="08 · CAJ", scene="pakej", cap="*RM85* untuk aset / bawah RM5 juta, / umur 60 tahun ke atas.",
         acts=[("pkon", "2:85", "w0", "cash"), ("allon", ".pk", "end+0.1")]),
    dict(sec="08 · CAJ", scene="bayar", cap="Bayar maksimum / *15* *tahun* sahaja,",
         acts=[("pop", "#y-lbl", 0.0), ("pop", "#y-bar", 0.0, "pop"), ("fill", "15", "w1", "tick")]),
    dict(sec="08 · CAJ", scene="bayar", cap="meninggal awal? / Baki bayaran *tak* *perlu* / waris habiskan.",
         acts=[("pin", "#y-pin", "w1", "pop"), ("waive", "6", "w4"), ("pop", "#y-sh", "w4", "ding"), ("pop", "#y-pill", "w6")]),

    dict(sec="09 · HUBUNGI", scene="cta", cap="Berminat nak mudahkan / urusan waris?",
         acts=[("pop", "#k-q", 0.0, "pop"), ("typing", "#k-d", 0.3)]),
    dict(sec="09 · HUBUNGI", scene="cta", cap="Contact *Advisor* *Elsa*.",
         acts=[("out", "#k-q", 0.0), ("pop", "#k-card", 0.0, "ding"), ("tap", "#k-hand", "end", "pop")]),
    dict(sec="09 · HUBUNGI", scene="cta", cap="*Save* &amp; kongsi / dengan keluarga.",
         acts=[("pop", "#k-save", "w0", "pop")]),
]


COL = {"*": TEAL, "!": ORANGE, "~": BLUE}


def caption_html(cap):
    lines, words = [], []
    for li, line in enumerate(cap.split(" / ")):
        spans = []
        for tok in line.split():
            m = re.match(r"^([*!~])(.+)\1(.*)$", tok)
            if m:
                spans.append(f'<span class="w" style="color:{COL[m.group(1)]}">{m.group(2)}<span style="color:{NAVY}">{m.group(3)}</span></span>')
                words.append(m.group(2))
            else:
                spans.append(f'<span class="w">{tok}</span>')
                words.append(tok)
        lines.append(" ".join(spans))
    return "<br>".join(lines), len(words)


SFX_LEN = {"pop": 0.12, "ding": 1.2, "swish": 0.32, "stamp": 0.35, "cash": 0.6, "whoosh": 0.55, "tick": 0.05, "ring": 1.0}
SFX_VOL = {"pop": 0.28, "ding": 0.26, "swish": 0.22, "stamp": 0.4, "cash": 0.32, "whoosh": 0.22, "tick": 0.3, "ring": 0.32}


def cap_words(cap):
    toks = []
    for line in cap.split(" / "):
        for tok in line.split():
            m = re.match(r"^([*!~])(.+)\1(.*)$", tok)
            toks.append(m.group(2) + m.group(3) if m else tok)
    return toks


NORM = {"rm90": "90", "rm30": "30", "satu": "1", "enam": "6", "amp": "dan"}


def norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower().replace("&amp;", "dan"))
    return NORM.get(w, w)


def align(vo):
    """Give every caption word the time it is spoken (unmatched words are interpolated)."""
    import difflib
    flat = [(bi, wi, norm(w)) for bi, b in enumerate(BEATS) for wi, w in enumerate(cap_words(b["cap"]))]
    vn = [norm(x["w"]) for x in vo]
    times = [None] * len(flat)
    sm = difflib.SequenceMatcher(None, [f[2] for f in flat], vn, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = vo[blk.b + k]["s"]
    known = [i for i, t in enumerate(times) if t is not None]
    for i in range(len(times)):
        if times[i] is None:
            lo = max([k for k in known if k < i], default=None)
            hi = min([k for k in known if k > i], default=None)
            if lo is None:
                times[i] = times[hi] - 0.3 * (hi - i)
            elif hi is None:
                times[i] = times[lo] + 0.3 * (i - lo)
            else:
                times[i] = times[lo] + (times[hi] - times[lo]) * (i - lo) / (hi - lo)
    per = [[] for _ in BEATS]
    for (bi, wi, _), t in zip(flat, times):
        per[bi].append(round(t, 3))
    print(f"aligned {len(known)}/{len(flat)} caption words to the voice")
    return per


def when(spec, t0, wt):
    if isinstance(spec, (int, float)):
        return t0 + spec
    m = re.match(r"^(w(\d+)|end)([+-][\d.]+)?$", spec)
    base = wt[int(m.group(2))] if m.group(2) else wt[-1] + 0.35
    return max(t0, base + (float(m.group(3)) if m.group(3) else 0))


def build():
    vo = json.load(open(os.path.join(HERE, "vo_words.json")))
    per = align(vo)
    starts = [max(0.0, w[0] - 0.15) for w in per]
    starts[0] = 0.0
    total = round(vo[-1]["e"] + 1.8, 2)
    js, audio, caps, secs = [], [], [], []
    cur_scene, cur_sec = None, None
    scene_spans, sec_ids, timing = {}, {}, []
    for bi, b in enumerate(BEATS):
        t = starts[bi]
        t_next = starts[bi + 1] if bi + 1 < len(BEATS) else total
        wt = per[bi]
        if b["scene"] != cur_scene:
            if cur_scene:
                js.append(f"tl.to('#sc-{cur_scene}',{{autoAlpha:0,scale:.94,y:-24,duration:.25,ease:'power2.in'}},{t - 0.28:.3f});")
                audio.append(("whoosh", t - 0.3, 0.12))
            js.append(f"tl.set('#sc-{b['scene']}',{{autoAlpha:1}},{max(0, t - 0.03):.3f});")
            cur_scene = b["scene"]
            scene_spans.setdefault(cur_scene, [t, t])
        if b["sec"] != cur_sec:
            sid = f"sec{len(sec_ids)}"
            sec_ids[b["sec"]] = sid
            secs.append(f'<div class="sec" id="{sid}">// {b["sec"]}</div>')
            if cur_sec:
                js.append(f"tl.to('#{sec_ids[cur_sec]}',{{autoAlpha:0,y:-12,duration:.2}},{t - 0.25:.3f});")
                js.append(f"tl.fromTo('#{sid}',{{autoAlpha:0,y:12}},{{autoAlpha:1,y:0,duration:.3,ease:'power2.out',immediateRender:true}},{t:.3f});")
            else:
                js.append(f"tl.set('#{sid}',{{autoAlpha:1}},0);")
            cur_sec = b["sec"]
        html, n = caption_html(b["cap"])
        cid = f"cap{bi}"
        caps.append(f'<div class="cap" id="{cid}">{html}</div>')
        js.append(f"tl.set('#{cid}',{{autoAlpha:1}},{t:.3f});")
        js.append(f"(function(){{const ws=document.querySelectorAll('#{cid} .w');const T={json.dumps([round(max(t, x - 0.06), 3) for x in wt])};"
                  f"ws.forEach((w,i)=>tl.fromTo(w,{{autoAlpha:0,y:18}},{{autoAlpha:1,y:0,duration:.2,ease:'power2.out',immediateRender:true}},T[i]));}})();")
        for a in b.get("acts", []):
            kind, sel, spec = a[0], a[1], a[2]
            T = when(spec, t, wt)
            if len(a) > 3 and a[3]:
                audio.append((a[3], T, round(SFX_VOL[a[3]] * 0.75, 3)))
            js.extend(action(kind, sel, T))
        if bi + 1 < len(BEATS):
            js.append(f"tl.to('#{cid}',{{autoAlpha:0,y:-16,duration:.15,ease:'power2.in'}},{t_next - 0.17:.3f});")
        timing.append({"beat": bi, "start": round(t, 2), "dur": round(t_next - t, 2), "cap": b["cap"]})
        scene_spans[cur_scene][1] = t_next
    for sc, (a, z) in scene_spans.items():
        if 'class="fl"' not in SCENES[sc]:
            continue
        reps = max(1, int((z - a) / 1.6))
        js.append(f"tl.fromTo('#sc-{sc} .fl',{{y:0}},{{y:-14,duration:1.6,ease:'sine.inOut',yoyo:true,repeat:{reps},immediateRender:false}},{a:.3f});")
    return js, audio, caps, secs, total, timing


def action(kind, sel, T):
    J = []
    if kind == "pop":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,scale:.3}},{{autoAlpha:1,scale:1,duration:.5,ease:'back.out(2.2)',immediateRender:true}},{T:.3f});")
    elif kind == "popy":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,scale:.5,y:60}},{{autoAlpha:1,scale:1,y:0,duration:.55,ease:'back.out(2)',immediateRender:true}},{T:.3f});")
    elif kind == "dimall":
        J.append(f"tl.to('{sel}',{{opacity:.4,duration:.3}},{T:.3f});")
    elif kind == "pkon":
        i, v = sel.split(":")
        i = int(i)
        if i > 0:
            J.append(f"tl.to('#pk{i - 1}',{{opacity:.4,scale:1,borderColor:'rgba(30,140,126,0)',duration:.3}},{T:.3f});")
        J.append(f"tl.to('#pk{i}',{{opacity:1,scale:1.05,borderColor:'rgba(30,140,126,1)',duration:.35,ease:'back.out(2)'}},{T:.3f});")
        J.append(f"(function(){{const el=document.getElementById('pk-n{i}');const o={{v:0}};tl.fromTo(o,{{v:0}},{{v:{v},duration:.6,ease:'power3.out',immediateRender:false,onUpdate:()=>{{el.textContent='RM'+Math.round(o.v)}}}},{T:.3f});}})();")
        J.append(f"tl.set('#pk-n{i}',{{textContent:'RM{v}'}},0);")
    elif kind == "allon":
        J.append(f"tl.to('{sel}',{{opacity:1,scale:1,duration:.3}},{T:.3f});")
    elif kind == "bump":
        J.append(f"tl.fromTo('{sel}',{{scale:1,y:0}},{{scale:1.15,y:-18,duration:.16,yoyo:true,repeat:1,ease:'power2.out',immediateRender:false}},{T:.3f});")
    elif kind == "row":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,x:-40}},{{autoAlpha:1,x:0,duration:.35,ease:'back.out(1.8)',immediateRender:true}},{T:.3f});")
    elif kind == "slam":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,scale:2.6,rotation:-12}},{{autoAlpha:1,scale:1,rotation:0,duration:.22,ease:'power4.in',immediateRender:true}},{T:.3f});")
    elif kind == "seal":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,scale:3,rotation:-30}},{{autoAlpha:1,scale:1,rotation:-8,duration:.22,ease:'power4.in',immediateRender:true}},{T:.3f});")
    elif kind == "x":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,scale:2.4}},{{autoAlpha:1,scale:1,duration:.2,ease:'power4.in',immediateRender:true}},{T:.3f});")
    elif kind == "grey":
        J.append(f"tl.to('{sel}',{{filter:'grayscale(1)',opacity:.45,duration:.3}},{T:.3f});")
    elif kind == "dim":
        J.append(f"tl.to('{sel}',{{opacity:.35,filter:'blur(2px)',duration:.3}},{T:.3f});")
    elif kind == "out":
        J.append(f"tl.to('{sel}',{{autoAlpha:0,scale:.6,y:-40,duration:.25,ease:'power2.in'}},{T:.3f});")
    elif kind == "shake":
        for i, (x, y) in enumerate([(14, -8), (-11, 9), (8, -5), (-5, 4), (2, -2), (0, 0)]):
            J.append(f"tl.to('#stage',{{x:{x},y:{y},duration:.04,ease:'none'}},{T + i * 0.04:.3f});")
    elif kind == "twinkle":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,scale:0,rotation:-90}},{{autoAlpha:1,scale:1,rotation:0,duration:.5,ease:'back.out(2.5)',stagger:.12,immediateRender:true}},{T:.3f});")
        J.append(f"tl.to('{sel}',{{scale:.7,duration:.6,yoyo:true,repeat:5,ease:'sine.inOut',stagger:.15}},{T + 0.6:.3f});")
    elif kind == "wig":
        for i in range(6):
            J.append(f"tl.to('{sel}',{{rotation:{12 if i % 2 == 0 else -12},duration:.07,ease:'none'}},{T + i * 0.07:.3f});")
        J.append(f"tl.to('{sel}',{{rotation:0,duration:.1}},{T + 0.42:.3f});")
    elif kind == "ring":
        for k in range(2):
            for i in range(7):
                J.append(f"tl.to('{sel}',{{rotation:{6 if i % 2 == 0 else -6},duration:.05,ease:'none'}},{T + k * 0.5 + i * 0.05:.3f});")
            J.append(f"tl.to('{sel}',{{rotation:0,duration:.05}},{T + k * 0.5 + 0.35:.3f});")
    elif kind == "waves":
        for k in range(3):
            J.append(f"tl.fromTo('{sel}',{{autoAlpha:1,scale:.7}},{{autoAlpha:0,scale:1.25,duration:.5,ease:'power2.out',immediateRender:false}},{T + k * 0.55:.3f});")
    elif kind == "odo":
        oid, chars = sel.split(":")
        for i, c in enumerate(chars):
            if c.isdigit():
                d = int(c) + 10
                J.append(f"tl.fromTo('#{oid}-d{i}',{{yPercent:0}},{{yPercent:{-d * 5},duration:{1.0 + i * 0.12:.2f},ease:'power3.out',immediateRender:true}},{T:.3f});")
    elif kind == "spin":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,scale:0,rotation:-120}},{{autoAlpha:1,scale:1,rotation:0,duration:.6,ease:'back.out(2)',stagger:.1,immediateRender:true}},{T:.3f});")
        J.append(f"tl.to('{sel}',{{rotation:60,duration:3,ease:'none'}},{T + 0.6:.3f});")
    elif kind == "frost":
        J.append(f"tl.fromTo('{sel}',{{opacity:0}},{{opacity:1,duration:.4,ease:'power2.out',immediateRender:true}},{T:.3f});")
    elif kind == "glow":
        J.append(f"tl.fromTo('{sel}',{{filter:'drop-shadow(0 0 0 rgba(255,211,92,0))'}},{{filter:'drop-shadow(0 0 40px rgba(255,200,60,.9))',duration:.4,yoyo:true,repeat:1,immediateRender:false}},{T:.3f});")
        J.append(f"tl.fromTo('{sel}',{{scale:1.15}},{{scale:1,duration:.4,ease:'back.out(3)',immediateRender:false}},{T:.3f});")
    elif kind == "draw":
        J.append(f"tl.fromTo('{sel}',{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.1,ease:'power1.inOut',immediateRender:true}},{T:.3f});")
        J.append(f"tl.to('{sel}',{{stroke:'#1E8C7E',duration:.3}},{T + 1.0:.3f});")
    elif kind == "strike":
        i = sel
        J.append(f"tl.fromTo('#t-k{i}',{{scaleX:0}},{{scaleX:1,duration:.22,ease:'power2.out',immediateRender:true}},{T:.3f});")
        J.append(f"tl.fromTo('#t-x{i}',{{autoAlpha:0,scale:2.4}},{{autoAlpha:1,scale:1,duration:.2,ease:'power4.in',immediateRender:true}},{T + 0.1:.3f});")
        J.append(f"tl.to('#t-r{i} .tt',{{color:'#9AA6BA',duration:.2}},{T + 0.15:.3f});")
    elif kind == "fill":
        n = int(sel)
        J.append(f"tl.fromTo('#y-bar .sg',{{backgroundColor:'#DCE3EE',scaleY:.6}},{{backgroundColor:'#1E8C7E',scaleY:1,duration:.25,ease:'back.out(2)',stagger:.08,immediateRender:true}},{T:.3f});")
        J.append(f"(function(){{const el=document.getElementById('y-n');const o={{v:0}};tl.fromTo(o,{{v:0}},{{v:{n},duration:{(n - 1) * 0.08 + 0.25:.2f},ease:'none',immediateRender:false,onUpdate:()=>{{el.textContent=Math.round(o.v)}}}},{T:.3f});}})();")
        J.append("tl.set('#y-n',{textContent:'0'},0);")
    elif kind == "pin":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,y:-80}},{{autoAlpha:1,y:0,duration:.4,ease:'bounce.out',immediateRender:true}},{T:.3f});")
    elif kind == "waive":
        k = int(sel)
        J.append(f"tl.to([...document.querySelectorAll('#y-bar .sg')].slice({k}),{{backgroundColor:'#BFEBDD',opacity:.55,duration:.3,stagger:.04}},{T:.3f});")
        J.append(f"tl.to('#y-bar',{{y:-70,duration:.4,ease:'power2.inOut'}},{T:.3f});")
        J.append(f"tl.to('#y-pin',{{y:-70,duration:.4,ease:'power2.inOut'}},{T:.3f});")
        J.append(f"tl.to('#y-lbl',{{autoAlpha:0,duration:.25}},{T:.3f});")
    elif kind == "typing":
        for i in range(3):
            J.append(f"tl.fromTo('{sel}{i}',{{y:0}},{{y:-14,duration:.22,yoyo:true,repeat:5,ease:'sine.inOut',immediateRender:false}},{T + i * 0.12:.3f});")
    elif kind == "tap":
        J.append(f"tl.fromTo('{sel}',{{autoAlpha:0,x:140,y:160}},{{autoAlpha:1,x:0,y:0,duration:.45,ease:'power3.out',immediateRender:true}},{T:.3f});")
        J.append(f"tl.to('{sel}',{{scale:.85,duration:.1,yoyo:true,repeat:1}},{T + 0.5:.3f});")
        J.append(f"tl.to('#k-btn',{{scale:.95,duration:.1,yoyo:true,repeat:1}},{T + 0.5:.3f});")
        J.append(f"tl.fromTo('#k-rip',{{opacity:.6,scale:0}},{{opacity:0,scale:1,duration:.6,ease:'power2.out',immediateRender:false}},{T + 0.55:.3f});")
        J.append(f"tl.fromTo('#k-btn',{{scale:1}},{{scale:1.04,duration:.5,yoyo:true,repeat:3,ease:'sine.inOut',immediateRender:false}},{T + 0.8:.3f});")
    else:
        raise ValueError(kind)
    return J


CSS = """
@font-face{font-family:'KPM';src:url('assets/fonts/JetBrainsMono-Medium.ttf');font-weight:500}
@font-face{font-family:'KPM';src:url('assets/fonts/JetBrainsMono-SemiBold.ttf');font-weight:600}
@font-face{font-family:'KPM';src:url('assets/fonts/JetBrainsMono-Bold.ttf');font-weight:700}
@font-face{font-family:'KPM';src:url('assets/fonts/JetBrainsMono-ExtraBold.ttf');font-weight:800}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#EEF2F8}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'KPM',monospace;color:#1F2B45;
  background:linear-gradient(180deg,#F8F9FC 0%,#EEF2F8 55%,#E5EBF4 100%)}
#glow{position:absolute;left:90px;top:560px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(170,195,235,.35),rgba(170,195,235,0) 65%)}
#floor{position:absolute;left:220px;top:1330px;width:640px;height:70px;border-radius:50%;background:radial-gradient(ellipse,rgba(31,43,69,.13),rgba(31,43,69,0) 70%)}
#stage{position:absolute;inset:0}
.sec{position:absolute;left:0;right:0;top:300px;text-align:center;font-weight:600;font-size:28px;letter-spacing:.08em;color:#5B6B85;visibility:hidden}
.cap{visibility:hidden;position:absolute;left:100px;right:100px;top:365px;text-align:center;font-weight:800;font-size:52px;line-height:1.32;letter-spacing:-.01em}
.w{display:inline-block;visibility:hidden}
.scn{position:absolute;inset:0;visibility:hidden;transform-origin:50% 55%}
.ab{position:absolute}
.ctr{position:absolute;left:0;right:0;display:flex;justify-content:center}
.card{background:#fff;border-radius:28px;box-shadow:0 22px 44px rgba(31,43,69,.10),0 3px 0 rgba(31,43,69,.04)}
.chd{color:#fff;font-weight:800;font-size:34px;letter-spacing:.06em;text-align:center;padding:18px 0;border-radius:28px 28px 0 0}
.pill{display:inline-flex;align-items:center;gap:12px;padding:16px 34px;border-radius:999px;font-weight:800;font-size:36px;box-shadow:0 10px 24px rgba(31,43,69,.12)}
.sp{pointer-events:none}
.odo{display:flex;gap:12px}
.ob{position:relative;overflow:hidden;border-radius:16px;background:#1F2B45;color:#fff;font-weight:800;text-align:center;box-shadow:0 14px 30px rgba(31,43,69,.25)}
.ob.st{color:#FFE7A3}
.os{display:flex;flex-direction:column}
.os b{display:block}
#b-frost{position:absolute;inset:-6px;border-radius:20px;opacity:0;background:linear-gradient(160deg,rgba(220,240,255,.55),rgba(140,200,242,.35));box-shadow:inset 0 0 40px rgba(255,255,255,.9);border:4px solid rgba(180,220,250,.9)}
.row{display:flex;align-items:center;gap:22px;padding:20px 34px;font-weight:700;font-size:31px;border-bottom:3px dashed #E6EAF1}
.row:last-child{border-bottom:none;padding-bottom:28px}
.row i{font-style:normal}
.nb{flex:none;width:52px;height:52px;border-radius:50%;background:#1F2B45;color:#fff;display:grid;place-items:center;font-size:26px}
#z-stamp{text-align:center;line-height:1;font-weight:800;font-size:104px;color:#1E8C7E;border:10px solid #1E8C7E;border-radius:24px;padding:14px 38px;background:rgba(255,255,255,.94);letter-spacing:.01em;white-space:nowrap}
#p-stamp small{display:block;font-size:56px;line-height:1.1;letter-spacing:.02em}
#p-stamp{text-align:center;line-height:1;font-weight:800;font-size:110px;color:#E0561B;border:10px solid #E0561B;border-radius:24px;padding:6px 34px;background:rgba(255,255,255,.92);letter-spacing:-.02em}
#s-q{width:240px;height:240px;border-radius:50%;background:#E0561B;color:#fff;font-weight:800;font-size:170px;line-height:240px;text-align:center;box-shadow:0 20px 40px rgba(224,86,27,.35)}
.tile{width:280px;height:340px;display:flex;flex-direction:column;align-items:center;padding-top:40px}
.ti{height:170px;display:flex;align-items:center}
.tl{font-weight:800;font-size:30px;text-align:center;line-height:1.2;margin-top:16px}
.xb{position:absolute;right:-16px;top:-16px;width:64px;height:64px}
.node{width:120px;height:120px;border-radius:50%;color:#fff;font-weight:800;font-size:64px;line-height:120px;text-align:center;box-shadow:0 14px 28px rgba(31,43,69,.2)}
.azc{width:110px;display:flex;flex-direction:column;align-items:center;gap:10px}
.azc .cb{width:64px;height:64px}
.azc span{font-weight:700;font-size:22px;color:#5B6B85;white-space:nowrap}
.doc{width:380px;height:480px;padding:36px 34px}
.dhd{font-weight:800;font-size:33px;line-height:1.2;color:#1F2B45;margin-bottom:34px}
.dln{height:14px;border-radius:7px;background:#E3E8F0;margin-bottom:22px}
.seal{position:absolute;right:26px;bottom:26px;width:130px;height:130px}
.trow{display:flex;align-items:center;gap:26px;padding:22px 34px;border-bottom:3px dashed #E6EAF1}
.trow:last-child{border-bottom:none;padding-bottom:30px}
.tt{position:relative;flex:1;font-weight:700;font-size:34px}
.sk{position:absolute;left:-6px;right:-6px;top:50%;height:7px;border-radius:4px;background:#E0561B;transform-origin:0 50%;transform:scaleX(0)}
.xs{flex:none;width:56px;height:56px}
.grow{display:flex;align-items:center;gap:30px;padding:20px 40px;border-bottom:3px dashed #E6EAF1;font-weight:700;font-size:30px;color:#5B6B85}
.grow:last-child{border-bottom:none}
.grow b{width:150px;font-size:44px;color:#1E8C7E}
.grow span:nth-of-type(1){width:330px;color:#1F2B45}
.pk{width:860px;height:190px;display:flex;align-items:center;gap:34px;padding:0 44px;border:6px solid rgba(30,140,126,0)}
.ptag{position:absolute;right:26px;top:18px;font-weight:700;font-size:22px;letter-spacing:.08em;color:#9AA6BA}
.pa{width:270px;font-weight:800;font-size:92px;color:#1E8C7E;letter-spacing:-.02em}
.pd{font-weight:800;font-size:36px;color:#1F2B45}
.pu{font-weight:600;font-size:30px;color:#6B778D;margin-top:8px}
#y-bar{display:flex;gap:8px;padding:18px;background:#fff;border-radius:24px;box-shadow:0 18px 36px rgba(31,43,69,.10)}
.sg{display:block;width:48px;height:80px;border-radius:10px;background:#DCE3EE}
.pin{width:64px;height:64px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:#E0561B;color:#fff;font-weight:800;font-size:36px;display:grid;place-items:center}
#k-q{display:flex;gap:18px;padding:40px 54px;border-radius:40px 40px 40px 8px}
.dot{width:30px;height:30px;border-radius:50%;background:#9AA6BA;display:block}
#k-av{width:150px;height:150px;margin:0 auto;border-radius:50%;background:#1E8C7E;color:#fff;font-weight:800;font-size:80px;line-height:150px}
#k-btn{position:relative;overflow:hidden;margin-top:38px;display:flex;align-items:center;justify-content:center;gap:18px;background:#1E8C7E;color:#fff;font-weight:800;font-size:54px;padding:26px 0;border-radius:999px}
#k-rip{position:absolute;left:50%;top:50%;width:900px;height:900px;margin:-450px 0 0 -450px;border-radius:50%;background:#fff;opacity:0}
"""


def main():
    js, audio, caps, secs, total, timing = build()
    scenes = "\n".join(f'<section class="scn" id="sc-{k}">{v}</section>' for k, v in SCENES.items())
    tags = []
    for i, (name, t, vol) in enumerate(sorted(audio, key=lambda a: a[1])):
        tags.append(f'<audio id="s{i:02d}" class="clip" src="assets/sfx/{name}.wav" data-start="{t:.2f}" data-duration="{SFX_LEN[name]}" '
                    f'data-volume="{vol}" data-audio-group="sfx" data-track-index="{4 + i % 3}"></audio>')
    html = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920" data-fps="30">
<div id="glow" data-layout-ignore></div><div id="floor" data-layout-ignore></div>
<div id="stage">
{scenes}
</div>
{chr(10).join(secs)}
{chr(10).join(caps)}
<audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{total}" data-volume="1" data-track-index="2"></audio>
<audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{total}" data-volume="0.32" data-track-index="1"></audio>
<hf-audio-group id="sfx"></hf-audio-group>
{chr(10).join(tags)}
</div>
<script>
(function(){{
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
}})();
</script>
</body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w").write(html)
    brand = next(x["start"] for x in timing if x["cap"].startswith("*Khairat*"))
    json.dump({"total": total, "brand": brand, "beats": timing}, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
    print(f"total {total}s, brand reveal at {brand}s, {len(audio)} sfx")


if __name__ == "__main__":
    main()
