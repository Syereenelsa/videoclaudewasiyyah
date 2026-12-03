#!/usr/bin/env python3
"""Generate the Hibah animated-infographic reel (no on-camera footage).

Voice-over: assets/voice.wav (the cleaned, tightened voice from ../hibah-reel).
Timing: tools/words_edit.json. Every cue is anchored to a spoken word by its
ORIGINAL transcript index ({rN} = time of word N relative to the scene start).
Look: soft pastel paper, mono kinetic text revealed word by word, flat
illustrations (people, house, documents) drawn here as inline SVG.
"""
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
words = json.load(open(os.path.join(HERE, "words_edit.json")))
D = json.load(open(os.path.join(HERE, "pieces.json")))["duration"]
BYI = {w["i"]: w for w in words}

def T(i):
    while i not in BYI:
        i += 1
    return BYI[i]["start"]

NAVY, GOLD, GREEN, RED, INDIGO, MUTED = "#22304F", "#A97A0B", "#17885F", "#D94848", "#4F5BD5", "#8C95AD"

# ================================================================== illustrations
SKIN = "#F3CBA5"
ROLES = {
    "ali":    dict(shirt="#2F8F9D", pants="#2B3A55", hair="#2A2A35", kind="man"),
    "isteri": dict(shirt="#F4A9C4", pants="#3B3B55", hijab="#7E6FE0", kind="hijab"),
    "anakL":  dict(shirt="#36A9D6", pants="#2B3A55", hair="#2A2A35", kind="boy"),
    "anakP":  dict(shirt="#F6C445", pants="#3B3B55", hair="#2A2A35", kind="girl"),
    "mak":    dict(shirt="#8D8FA6", pants="#4A4A60", hijab="#B9A7D9", kind="hijab", old=True),
    "ayah":   dict(shirt="#B08262", pants="#4A4A60", hair="#D9D9E2", kind="man", old=True),
    "kawan":  dict(shirt="#5CBF8C", pants="#2B3A55", hair="#5A3A2A", kind="man"),
    "suami":  dict(shirt="#4F7BD9", pants="#2B3A55", hair="#2A2A35", kind="man"),
    "wasi":   dict(shirt="#5B6478", pants="#2B3A55", hair="#2A2A35", kind="man"),
}

def person_svg(role, mood="happy"):
    r = ROLES[role]
    sh, pa = r["shirt"], r["pants"]
    kid = r["kind"] in ("boy", "girl")
    p = []
    p.append(f'<rect x="20" y="86" width="8" height="30" rx="3" fill="{pa}"/><rect x="32" y="86" width="8" height="30" rx="3" fill="{pa}"/>')
    p.append(f'<rect x="4" y="52" width="9" height="30" rx="4.5" fill="{sh}" opacity=".85"/><rect x="47" y="52" width="9" height="30" rx="4.5" fill="{sh}" opacity=".85"/>')
    p.append(f'<circle cx="8.5" cy="83" r="4" fill="{SKIN}"/><circle cx="51.5" cy="83" r="4" fill="{SKIN}"/>')
    if r["kind"] in ("hijab", "girl"):
        p.append(f'<path d="M14 50 Q30 44 46 50 L52 92 Q30 97 8 92 Z" fill="{sh}"/>')
    else:
        p.append(f'<rect x="12" y="48" width="36" height="44" rx="11" fill="{sh}"/>')
    if r["kind"] == "hijab":
        p.append(f'<circle cx="30" cy="29" r="19" fill="{r["hijab"]}"/><path d="M11 32 Q30 62 49 32 L50 54 Q30 60 10 54 Z" fill="{r["hijab"]}"/>')
        p.append(f'<ellipse cx="30" cy="31" rx="12.5" ry="13.5" fill="{SKIN}"/>')
    else:
        p.append(f'<circle cx="30" cy="30" r="16" fill="{SKIN}"/>')
        if r["kind"] in ("man", "boy"):
            p.append(f'<path d="M13.5 28 Q14 11 30 11 Q46 11 46.5 28 Q42 19 30 19.5 Q19 19 13.5 28 Z" fill="{r["hair"]}"/>')
        else:
            p.append(f'<path d="M13.5 30 Q13 11 30 11 Q47 11 46.5 30 Q41 18 30 19 Q19 18 13.5 30 Z" fill="{r["hair"]}"/>'
                     f'<circle cx="11" cy="24" r="5.5" fill="{r["hair"]}"/><circle cx="49" cy="24" r="5.5" fill="{r["hair"]}"/>')
    if r.get("old"):
        p.append('<circle cx="24" cy="31" r="4.2" fill="none" stroke="#5B5B70" stroke-width="1.3"/><circle cx="36" cy="31" r="4.2" fill="none" stroke="#5B5B70" stroke-width="1.3"/><path d="M28.2 31h3.6" stroke="#5B5B70" stroke-width="1.3"/>')
    p.append('<circle cx="24" cy="31" r="1.8" fill="#26263A"/><circle cx="36" cy="31" r="1.8" fill="#26263A"/>')
    p.append('<circle cx="20.5" cy="36" r="2.2" fill="#F59BA8" opacity=".55"/><circle cx="39.5" cy="36" r="2.2" fill="#F59BA8" opacity=".55"/>')
    mouth = {"happy": "M25.5 37.5 Q30 42 34.5 37.5", "sad": "M25.5 40.5 Q30 36.5 34.5 40.5", "flat": "M26 39 H34"}[mood]
    p.append(f'<path d="{mouth}" fill="none" stroke="#26263A" stroke-width="1.8" stroke-linecap="round"/>')
    if mood == "sad":
        p.append('<path d="M20.5 25.5 l6 1.6 M39.5 25.5 l-6 1.6" stroke="#26263A" stroke-width="1.5" stroke-linecap="round"/>')
    return f'<svg viewBox="0 0 60 120" width="100%" style="display:block;overflow:visible">{"".join(p)}</svg>'

def fig(id_, role, x, y, w=110, label=None, mood="happy", lcol=None, extra_cls=""):
    kid = ROLES[role]["kind"] in ("boy", "girl")
    if kid:
        w = int(w * 0.78)
        y = y + int(w * 0.5)
    lab = ""
    if label:
        lab = f'<div class="flab" style="{("background:" + lcol + ";color:#fff") if lcol else ""}">{label}</div>'
    return f'<div class="ab fig {extra_cls}" id="{id_}" style="left:{x}px;top:{y}px;width:{w}px">{person_svg(role, mood)}{lab}</div>'

def house(id_, x, y, w=280, extra=""):
    s = ('<svg viewBox="0 0 200 170" width="100%" style="display:block;overflow:visible">'
         '<rect x="140" y="22" width="18" height="38" rx="3" fill="#C9473A"/>'
         '<path d="M14 82 L100 14 L186 82 Z" fill="#E45B48" stroke="#E45B48" stroke-width="10" stroke-linejoin="round"/>'
         '<circle cx="100" cy="56" r="8" fill="#FFF3D6"/>'
         '<rect x="30" y="80" width="140" height="84" rx="4" fill="#FFF4DA"/>'
         '<rect x="44" y="96" width="34" height="28" rx="3" fill="#FFE08A"/><rect x="122" y="96" width="34" height="28" rx="3" fill="#FFE08A"/>'
         '<rect x="86" y="112" width="28" height="52" rx="3" fill="#2F9E77"/><circle cx="108" cy="140" r="2.2" fill="#FFF4DA"/>'
         '</svg>')
    return f'<div class="ab house" id="{id_}" style="left:{x}px;top:{y}px;width:{w}px{extra}">{s}</div>'

def doc(id_, kind, x, y, w=220, extra=""):
    title, col = ("SURAT WASIAT", INDIGO) if kind == "w" else ("SURAT HIBAH", GREEN)
    h = int(w * 1.22)
    ic = ('<svg viewBox="0 0 40 34" width="38%"><path d="M4 16 L20 4 L36 16" fill="none" stroke="#E45B48" stroke-width="4" stroke-linejoin="round"/>'
          '<rect x="9" y="15" width="22" height="16" rx="2" fill="#FFF0C8"/><rect x="17" y="21" width="6" height="10" fill="#2F9E77"/></svg>') if kind == "h" else \
         ('<svg viewBox="0 0 40 34" width="34%"><path d="M8 6h18l6 6v18H8z" fill="#EEF0FB" stroke="#4F5BD5" stroke-width="2.4" stroke-linejoin="round"/>'
          '<path d="M13 16h14M13 21h14M13 26h9" stroke="#4F5BD5" stroke-width="2.4" stroke-linecap="round"/></svg>')
    return (f'<div class="ab doc" id="{id_}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px{extra}">'
            f'<div class="dh" data-layout-ignore style="background:{col};font-size:{max(14, int(w*0.088))}px">{title}</div>'
            f'<div class="db">{ic}<i style="width:78%"></i><i style="width:62%"></i>'
            f'<div class="sig"><svg viewBox="0 0 50 14" width="46%"><path d="M2 10 Q8 2 13 9 T25 8 T38 9 T48 6" fill="none" stroke="#5B6478" stroke-width="2" stroke-linecap="round"/></svg>'
            f'<span class="seal" style="width:{int(w*0.15)}px;height:{int(w*0.15)}px"></span></div></div></div>')

def gift(id_, x, y, w=110, extra=""):
    s = ('<svg viewBox="0 0 60 60" width="100%" style="display:block;overflow:visible">'
         '<ellipse cx="22" cy="14" rx="9" ry="6" fill="#E45B48" transform="rotate(-25 22 14)"/><ellipse cx="38" cy="14" rx="9" ry="6" fill="#E45B48" transform="rotate(25 38 14)"/>'
         '<rect x="6" y="18" width="48" height="12" rx="3" fill="#F2B233"/><rect x="10" y="29" width="40" height="27" rx="3" fill="#F6C445"/>'
         '<rect x="26" y="18" width="8" height="38" fill="#E45B48"/></svg>')
    return f'<div class="ab" id="{id_}" style="left:{x}px;top:{y}px;width:{w}px{extra}">{s}</div>'

def pill(id_, text, x, y, bg=GREEN, fg="#fff", size=26, extra=""):
    return f'<div class="ab pill" id="{id_}" style="left:{x}px;top:{y}px;background:{bg};color:{fg};font-size:{size}px{extra}">{text}</div>'

def stamp(id_, text, x, y, size=58, col=RED, rot=-6):
    return f'<div class="ab stamp" id="{id_}" style="left:{x}px;top:{y}px;font-size:{size}px;color:{col};border-color:{col};transform:rotate({rot}deg)">{text}</div>'

def chk(id_, x, y, s=44, ok=True):
    col = GREEN if ok else RED
    path = '<path d="M7 12.5l3.5 3.5L17 9" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' if ok else \
           '<path d="M8 8l8 8M16 8l-8 8" stroke="#fff" stroke-width="2.8" stroke-linecap="round"/>'
    return f'<div class="ab" id="{id_}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"><svg viewBox="0 0 24 24" width="100%"><circle cx="12" cy="12" r="11" fill="{col}"/>{path}</svg></div>'

def arrow(id_, x, y, w=120, rot=0, col=GREEN):
    return (f'<div class="ab" id="{id_}" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);transform-origin:0 50%">'
            f'<svg viewBox="0 0 100 24" width="100%"><path d="M4 12h84" stroke="{col}" stroke-width="5" stroke-linecap="round"/><path d="M76 3l12 9-12 9" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')

def shield(id_, x, y, w=80):
    return (f'<div class="ab" id="{id_}" style="left:{x}px;top:{y}px;width:{w}px"><svg viewBox="0 0 40 46" width="100%">'
            f'<path d="M20 2 L37 8 V22 C37 33 29 41 20 44 C11 41 3 33 3 22 V8 Z" fill="{GREEN}"/>'
            f'<path d="M12 23l6 6 11-12" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')

def coins(w=70):
    return (f'<svg viewBox="0 0 40 40" width="{w}"><ellipse cx="20" cy="30" rx="15" ry="6" fill="#E0A82E"/><rect x="5" y="22" width="30" height="8" fill="#E0A82E"/>'
            f'<ellipse cx="20" cy="22" rx="15" ry="6" fill="#F6C445"/><rect x="5" y="14" width="30" height="8" fill="#E0A82E"/><ellipse cx="20" cy="14" rx="15" ry="6" fill="#F6C445"/>'
            f'<text x="20" y="17.5" font-size="8" font-family="JetBrains Mono" font-weight="800" text-anchor="middle" fill="#9A6A10">RM</text></svg>')

# ================================================================== shared CSS / JS
BASE_CSS = """
#ROOT{position:absolute;inset:0;pointer-events:none;font-family:'JetBrains Mono',monospace;color:#22304F}
#ROOT .lbl{position:absolute;left:120px;width:768px;top:292px;text-align:center;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:28px;letter-spacing:.14em;color:#646E89}
#ROOT .stg{position:absolute;left:120px;top:640px;width:768px;height:600px}
#ROOT .ab{position:absolute}
#ROOT .fig .flab{margin:8px auto 0;width:max-content;font-weight:800;font-size:28px;letter-spacing:.08em;color:#22304F;background:#fff;border-radius:999px;padding:3px 14px;box-shadow:0 4px 12px rgba(40,50,90,.12)}
#ROOT .doc{background:#fff;border-radius:18px;box-shadow:0 18px 40px rgba(40,50,90,.16),0 2px 0 rgba(40,50,90,.06);overflow:hidden}
#ROOT .doc .dh{color:#fff;font-weight:800;letter-spacing:.1em;text-align:center;padding:10px 0}
#ROOT .doc .db{display:flex;flex-direction:column;align-items:center;gap:10px;padding:16px 14px 0}
#ROOT .doc .db i{display:block;height:8px;border-radius:4px;background:#E3E6F0}
#ROOT .doc .sig{width:84%;display:flex;justify-content:space-between;align-items:center;margin-top:4px}
#ROOT .doc .seal{display:block;border-radius:50%;background:#F2B233;box-shadow:inset 0 0 0 4px #F8D27A}
#ROOT .pill{border-radius:999px;padding:8px 22px;font-weight:800;letter-spacing:.06em;white-space:nowrap;box-shadow:0 8px 18px rgba(40,50,90,.14)}
#ROOT .stamp{font-family:'JetBrains Mono',monospace;font-weight:800;letter-spacing:.06em;border:6px solid;border-radius:14px;padding:6px 22px;background:rgba(255,255,255,.88);white-space:nowrap;text-transform:uppercase}
#ROOT .card{position:absolute;background:#fff;border-radius:22px;box-shadow:0 14px 34px rgba(40,50,90,.12);display:flex;align-items:center;gap:22px;padding:0 28px}
#ROOT .card .tx{font-weight:800;font-size:36px;line-height:1.2;color:#22304F}
#ROOT .big{font-family:'JetBrains Mono',monospace;font-weight:800;line-height:1}
#ROOT .bar{position:absolute;background:#E9EBF3;border-radius:16px;overflow:hidden}
#ROOT .bar i{position:absolute;top:0;bottom:0;left:0;transform-origin:0 50%}
#ROOT .row{position:absolute;background:#fff;border-radius:16px;box-shadow:0 8px 20px rgba(40,50,90,.10);display:flex;align-items:center;gap:16px;padding:0 20px;font-weight:700;font-size:30px}
"""

JS_HELPERS = """
const tl = gsap.timeline({ paused: true });
const IN=(s,t,o={})=>tl.fromTo(s,{opacity:0,y:o.y??28,x:o.x??0,scale:o.s??1},{opacity:1,y:0,x:0,scale:1,duration:o.d??0.42,ease:o.e??'power3.out',stagger:o.st??0,immediateRender:true},t);
const POP=(s,t,o={})=>tl.fromTo(s,{opacity:0,scale:o.s??0.3,y:o.y??0},{opacity:1,scale:1,y:0,duration:o.d??0.5,ease:'back.out(2.2)',stagger:o.st??0,immediateRender:true},t);
const SLAM=(s,t,o={})=>tl.fromTo(s,{opacity:0,scale:o.s??2},{opacity:1,scale:1,duration:o.d??0.24,ease:'power4.in',immediateRender:true},t);
const GROW=(s,t,o={})=>tl.fromTo(s,{scaleX:0},{scaleX:1,duration:o.d??0.6,ease:o.e??'power2.out',immediateRender:true},t);
const FADE=(s,t,d=0.3)=>tl.to(s,{opacity:0,duration:d,ease:'power2.in'},t);
const DIM=(s,t,v=0.3)=>tl.to(s,{opacity:v,duration:0.35,ease:'power2.out'},t);
const MOVE=(s,t,v,d=0.7)=>tl.to(s,Object.assign({duration:d,ease:'power3.inOut'},v),t);
const BOB=(s,t,n=1)=>tl.fromTo(s,{y:0},{y:-14,duration:0.18,ease:'power2.out',yoyo:true,repeat:n*2-1,immediateRender:false},t);
"""

SCENES = []
def scene(sid, i0, label, stage, js, sfx=()):
    SCENES.append(dict(sid=sid, i0=i0, label=label, stage=stage, js=js, sfx=list(sfx)))

# ================================================================== scenes (stage coords: 768 x 600)
scene("hook", 0, "// 00 · MITOS",
    doc("h-doc", "w", 20, 110, 220) + arrow("h-ar", 262, 260, 130) + house("h-house", 410, 70, 300)
    + fig("h-anak", "anakL", 610, 280, 110, "ANAK"),
"""
  IN('#h-doc',0,{y:0,d:0.01}); IN('#h-ar',{r8},{x:-30,y:0}); POP('#h-house',{r8}+0.15);
  POP('#h-anak',{r11}); BOB('#h-anak',{r12});
""", sfx=[(6, "pop", .3), (8, "pop", .3), (11, "pop", .3)])

scene("belum", 13, "// 00 · MITOS",
    house("b-house", 214, 40, 340) + fig("b-anak", "anakL", 560, 300, 110, "ANAK", mood="flat")
    + stamp("b-st", "Belum tentu", 150, 250, 74),
"""
  IN('#b-house',0,{y:0,s:0.96}); IN('#b-anak',0.05,{y:0});
  SLAM('#b-st',{r15});
""", sfx=[(15, "stamp", .45)])

scene("beza", 17, "// 00 · DUA PERKARA BERBEZA",
    doc("z-w", "w", 30, 90, 260) + doc("z-h", "h", 478, 90, 260)
    + f'<div class="ab big" id="z-ne" style="left:318px;top:190px;font-size:140px;color:{RED}">≠</div>',
"""
  POP('#z-w',{r18}); POP('#z-h',{r20}); SLAM('#z-ne',{r22},{s:3});
""", sfx=[(18, "pop", .3), (20, "pop", .3), (22, "stamp", .35)])

tiles = "".join(
    f'<div class="card e-t" id="e-t{k}" style="left:{k*196}px;top:330px;width:180px;height:190px;flex-direction:column;justify-content:center;gap:10px;padding:0">'
    f'<span class="big" style="font-size:52px;color:{c}">0{k+1}</span><span style="font-weight:800;font-size:28px;color:#22304F">{t}</span></div>'
    for k, (t, c) in enumerate([("BILA", INDIGO), ("SIAPA", GREEN), ("BERAPA", GOLD), ("PROSES", RED)]))
scene("empat", 26, "// 00 · 4 PERBEZAAN",
    f'<div class="ab big" id="e-4" style="left:0;width:768px;top:0;text-align:center;font-size:250px;color:{GOLD}">4</div>' + tiles,
"""
  SLAM('#e-4',{r31},{s:1.8}); POP('#empat .e-t',{r32},{st:0.14,y:30});
""", sfx=[(31, "impact", .35), (32, "tick", .3)])

scene("b1", 40, "// 01 · BILA BERKUAT KUASA",
    f'<div class="ab" id="1-line" style="left:20px;top:330px;width:728px;height:8px;border-radius:4px;background:#22304F;transform-origin:0 50%"></div>'
    f'<div class="ab" id="1-div" style="left:380px;top:300px;width:8px;height:68px;border-radius:4px;background:{RED}"></div>'
    + fig("1-hid", "ali", 70, 80, 105) + fig("1-mati", "ali", 520, 80, 105, extra_cls="ghost")
    + pill("1-lh", "SEMASA HIDUP", 70, 360, "#fff", NAVY) + pill("1-lm", "SELEPAS MENINGGAL", 430, 360, "#fff", NAVY)
    + gift("1-g", 210, 170, 100) + pill("1-gp", "HIBAH", 205, 120, GREEN)
    + doc("1-d", "w", 660, 150, 100) + pill("1-dp", "WASIAT", 640, 100, INDIGO)
    + f'<div class="card" id="1-c" style="left:84px;top:450px;width:600px;height:120px;gap:18px">'
      f'<span class="pill" style="position:static;background:{GOLD};color:#fff;font-size:26px">HIBAH BERSYARAT</span>'
      f'<span style="font-weight:800;font-size:30px">ikut syarat</span><span id="1-ck" style="display:flex">' +
      '<svg viewBox="0 0 24 24" width="48"><circle cx="12" cy="12" r="11" fill="#1F9D74"/><path d="M7 12.5l3.5 3.5L17 9" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></span></div>',
"""
  GROW('#s1-line',{r42},{d:0.7}); POP('#s1-div',{r42}+0.5,{s:0});
  IN('#s1-hid',{r42}+0.3,{y:20}); IN('#s1-mati',{r42}+0.4,{y:20});
  IN('#s1-lm',{r49},{y:10}); POP('#s1-d',{r46}); POP('#s1-dp',{r46}+0.15);
  IN('#s1-lh',{r58},{y:10}); POP('#s1-g',{r53}); POP('#s1-gp',{r53}+0.15); BOB('#s1-hid',{r56});
  IN('#s1-c',{r65},{y:30}); POP('#s1-ck',{r75});
""", sfx=[(42, "whoosh", .22), (46, "pop", .3), (53, "pop", .3), (65, "swish", .25), (75, "ding", .25)])

scene("b2", 78, "// 02 · KEPADA SIAPA",
    '<div class="ab" id="2-A" style="left:0;top:0;width:768px;height:600px">'
    + doc("2-d", "w", 10, 20, 150) + arrow("2-ar", 180, 120, 110, col=INDIGO)
    + fig("2-kw", "kawan", 320, 10, 110, "BUKAN WARIS") + chk("2-kc", 420, 20)
    + fig("2-a", "anakL", 40, 300, 100, "ANAK") + fig("2-i", "isteri", 190, 300, 100, "ISTERI") + fig("2-s", "suami", 340, 300, 100, "SUAMI")
    + pill("2-wp", "WARIS", 170, 262, "#fff", NAVY)
    + stamp("2-st", "Perlu<br>persetujuan", 490, 330, 40, RED, -4)
    + '</div><div class="ab" id="2-B" style="left:0;top:0;width:768px;height:600px;opacity:0">'
    + gift("2-g", 300, 0, 160) + pill("2-sp", "SESIAPA SAHAJA", 214, 190, GREEN, "#fff", 30)
    + fig("2-b1", "anakP", 40, 290, 100, "ANAK") + fig("2-b2", "isteri", 210, 290, 100, "ISTERI")
    + fig("2-b3", "mak", 400, 290, 100, "IBU") + fig("2-b4", "ayah", 560, 290, 100, "BAPA")
    + chk("2-c1", 100, 300) + chk("2-c2", 285, 290) + chk("2-c3", 475, 290) + chk("2-c4", 635, 290)
    + '</div>',
"""
  POP('#s2-d',{r84}); IN('#s2-ar',{r88},{x:-30,y:0}); POP('#s2-kw',{r90}); POP('#s2-kc',{r92});
  POP('#s2-a',{r99}); POP('#s2-i',{r100}); POP('#s2-s',{r102}); IN('#s2-wp',{r97},{y:10});
  SLAM('#s2-st',{r105});
  FADE('#s2-A',{r112}-0.3); tl.fromTo('#s2-B',{opacity:0},{opacity:1,duration:0.01,immediateRender:true},{r112}-0.01);
  POP('#s2-g',{r112}); IN('#s2-sp',{r117},{y:14});
  POP('#s2-b1',{r120}); POP('#s2-b2',{r121}); POP('#s2-b3',{r123}); POP('#s2-b4',{r124});
  POP('#s2-c1',{r120}+0.2); POP('#s2-c2',{r121}+0.2); POP('#s2-c3',{r123}+0.2); POP('#s2-c4',{r124}+0.2);
""", sfx=[(84, "pop", .25), (90, "pop", .3), (105, "stamp", .4), (112, "pop", .3), (120, "ding", .22), (123, "ding", .22)])

scene("b3", 125, "// 03 · BERAPA BANYAK",
    f'<div class="ab" id="3-lw" style="left:0;top:0;display:flex;align-items:center;gap:14px;font-weight:800;font-size:30px"><svg viewBox="0 0 40 40" width="54"><rect x="7" y="3" width="26" height="34" rx="4" fill="#fff" stroke="#4F5BD5" stroke-width="3"/><rect x="7" y="3" width="26" height="9" rx="3" fill="#4F5BD5"/><path d="M13 20h14M13 26h14M13 31h9" stroke="#4F5BD5" stroke-width="2.6" stroke-linecap="round"/></svg><span>WASIAT</span></div>'
    + '<div class="bar" id="3-bw" style="left:0;top:96px;width:768px;height:80px">'
      f'<i id="3-fw" style="width:33.3%;background:{INDIGO}"></i>'
      '<span style="position:absolute;left:33.3%;top:0;bottom:0;width:4px;background:#fff"></span><span style="position:absolute;left:66.6%;top:0;bottom:0;width:4px;background:#fff"></span></div>'
    + pill("3-pw", "MAKS 1/3", 40, 200, INDIGO, "#fff", 28)
    + '<div class="row" id="3-r1" style="left:300px;top:196px;width:468px;height:60px">− hutang' '</div>'
    + '<div class="row" id="3-r2" style="left:300px;top:268px;width:468px;height:60px">− tanggungan</div>'
    + f'<div class="ab" id="3-lh" style="left:0;top:350px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:30px">{gift("y",0,0,60).replace("class=\"ab\"","style=\"position:relative;width:60px\"")}<span>HIBAH</span></div>'
    + '<div class="bar" id="3-bh" style="left:0;top:440px;width:768px;height:80px">'
      f'<i id="3-fh" style="width:100%;background:{GREEN}"></i></div>'
    + pill("3-ph", "TIADA HAD 1/3", 240, 538, GREEN, "#fff", 28),
"""
  IN('#s3-lw',{r132},{x:-30,y:0}); IN('#s3-bw',{r132}+0.1,{y:16});
  GROW('#s3-fw',{r137},{d:0.6}); POP('#s3-pw',{r138});
  IN('#s3-r1',{r148},{x:30,y:0}); IN('#s3-r2',{r150},{x:30,y:0});
  IN('#s3-lh',{r152},{x:-30,y:0}); IN('#s3-bh',{r152}+0.1,{y:16});
  GROW('#s3-fh',{r155},{d:1.0}); POP('#s3-ph',{r156});
""", sfx=[(137, "swish", .28), (138, "pop", .28), (148, "tick", .25), (150, "tick", .25), (155, "whoosh", .28), (156, "ding", .28)])

scene("b4", 162, "// 04 · PROSES PUSAKA",
    pill("4-tag", "★ RAMAI TAK TAHU", 230, -8, "#F6C445", NAVY, 28, ";transform:rotate(-3deg)")
    + '<div class="ab" id="4-box" style="left:0;top:80px;width:470px;height:470px;border:5px dashed #AAB1C6;border-radius:28px;background:rgba(255,255,255,.55)"></div>'
    + '<div class="ab" id="4-bl" style="left:24px;top:100px;font-weight:800;font-size:30px;letter-spacing:.06em">HARTA PUSAKA</div>'
    + '<div class="ab" id="4-bs" style="left:24px;top:142px;font-weight:600;font-size:28px;color:#8C95AD">pentadbiran → faraid</div>'
    + doc("4-d", "w", 50, 220, 150) + pill("4-dp", "MASIH TERTAKLUK", 30, 470, RED, "#fff", 26)
    + gift("4-g", 280, 270, 130) + pill("4-gp", "SAH &amp; SEMPURNA", 230, 420, GREEN, "#fff", 26)
    + pill("4-op", "TAK TERTAKLUK FARAID", 400, 470, GREEN, "#fff", 26),
"""
  POP('#s4-tag',{r166}); IN('#s4-box',{r170},{s:0.95,y:0}); IN('#s4-bl',{r170}+0.15,{y:10}); IN('#s4-bs',{r176},{y:10});
  POP('#s4-d',{r172}); POP('#s4-dp',{r174});
  POP('#s4-g',{r181}); POP('#s4-gp',{r183});
  MOVE('#s4-g',{r190},{x:340,y:-120},0.8); FADE('#s4-gp',{r190},0.25); POP('#s4-op',{r196});
""", sfx=[(166, "pop", .3), (172, "pop", .28), (181, "pop", .28), (190, "whoosh", .3), (196, "ding", .3)])

scene("contoh", 201, "// 05 · CONTOH",
    fig("c-ali", "ali", 20, 70, 110, "ENCIK ALI") + house("c-h", 230, 20, 300) + fig("c-ist", "isteri", 610, 70, 110, "ISTERI")
    + shield("c-sh", 480, 0, 80) + pill("c-mp", "MILIK ISTERI ✓", 260, 262, GREEN, "#fff", 28)
    + '<div class="ab" id="c-A" style="left:0;top:0;width:768px;height:600px">'
    + doc("c-dw", "w", 150, 360, 140) + pill("c-wf", "WARIS FARAID", 560, 330, RED, "#fff", 24)
    + fig("c-m", "mak", 360, 380, 80) + fig("c-y", "ayah", 450, 380, 80) + fig("c-a", "anakL", 540, 380, 80)
    + stamp("c-st", "Perlu persetujuan", 300, 540, 34, RED, -3)
    + '</div>'
    + doc("c-dh", "h", 150, 360, 140) + arrow("c-ar", 310, 440, 260),
"""
  POP('#c-ali',{r202}); POP('#c-h',{r206}); POP('#c-ist',{r209});
  POP('#c-dw',{r212}); POP('#c-wf',{r217});
  POP('#c-m',{r224}-0.4); POP('#c-y',{r224}-0.25); POP('#c-a',{r224}-0.1); SLAM('#c-st',{r224});
  FADE('#c-A',{r230}-0.3);
  POP('#c-dh',{r232}); IN('#c-ar',{r235},{x:-40,y:0}); MOVE('#c-dh',{r238},{x:450,y:-20},0.8);
  POP('#c-sh',{r242}); POP('#c-mp',{r242}+0.2); BOB('#c-ist',{r243});
""", sfx=[(206, "pop", .28), (212, "pop", .28), (224, "stamp", .38), (232, "pop", .28), (238, "whoosh", .3), (242, "ding", .35)])

rows = [("Rukun", True), ("Syarat", True), ("Pemilikan", False), ("Penyerahan harta", False)]
mag_rows = "".join(
    f'<div class="row m-r" id="m-r{k}" style="left:330px;top:{30 + k*92}px;width:438px;height:74px">'
    f'<span style="flex:1">{t}</span><span id="m-c{k}" style="display:flex"><svg viewBox="0 0 24 24" width="40"><circle cx="12" cy="12" r="11" fill="{GREEN if ok else RED}"/>'
    + ('<path d="M7 12.5l3.5 3.5L17 9" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' if ok else '<path d="M8 8l8 8M16 8l-8 8" stroke="#fff" stroke-width="2.8" stroke-linecap="round"/>')
    + '</svg></span></div>' for k, (t, ok) in enumerate(rows))
scene("magik", 248, "// 06 · INGAT",
    doc("m-d", "h", 20, 40, 260) + mag_rows + stamp("m-st", "Boleh dipertikaikan", 60, 440, 52, RED, -5),
"""
  POP('#m-d',{r250}); IN('#s_m-r0',{r254},{x:30,y:0}); IN('#s_m-r1',{r256},{x:30,y:0});
  IN('#s_m-r2',{r261},{x:30,y:0}); IN('#s_m-r3',{r263},{x:30,y:0});
  SLAM('#m-st',{r265});
""".replace("#s_m-r", "#m-r"), sfx=[(250, "pop", .28), (261, "tick", .3), (263, "tick", .3), (265, "stamp", .45)])

scene("penting", 268, "// 07 · WASIAT TETAP PENTING",
    doc("p-d", "w", 274, 0, 220)
    + f'<div class="card" id="p-1" style="left:0;top:330px;width:768px;height:120px"><div style="width:62px">{person_svg("wasi")}</div><span class="tx">Lantik wasi / pentadbir</span></div>'
    + f'<div class="card" id="p-2" style="left:0;top:470px;width:768px;height:120px"><div style="width:70px">' + gift("z", 0, 0, 70).replace('class="ab"', 'style="position:relative"') + '</div><span class="tx">Pemberian kepada bukan waris</span></div>',
"""
  POP('#p-d',{r271}); IN('#p-1',{r275},{x:-50,y:0}); IN('#p-2',{r279},{x:-50,y:0});
""", sfx=[(271, "pop", .28), (275, "swish", .25), (279, "swish", .25)])

scene("lengkap", 284, "// 08 · KESIMPULAN",
    doc("l-w", "w", 90, 60, 230) + f'<div class="ab big" id="l-p" style="left:350px;top:170px;font-size:110px;color:{NAVY}">+</div>'
    + doc("l-h", "h", 448, 60, 230) + pill("l-pp", "SALING MELENGKAPI ✓", 170, 420, GREEN, "#fff", 34)
    + f'<div class="ab big" id="l-x" style="left:0;width:768px;top:500px;text-align:center;font-size:30px;color:#8C95AD">tak perlu pilih</div>',
"""
  POP('#l-w',{r291}); POP('#l-p',{r292},{s:0}); POP('#l-h',{r293});
  MOVE('#l-w',{r295},{x:30},0.45); MOVE('#l-h',{r295},{x:-30},0.45); SLAM('#l-pp',{r295}+0.2,{s:1.6});
  IN('#l-x',{r287},{y:10});
""", sfx=[(291, "pop", .28), (293, "pop", .28), (295, "ding", .4)])

qcards = [("q-1", coins(70), "Aset apa yang kita ada?", 302),
          ("q-2", '<div style="display:flex;width:96px">' + "".join(f'<div style="width:44px;margin-right:-14px">{person_svg(r)}</div>' for r in ("isteri", "anakL", "anakP")) + "</div>", "Siapa yang nak dilindungi?", 307),
          ("q-3", '<div style="width:70px">' + gift("z", 0, 0, 70).replace('class="ab"', 'style="position:relative"') + "</div>", "Bagaimana harta diberikan?", 312)]
scene("soalan", 297, "// 09 · YANG PENTING, TAHU",
    "".join(f'<div class="card" id="{i}" style="left:0;top:{20 + k*190}px;width:768px;height:160px">'
            f'<span class="big" style="font-size:44px;color:{GOLD}">0{k+1}</span>{ic}<span class="tx">{t}</span></div>'
            for k, (i, ic, t, _) in enumerate(qcards)),
"""
  IN('#q-1',{r302},{x:-50,y:0}); IN('#q-2',{r307},{x:-50,y:0}); IN('#q-3',{r312},{x:-50,y:0});
""", sfx=[(302, "tick", .3), (307, "tick", .3), (312, "tick", .3)])

typed = "".join(f'<span class="k-ch" id="k-ch{k}">{c}</span>' for k, c in enumerate("HIBAH"))
scene("cta", 317, "// 10 · KOMEN",
    '<div class="ab" id="k-bub" style="left:184px;top:10px;width:400px;height:150px;background:#F6C445;border-radius:28px;display:flex;align-items:center;justify-content:center;box-shadow:0 16px 34px rgba(201,154,30,.35)">'
    f'<span class="big" style="font-size:84px;color:{NAVY};letter-spacing:.06em">HIBAH</span>'
    '<span style="position:absolute;left:170px;bottom:-26px;width:0;height:0;border-left:26px solid transparent;border-right:26px solid transparent;border-top:30px solid #F6C445"></span></div>'
    + '<div class="row" id="k-in" style="left:84px;top:230px;width:600px;height:96px;border-radius:999px;font-size:40px;gap:18px">'
      '<span style="width:44px;height:44px;border-radius:50%;background:#E3E6F0"></span>'
      f'<span style="flex:1;color:{GOLD};font-weight:800;letter-spacing:.06em">{typed}<span id="k-cur" style="color:{NAVY}">|</span></span>'
      f'<span id="k-send" style="width:60px;height:60px;border-radius:50%;background:{GREEN};display:flex;align-items:center;justify-content:center">'
      '<svg viewBox="0 0 24 24" width="30"><path d="M5 12h12M12 6l6 6-6 6" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></span></div>'
    + pill("k-f", "FOLLOW · PART 2 →", 184, 400, NAVY, "#fff", 36)
    + f'<div class="ab" id="k-l" style="left:0;width:768px;top:500px;text-align:center;font-weight:700;font-size:30px;color:#8C95AD">jenis-jenis hibah &amp; mana yang sesuai</div>',
"""
  POP('#k-bub',{r324}); IN('#k-in',{r324}+0.2,{y:20});
  document.querySelectorAll('#cta .k-ch').forEach((c,k)=>tl.fromTo(c,{opacity:0},{opacity:1,duration:0.01,immediateRender:true},{r325}+0.08*k));
  tl.fromTo('#k-send',{scale:1},{scale:0.82,duration:0.1,yoyo:true,repeat:1},{r325}+0.6);
  IN('#k-f',{r329},{y:20}); IN('#k-l',{r337},{y:10});
""", sfx=[(324, "pop", .3), (325, "tick", .2), (329, "swish", .25), (337, "ding", .25)])

# ------------------------------------------------------------------ assemble scenes
def prefix_ids(stage, js):
    # ids that start with a digit break CSS selectors: prefix with "s"
    stage = re.sub(r'id="(\d)', r'id="s\1', stage)
    return stage, js

for k, sc in enumerate(SCENES):
    sc["start"] = 0.0 if k == 0 else round(T(sc["i0"]) - 0.12, 3)
for k, sc in enumerate(SCENES):
    sc["end"] = SCENES[k + 1]["start"] if k + 1 < len(SCENES) else D
    sc["dur"] = round(sc["end"] - sc["start"], 3)

def fill(js, start):
    return re.sub(r"\{r(\d+)\}", lambda m: f"{max(0.0, T(int(m.group(1))) - start):.3f}", js)

SFX = []
for sc in SCENES:
    sid = sc["sid"]
    stage, js = prefix_ids(sc["stage"], sc["js"])
    js = fill(js, sc["start"])
    doc_html = f"""<template>
  <style>{BASE_CSS.replace('#ROOT', '#' + sid)}
  #{sid} .ghost{{opacity:.28;filter:grayscale(1)}}</style>
  <div id="{sid}" data-composition-id="{sid}" data-width="1080" data-height="1920">
    <div class="sc">
      <div class="lbl">{sc['label']}</div>
      <div class="stg">{stage}</div>
    </div>
  </div>
  <script>
{JS_HELPERS}
  IN('#{sid} .lbl',0.0,{{y:-10,d:0.3}});
{js}
  tl.to('#{sid} .sc',{{opacity:0,duration:0.22,ease:'power2.in'}},{sc['dur'] - 0.22:.3f});
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    open(os.path.join(PROJ, "compositions", f"{sid}.html"), "w").write(doc_html)
    SFX.append((sc["start"], "whoosh", 0.14))
    for i, f, v in sc["sfx"]:
        SFX.append((T(i), f, v))

# ------------------------------------------------------------------ kinetic text (word-by-word, coloured keywords)
COL = {}
for w in "hibah harta aset rumah rumahnya satu per tiga maksimum checklist komen part 2 empat 1/3".split(): COL[w] = GOLD
for w in "wasiat diwasiatkan berwasiat pewasiat wasi".split(): COL[w] = INDIGO
for w in "hidup sesiapa sahaja sah sempurna dikeluarkan milik melengkapi bersyarat isteri anak ibu bapa pentadbir lindungi follow tiada had betul".split(): COL[w] = GREEN
for w in "meninggal kematian tidak semestinya bukan persetujuan tertakluk hutang tanggungan magik dipertikaikan dipenuhi faraid berbeza".split(): COL[w] = RED
def clean(t): return re.sub(r"[^\w/\-]", "", t.lower())

blocks, cur = [], []
for k, w in enumerate(words):
    cur.append(w)
    nxt = words[k + 1] if k + 1 < len(words) else None
    chars = sum(len(x["text"]) + 1 for x in cur)
    end = w["text"][-1] in ".?!"
    soft = w["text"][-1] == "," and chars > 34
    if nxt is None or end or soft or chars > 62 or (nxt and nxt["start"] - w["end"] > 0.7):
        blocks.append(cur); cur = []
kin = []
for bi, b in enumerate(blocks):
    a = 0.0 if bi == 0 else max(0.0, b[0]["start"] - 0.08)
    e = blocks[bi + 1][0]["start"] - 0.06 if bi + 1 < len(blocks) else D
    spans = []
    for w in b:
        c = COL.get(clean(w["text"]), NAVY)
        spans.append(f'<span class="w" data-t="{w["start"]:.3f}" style="color:{c}">{html.escape(w["text"])}</span>')
    kin.append(f'      <div class="blk" data-a="{a:.3f}" data-b="{e:.3f}">{" ".join(spans)}</div>')

kinetic = """<template>
  <style>
    #kin{position:absolute;inset:0;pointer-events:none}
    #kin .blk{position:absolute;left:120px;width:768px;top:360px;height:250px;display:flex;flex-wrap:wrap;justify-content:center;align-content:center;
      column-gap:.55em;row-gap:6px;text-align:center;font-family:'JetBrains Mono',monospace;font-weight:800;font-size:50px;line-height:1.3;opacity:0;visibility:hidden}
    #kin .w{display:inline-block}
  </style>
  <div id="kin" data-composition-id="kin" data-width="1080" data-height="1920">
""" + "\n".join(kin) + """
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    document.querySelectorAll('#kin .blk').forEach((g) => {
      const a = +g.dataset.a, b = +g.dataset.b;
      tl.set(g, { visibility: 'visible', opacity: 1 }, a);
      g.querySelectorAll('.w').forEach((w) => {
        const t = Math.max(a, +w.dataset.t - 0.04);
        tl.fromTo(w, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.22, ease: 'power2.out', immediateRender: true }, t);
      });
      tl.to(g, { opacity: 0, duration: 0.12, ease: 'power1.in' }, b - 0.12);
      tl.set(g, { visibility: 'hidden' }, b);
    });
    window.__timelines["kin"] = tl;
  </script>
</template>
"""
open(os.path.join(PROJ, "compositions", "kin.html"), "w").write(kinetic)

# ------------------------------------------------------------------ root
scene_divs = "\n".join(
    f'      <div id="{sc["sid"]}" class="clip scene" data-composition-id="{sc["sid"]}" data-composition-src="compositions/{sc["sid"]}.html" '
    f'data-start="{sc["start"]}" data-duration="{sc["dur"]}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>'
    for sc in SCENES)
SFX.sort()
lens = {"whoosh": .55, "pop": .12, "ding": 1.2, "stamp": .35, "tick": .1, "swish": .32, "impact": 1.4, "riser": 1.6}
sfx_tags = "\n".join(
    f'      <audio id="sfx{k:02d}" class="clip" src="assets/sfx/{f}.wav" data-start="{t:.3f}" data-duration="{lens[f]}" data-volume="{v}" data-audio-group="sfx" data-track-index="{4 + k % 2}"></audio>'
    for k, (t, f, v) in enumerate(SFX))

index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700;800&display=swap" rel="stylesheet" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #F3F4F9; }}
      #root {{ width: 100%; height: 100%; position: relative; overflow: hidden; font-family: 'JetBrains Mono', monospace; }}
      #bg {{ position: absolute; inset: 0; background: linear-gradient(180deg, #F7F7FB 0%, #EEF0F8 55%, #F4F5FA 100%); }}
      .blob {{ position: absolute; border-radius: 50%; }}
      #blob1 {{ left: -200px; top: 380px; width: 900px; height: 900px; background: radial-gradient(circle, rgba(170,180,240,.30) 0%, rgba(170,180,240,0) 65%); }}
      #blob2 {{ right: -260px; top: 900px; width: 900px; height: 900px; background: radial-gradient(circle, rgba(255,214,170,.28) 0%, rgba(255,214,170,0) 65%); }}
      #blob3 {{ left: 200px; top: 1300px; width: 700px; height: 700px; background: radial-gradient(circle, rgba(160,225,205,.22) 0%, rgba(160,225,205,0) 65%); }}
      #ground {{ position: absolute; left: 174px; width: 660px; top: 1226px; height: 54px; border-radius: 50%; background: radial-gradient(ellipse, rgba(60,70,120,.16) 0%, rgba(60,70,120,0) 70%); }}
      .scene {{ z-index: 5; }}
      #kin {{ z-index: 6; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
      <div id="bg" data-layout-ignore><div class="blob" id="blob1"></div><div class="blob" id="blob2"></div><div class="blob" id="blob3"></div><div id="ground"></div></div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{D}" data-volume="1" data-track-index="1"></audio>
{scene_divs}
      <div id="kin" class="clip" data-composition-id="kin" data-composition-src="compositions/kin.html" data-start="0" data-duration="{D}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
      <hf-audio-group id="sfx"></hf-audio-group>
{sfx_tags}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo('#blob1', {{ x: 0, y: 0 }}, {{ x: 140, y: -120, duration: {D}, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#blob2', {{ x: 0, y: 0 }}, {{ x: -160, y: 140, duration: {D}, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#blob3', {{ x: 0, y: 0 }}, {{ x: 120, y: -90, duration: {D}, ease: 'sine.inOut' }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(PROJ, "index.html"), "w").write(index)
json.dump({"id": "hibah-anim", "name": "hibah-anim"}, open(os.path.join(PROJ, "meta.json"), "w"), indent=2)
print(f"{len(SCENES)} scenes, {len(blocks)} text blocks, {len(SFX)} sfx, D={D}")
