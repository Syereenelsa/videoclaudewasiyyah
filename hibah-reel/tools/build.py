#!/usr/bin/env python3
"""Generate the Hibah reel HyperFrames project (index.html + compositions/*).

Inputs (tools/): words_edit.json + pieces.json (from cut.py), grade.json.
Layout: top half = paper/dot-grid graphics (black + yellow), bottom half = A-roll.
Every cue is anchored to a spoken word by its ORIGINAL transcript index (W[i]).
"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
W_, H_ = 1080, 1920

words = json.load(open(os.path.join(HERE, "words_edit.json")))
cut = json.load(open(os.path.join(HERE, "pieces.json")))
D = cut["duration"]
pieces = cut["pieces"]
BYI = {w["i"]: w for w in words}

def T(i):
    """Edited-timeline start of original word i (falls forward to next existing word)."""
    while i not in BYI:
        i += 1
    return BYI[i]["start"]

# ------------------------------------------------------------------ icons
def ico(name, size=40, stroke="#111", sw=2.4):
    P = {
        "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
        "gift": '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7M7.5 8a2.5 2.5 0 0 1 0-5C10 3 12 8 12 8s2-5 4.5-5a2.5 2.5 0 0 1 0 5"/>',
        "house": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9v12h14V9"/><path d="M10 21v-6h4v6"/>',
        "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
        "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><circle cx="17" cy="9" r="2.8"/><path d="M16.5 14.2c3 .2 5 2.3 5 5.3"/>',
        "warn": '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
        "check": '<path d="M4 12.5l5 5L20 6"/>',
        "x": '<path d="M5 5l14 14M19 5 5 19"/>',
        "arrow": '<path d="M3 12h17M14 5l7 7-7 7"/>',
        "down": '<path d="M12 3v17M5 14l7 7 7-7"/>',
        "scale": '<path d="M12 3v18M5 7h14M5 7l-3 7a3.5 3.5 0 0 0 6 0zM19 7l-3 7a3.5 3.5 0 0 0 6 0zM8 21h8"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M17 6l3 3M15 8l2 2"/>',
        "hand": '<path d="M7 11V6a2 2 0 0 1 4 0v5M11 10V4a2 2 0 0 1 4 0v6M15 10V6a2 2 0 0 1 4 0v8a7 7 0 0 1-7 7h-1a7 7 0 0 1-6-3.5L3 13a2 2 0 0 1 3.4-2L7 12"/>',
        "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L3 21l1.9-6.4A8 8 0 1 1 21 12z"/>',
        "plus": '<path d="M12 4v16M4 12h16"/>',
        "list": '<path d="M9 6h12M9 12h12M9 18h12"/><path d="M4 6l1 1 2-2M4 12l1 1 2-2M4 18l1 1 2-2"/>',
        "coin": '<circle cx="12" cy="12" r="9"/><path d="M14.5 9.5c-.5-1-1.5-1.5-2.5-1.5-1.4 0-2.5.8-2.5 2s1.1 1.6 2.5 2 2.5.8 2.5 2-1.1 2-2.5 2c-1 0-2-.5-2.5-1.5M12 6.5v1.5M12 16v1.5"/>',
    }[name]
    return (f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{P}</svg>')

# ------------------------------------------------------------------ shared scene css
BASE_CSS = """
#ROOT{position:absolute;inset:0;overflow:visible;pointer-events:none;color:#111;font-family:'Plus Jakarta Sans',sans-serif}
#ROOT .sc{position:absolute;left:0;top:0;width:1080px;height:960px;transform:translate(72px,168px) scale(0.8);transform-origin:0 0}
#ROOT .bar{position:absolute;left:60px;right:60px;top:150px;height:58px;display:flex;justify-content:space-between;align-items:center;
  border:3px solid #111;background:#FBFAF6;padding:0 22px;transform-origin:0 50%}
#ROOT .bar .t{font-family:'Space Mono',monospace;font-weight:700;font-size:35px;letter-spacing:.14em}
#ROOT .dots{display:flex;gap:9px;align-items:center}
#ROOT .dots i{width:13px;height:13px;border-radius:50%;background:#111}
#ROOT .dots i.on{background:#F7D728;border-radius:2px;outline:2.5px solid #111;width:15px;height:15px}
#ROOT .dots i.off{background:#cfcfcf}
#ROOT .ttl{position:absolute;left:60px;top:236px;font-family:'Anton',sans-serif;font-size:100px;line-height:1.06;text-transform:uppercase;white-space:nowrap}
#ROOT .hl{display:inline-block;background:#F7D728;padding:6px 14px 0;line-height:1.12}
#ROOT .ab{position:absolute}
#ROOT .box{position:absolute;border:4px solid #111;background:#FBFAF6;box-shadow:8px 8px 0 #111;display:flex;align-items:center;justify-content:center;gap:16px}
#ROOT .box.y{background:#F7D728}
#ROOT .box.k{background:#111;color:#F7D728}
#ROOT .box.d{border-style:dashed;box-shadow:none}
#ROOT .anton{font-family:'Anton',sans-serif;text-transform:uppercase;line-height:1}
#ROOT .mono{font-family:'Space Mono',monospace;font-weight:700;letter-spacing:.12em;text-transform:uppercase}
#ROOT .lab{position:absolute;font-family:'Space Mono',monospace;font-weight:700;font-size:35px;letter-spacing:.12em;text-transform:uppercase;background:#FBFAF6;padding:2px 8px;white-space:nowrap}
#ROOT .chip{position:absolute;display:flex;align-items:center;gap:12px;border:3.5px solid #111;background:#FBFAF6;padding:10px 20px;font-weight:800;font-size:35px;box-shadow:6px 6px 0 #111}
#ROOT .chip.y{background:#F7D728}
#ROOT .stamp{position:absolute;font-family:'Anton',sans-serif;text-transform:uppercase;border:7px solid #111;padding:8px 26px 4px;line-height:1.05;background:#FBFAF6}
#ROOT .stamp.r{color:#D93A3F;border-color:#D93A3F}
#ROOT .stamp.y{background:#F7D728}
#ROOT .tag{position:absolute;font-family:'Space Mono',monospace;font-weight:700;font-size:35px;letter-spacing:.1em;background:#F7D728;border:3px solid #111;padding:5px 14px;white-space:nowrap}
#ROOT .ic{flex:none}
#ROOT .ln{position:absolute;background:#111;transform-origin:0 50%}
"""

JS_HELPERS = """
const tl = gsap.timeline({ paused: true });
const IN=(s,t,o={})=>tl.fromTo(s,{opacity:0,y:o.y??30,x:o.x??0,scale:o.s??1},{opacity:1,y:0,x:0,scale:1,duration:o.d??0.38,ease:o.e??'power3.out',stagger:o.st??0,immediateRender:true},t);
const POP=(s,t,o={})=>tl.fromTo(s,{opacity:0,scale:o.s??0.4,rotation:o.r0??0},{opacity:1,scale:1,rotation:o.r??0,duration:o.d??0.45,ease:'back.out(2.4)',stagger:o.st??0},t);
const SLAM=(s,t,o={})=>tl.fromTo(s,{opacity:0,scale:o.s??2.2,rotation:o.r??0},{opacity:1,scale:1,rotation:o.r??0,duration:o.d??0.22,ease:'power4.in'},t);
const WIPE=(s,t,o={})=>tl.fromTo(s,{scaleX:0},{scaleX:1,duration:o.d??0.45,ease:o.e??'power3.inOut'},t);
const DROP=(s,t,o={})=>tl.fromTo(s,{scaleY:0,transformOrigin:'50% 0%'},{scaleY:1,duration:o.d??0.35,ease:'power3.out'},t);
const HL=(s,t,o={})=>tl.fromTo(s,{backgroundSize:'0% 100%'},{backgroundSize:'100% 100%',duration:o.d??0.35,ease:'power2.out'},t);
const OUT=(s,t,d=0.22)=>tl.to(s,{opacity:0,y:-14,duration:d,ease:'power2.in'},t);
"""

SCENES = []   # (sid, start, end, css, body, js)
SFX = []      # (t_abs, file, vol)

def bar(label, n=None, total=4):
    if n is None:
        dots = ""
    else:
        dots = '<span class="dots">' + "".join(
            '<i class="on"></i>' if k == n else ('<i></i>' if k < n else '<i class="off"></i>') for k in range(1, total + 1)) + "</span>"
    return f'<div class="bar"><span class="t">{label}</span>{dots}</div>'

def scene(sid, i0, body, js, css="", sfx=()):
    SCENES.append({"sid": sid, "i0": i0, "body": body, "js": js, "css": css, "sfx": list(sfx)})

# ================================================================== scenes
# Each body/js uses {r(i)} = time of word i relative to the scene start (filled in later).

scene("hook", 0, ("""
  {BAR}
  <div class="ttl" id="h-t">Dah tulis <span class="hl">wasiat?</span></div>
  <div class="box" id="h-house" style="left:110px;top:430px;width:230px;height:230px">""" + ico("house", 150, sw=2) + """</div>
  <div class="ab anton" id="h-eq" style="left:385px;top:470px;font-size:150px">=</div>
  <div class="box y" id="h-anak" style="left:500px;top:430px;width:470px;height:230px;flex-direction:column;gap:6px">
    <span class="mono" style="font-size:35px">RUMAH AUTOMATIK</span><span class="anton" style="font-size:96px">HAK ANAK?</span></div>
  <div class="lab" id="h-l" style="left:110px;top:720px">RAMAI ORANG INGAT…</div>
""").replace("{BAR}", bar("WASIAT VS HIBAH · PENGENALAN")), """
  WIPE('#hook .bar',0.05); IN('#h-t',0.15,{y:40});
  IN('#h-l',{r1},{y:12});
  POP('#h-house',{r8}); POP('#h-eq',{r9},{s:0.2}); POP('#h-anak',{r10});
""", sfx=[(1, "pop", .3), (8, "pop", .35), (10, "pop", .3)])

scene("belum", 13, ("""
  {BAR}
  <div class="ttl" id="b-t" style="font-size:88px">Tapi sebenarnya…</div>
  <div class="stamp r" id="b-s" style="left:130px;top:430px;font-size:132px;transform:rotate(-5deg)">Tidak<br>semestinya.</div>
""").replace("{BAR}", bar("WASIAT VS HIBAH · PENGENALAN")), """
  WIPE('#belum .bar',0.0,{d:0.3}); IN('#b-t',0.05,{y:30});
  SLAM('#b-s',{r15},{r:-5});
""", sfx=[(15, "stamp", .5)])

scene("beza", 17, ("""
  {BAR}
  <div class="ttl" id="z-t">Dua perkara <span class="hl">berbeza</span></div>
  <div class="box" id="z-w" style="left:60px;top:450px;width:400px;height:220px;flex-direction:column;gap:10px">""" + ico("doc", 70) + """<span class="anton" style="font-size:80px">Wasiat</span></div>
  <div class="ab anton" id="z-ne" style="left:488px;top:478px;font-size:150px">≠</div>
  <div class="box y" id="z-h" style="left:620px;top:450px;width:400px;height:220px;flex-direction:column;gap:10px">""" + ico("gift", 70) + """<span class="anton" style="font-size:80px">Hibah</span></div>
""").replace("{BAR}", bar("WASIAT VS HIBAH · PENGENALAN")), """
  WIPE('#beza .bar',0.0,{d:0.3}); IN('#z-t',0.05);
  POP('#z-w',{r18}); POP('#z-h',{r20}); SLAM('#z-ne',{r22},{s:3});
""", sfx=[(18, "pop", .3), (20, "pop", .3), (22, "stamp", .4)])

scene("empat", 26, ("""
  {BAR}
  <div class="box y" id="e-4" style="left:60px;top:250px;width:300px;height:400px"><span class="anton" style="font-size:330px;margin-top:20px">4</span></div>
  <div class="ab anton" id="e-a" style="left:400px;top:262px;font-size:136px">Perbezaan</div>
  <div class="ab anton" id="e-b" style="left:400px;top:410px;font-size:136px"><span class="hl" style="background:#111;color:#F7D728">penting</span></div>
  <div class="ab" id="e-row" style="left:400px;top:585px;display:flex;gap:18px">
    <span class="tag e-n" style="position:static;font-size:35px">01</span><span class="tag e-n" style="position:static;font-size:35px">02</span>
    <span class="tag e-n" style="position:static;font-size:35px">03</span><span class="tag e-n" style="position:static;font-size:35px">04</span></div>
  <div class="lab" id="e-l" style="left:60px;top:720px;font-size:35px">→ setiap pemilik aset kena tahu</div>
""").replace("{BAR}", bar("WASIAT VS HIBAH · PENGENALAN")), """
  WIPE('#empat .bar',0.0,{d:0.3});
  SLAM('#e-4',{r31},{s:1.8}); IN('#e-a',{r32},{x:-30,y:0}); IN('#e-b',{r33},{x:-30,y:0});
  POP('#empat .e-n',{r33}+0.25,{st:0.1}); IN('#e-l',{r35},{y:14});
""", sfx=[(31, "impact", .4), (33, "tick", .3)])

scene("b1", 40, ("""
  {BAR}
  <div class="ttl" id="s1-t">Bila berkuat <span class="hl">kuasa?</span></div>
  <div class="ln" id="s1-line" style="left:80px;top:575px;width:920px;height:7px"></div>
  <div class="ab" id="s1-mk" style="left:604px;top:540px;width:22px;height:78px;background:#111"></div>
  <div class="lab" id="s1-lh" style="left:80px;top:605px">◀ semasa hidup</div>
  <div class="lab" id="s1-ld" style="left:640px;top:605px">meninggal dunia ▶</div>
  <div class="box y" id="s1-h" style="left:120px;top:400px;width:380px;height:130px;gap:14px">""" + ico("gift", 54) + """<span class="anton" style="font-size:68px">Hibah</span></div>
  <div class="box" id="s1-w" style="left:660px;top:400px;width:340px;height:130px;gap:14px">""" + ico("doc", 54) + """<span class="anton" style="font-size:68px">Wasiat</span></div>
  <div class="chip" id="s1-c" style="left:80px;top:690px;font-size:35px;padding:12px 20px"><span class="tag" style="position:static;font-size:35px">+ ADA JUGA</span>Hibah bersyarat</div>
  <div class="lab" id="s1-c2" style="left:80px;top:790px;font-size:35px">pelaksanaan ikut syarat dipersetujui</div>
""").replace("{BAR}", bar("BAB 01 · BILA BERKUAT KUASA", 1)), """
  WIPE('#b1 .bar',0.0); IN('#s1-t',0.1);
  WIPE('#s1-line',{r42},{d:0.6}); DROP('#s1-mk',{r42}+0.45);
  IN('#s1-ld',{r49},{y:10}); POP('#s1-w',{r46});
  IN('#s1-lh',{r58},{y:10}); POP('#s1-h',{r53});
  IN('#s1-c',{r65},{x:-40,y:0}); IN('#s1-c2',{r72},{y:10});
""", sfx=[(42, "whoosh", .25), (46, "pop", .32), (53, "pop", .32), (65, "swish", .3)])

scene("b2", 78, ("""
  {BAR}
  <div class="ttl" id="s2-t">Kepada <span class="hl">siapa?</span></div>
  <div class="box" id="s2-wh" style="left:60px;top:390px;width:450px;height:84px;gap:12px">""" + ico("doc", 44) + """<span class="anton" style="font-size:52px">Wasiat</span></div>
  <div class="box y" id="s2-hh" style="left:570px;top:390px;width:450px;height:84px;gap:12px">""" + ico("gift", 44) + """<span class="anton" style="font-size:52px">Hibah</span></div>
  <div class="ab" id="s2-w1" style="left:60px;top:510px;width:450px;font-weight:800;font-size:38px;line-height:1.15">Bukan waris faraid</div>
  <div class="ab" id="s2-w2" style="left:60px;top:566px;width:450px;font-weight:600;font-size:35px;line-height:1.25;color:#333">Kepada waris?<br>(anak, isteri, suami)</div>
  <div class="stamp r" id="s2-ws" style="left:60px;top:675px;font-size:46px;transform:rotate(-3deg);border-width:5px">Perlu persetujuan</div>
  <div class="lab" id="s2-w3" style="left:60px;top:768px;font-size:35px">dari waris lain</div>
  <div class="ab" id="s2-h1" style="left:570px;top:510px;width:450px;font-weight:800;font-size:38px">Sesiapa sahaja</div>
  <div class="chip y c2" id="s2-c1" style="left:570px;top:580px;font-size:35px;padding:6px 16px">""" + ico("check", 28, sw=3.2) + """Anak</div>
  <div class="chip y c2" id="s2-c2" style="left:770px;top:580px;font-size:35px;padding:6px 16px">""" + ico("check", 28, sw=3.2) + """Isteri</div>
  <div class="chip y c2" id="s2-c3" style="left:570px;top:665px;font-size:35px;padding:6px 16px">""" + ico("check", 28, sw=3.2) + """Ibu bapa</div>
""").replace("{BAR}", bar("BAB 02 · KEPADA SIAPA", 2)), """
  WIPE('#b2 .bar',0.0); IN('#s2-t',0.1);
  IN('#s2-wh',{r84},{y:20}); IN('#s2-w1',{r89},{y:16}); IN('#s2-w2',{r96},{y:12});
  SLAM('#s2-ws',{r104},{r:-3,s:1.8}); IN('#s2-w3',{r109},{y:10});
  IN('#s2-hh',{r112},{y:20}); IN('#s2-h1',{r117},{y:16});
  POP('#s2-c1',{r120}); POP('#s2-c2',{r121}); POP('#s2-c3',{r123});
""", sfx=[(84, "pop", .25), (104, "stamp", .45), (112, "pop", .25), (120, "ding", .3)])

scene("b3", 125, ("""
  {BAR}
  <div class="ttl" id="s3-t">Berapa <span class="hl">banyak?</span></div>
  <div class="box" id="s3-wl" style="left:60px;top:410px;width:230px;height:96px"><span class="anton" style="font-size:52px">Wasiat</span></div>
  <div class="ab" id="s3-wb" style="left:320px;top:416px;width:400px;height:84px;border:4px solid #111;display:flex;background:#FBFAF6">
    <i id="s3-f1" style="flex:1;background:#111;transform-origin:0 50%"></i><i style="flex:1;border-left:4px solid #111"></i><i style="flex:1;border-left:4px solid #111"></i></div>
  <div class="ab anton" id="s3-wn" style="left:748px;top:416px;font-size:80px;white-space:nowrap">Max 1/3</div>
  <div class="lab" id="s3-wd" style="left:320px;top:520px;font-size:35px">harta pusaka bersih</div>
  <div class="chip" id="s3-hu" style="left:320px;top:568px;font-size:35px;padding:6px 14px;box-shadow:4px 4px 0 #111">""" + ico("coin", 28) + """selepas tolak hutang &amp; tanggungan</div>
  <div class="box y" id="s3-hl" style="left:60px;top:670px;width:230px;height:96px"><span class="anton" style="font-size:52px">Hibah</span></div>
  <div class="ab" id="s3-hb" style="left:320px;top:676px;width:400px;height:84px;border:4px solid #111;background:#FBFAF6;overflow:hidden">
    <i id="s3-hf" style="position:absolute;inset:0;background:#F7D728;transform-origin:0 50%"></i></div>
  <div class="ab anton" id="s3-hn" style="left:748px;top:680px;font-size:72px;white-space:nowrap">Tiada had</div>
""").replace("{BAR}", bar("BAB 03 · BERAPA BANYAK", 3)), """
  WIPE('#b3 .bar',0.0); IN('#s3-t',0.1);
  IN('#s3-wl',{r132},{x:-30,y:0}); IN('#s3-wb',{r132}+0.1,{x:-30,y:0});
  WIPE('#s3-f1',{r137},{d:0.5}); POP('#s3-wn',{r138}); IN('#s3-wd',{r141},{y:10});
  POP('#s3-hu',{r148});
  IN('#s3-hl',{r152},{x:-30,y:0}); IN('#s3-hb',{r152}+0.1,{x:-30,y:0});
  WIPE('#s3-hf',{r155},{d:0.8,e:'power2.out'}); POP('#s3-hn',{r156});
""", sfx=[(137, "swish", .3), (138, "pop", .3), (148, "pop", .25), (155, "whoosh", .3), (156, "ding", .3)])

scene("b4", 162, ("""
  {BAR}
  <div class="ttl" id="s4-t">Proses <span class="hl">pusaka</span></div>
  <div class="tag" id="s4-tag" style="left:690px;top:262px;font-size:35px;transform:rotate(-4deg)">★ RAMAI TAK TAHU</div>
  <div class="box d" id="s4-pz" style="left:60px;top:400px;width:560px;height:400px;align-items:flex-start;justify-content:flex-start;padding:22px;flex-direction:column;gap:6px">
    <span class="mono" style="font-size:35px">Harta pusaka</span><span style="font-weight:600;font-size:35px;color:#444">pentadbiran → faraid</span></div>
  <div class="box" id="s4-w" style="left:100px;top:540px;width:290px;height:110px;gap:12px">""" + ico("doc", 46) + """<span class="anton" style="font-size:56px">Wasiat</span></div>
  <div class="lab" id="s4-wl" style="left:100px;top:690px;font-size:35px">masih tertakluk</div>
  <div class="box y" id="s4-h" style="left:690px;top:430px;width:330px;height:110px;gap:12px">""" + ico("gift", 46) + """<span class="anton" style="font-size:56px">Hibah</span></div>
  <div class="ab" id="s4-ar" style="left:560px;top:458px">""" + ico("arrow", 110, sw=2.6) + """</div>
  <div class="lab" id="s4-hs" style="left:690px;top:562px;font-size:35px">sah &amp; sempurna</div>
    <div class="stamp y" id="s4-st" style="left:660px;top:640px;font-size:44px;transform:rotate(-4deg);border-width:5px">Tak tertakluk<br>faraid</div>
""").replace("{BAR}", bar("BAB 04 · PROSES PUSAKA", 4)), """
  WIPE('#b4 .bar',0.0); IN('#s4-t',0.1); SLAM('#s4-tag',{r166},{r:-4,s:1.8});
  IN('#s4-pz',{r170},{s:0.96,y:0}); POP('#s4-w',{r172}); IN('#s4-wl',{r174},{y:10});
  tl.fromTo('#s4-h',{opacity:0,x:-480,y:140,scale:0.9},{opacity:1,x:-480,y:140,scale:1,duration:0.35,ease:'back.out(2)',immediateRender:true},{r181});
  IN('#s4-hs',{r183},{y:10});
  tl.to('#s4-h',{x:0,y:0,duration:0.7,ease:'power3.inOut'},{r190}); IN('#s4-ar',{r190}+0.35,{x:-30,y:0}); 
  SLAM('#s4-st',{r196},{r:-4,s:1.8});
""", sfx=[(166, "stamp", .4), (172, "pop", .3), (181, "pop", .3), (190, "whoosh", .32), (196, "stamp", .45)])

scene("contoh", 201, ("""
  {BAR}
  <div class="ttl" id="c-t">Contoh: <span class="hl">Encik Ali</span></div>
  <div class="ab" id="c-row" style="left:60px;top:378px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:35px;background:#FBFAF6;padding:4px 8px">""" + ico("house", 44) + """Rumah""" + ico("arrow", 40) + ico("user", 44) + """Isteri</div>
  <div class="box" id="c-a" style="left:60px;top:460px;width:450px;height:340px;flex-direction:column;align-items:stretch;justify-content:flex-start;padding:18px 20px;gap:12px">
    <span class="mono" style="font-size:35px">Wasiat sahaja</span>
    <span id="c-a1" style="border:3px solid #111;padding:8px 12px;font-weight:700;font-size:35px">Isteri = waris faraid</span>
    <span id="c-a2" style="display:flex;justify-content:center">""" + ico("down", 34) + """</span>
    <span id="c-a3" style="display:flex;align-items:center;gap:10px;border:3px dashed #D93A3F;color:#D93A3F;padding:8px 12px;font-weight:800;font-size:35px;line-height:1.2">""" + ico("x", 34, stroke="#D93A3F", sw=3) + """Perlu persetujuan waris lain</span></div>
  <div class="box y" id="c-b" style="left:570px;top:460px;width:450px;height:340px;flex-direction:column;align-items:stretch;justify-content:flex-start;padding:18px 20px;gap:12px">
    <span class="mono" style="font-size:35px">Hibah betul &amp; sah</span>
    <span id="c-b1" style="border:3px solid #111;background:#FBFAF6;padding:8px 12px;font-weight:700;font-size:35px">Ikut struktur hibah</span>
    <span id="c-b2" style="display:flex;justify-content:center">""" + ico("down", 34) + """</span>
    <span id="c-b3" style="display:flex;align-items:center;gap:10px;border:3px solid #111;background:#111;color:#F7D728;padding:8px 12px;font-weight:800;font-size:35px;line-height:1.2">""" + ico("check", 34, stroke="#F7D728", sw=3.2) + """Rumah boleh jadi milik isteri</span></div>
""").replace("{BAR}", bar("CONTOH · RUMAH UNTUK ISTERI")), """
  WIPE('#contoh .bar',0.0); IN('#c-t',0.1);
  IN('#c-row',{r206},{x:-30,y:0});
  IN('#c-a',{r211},{y:24}); IN('#c-a1',{r215},{y:10}); IN('#c-a2',{r219},{y:-10}); SLAM('#c-a3',{r224},{s:1.5});
  IN('#c-b',{r231},{y:24}); IN('#c-b1',{r233},{y:10}); IN('#c-b2',{r238},{y:-10}); SLAM('#c-b3',{r240},{s:1.5});
""", sfx=[(206, "swish", .25), (224, "stamp", .35), (240, "ding", .35)])

scene("magik", 248, ("""
  {BAR}
  <div class="ttl" id="m-t" style="font-size:92px">Hibah bukan <span class="hl" id="m-hl">magik</span></div>
  <div class="ab" id="m-w" style="left:60px;top:395px;display:flex;align-items:center;gap:16px;font-weight:800;font-size:36px;background:#FBFAF6;padding:4px 8px">
    <span style="background:#F7D728;border:3.5px solid #111;width:62px;height:62px;display:flex;align-items:center;justify-content:center">""" + ico("warn", 36, sw=2.6) + """</span>Kalau rukun &amp; syarat tak dipenuhi</div>
  <div class="lab" id="m-c" style="left:60px;top:505px;font-size:35px">contohnya isu:</div>
  <div class="chip" id="m-1" style="left:60px;top:550px">""" + ico("key", 36) + """Pemilikan</div>
  <div class="chip" id="m-2" style="left:400px;top:550px">""" + ico("hand", 36) + """Penyerahan harta</div>
  <div class="stamp r" id="m-s" style="left:150px;top:670px;font-size:76px;transform:rotate(-4deg)">Boleh dipertikaikan</div>
""").replace("{BAR}", bar("INGAT · JANGAN SALAH FAHAM")), """
  WIPE('#magik .bar',0.0); IN('#m-t',0.05);
  IN('#m-w',{r253},{x:-30,y:0}); IN('#m-c',{r259},{y:10});
  POP('#m-1',{r261}); POP('#m-2',{r263});
  SLAM('#m-s',{r265},{r:-4,s:1.9});
""", sfx=[(261, "pop", .3), (263, "pop", .3), (265, "stamp", .5)])

scene("penting", 268, ("""
  {BAR}
  <div class="ttl" id="p-t" style="font-size:94px">Wasiat <span class="hl">tetap penting</span></div>
  <div class="box" id="p-1" style="left:60px;top:420px;width:960px;height:140px;justify-content:flex-start;padding:0 28px;gap:24px">
    <span class="anton" style="font-size:66px;background:#F7D728;border:3px solid #111;padding:4px 14px 0">01</span>""" + ico("users", 56) + """<span style="font-weight:800;font-size:44px">Lantik wasi / pentadbir</span></div>
  <div class="box" id="p-2" style="left:60px;top:610px;width:960px;height:140px;justify-content:flex-start;padding:0 28px;gap:24px">
    <span class="anton" style="font-size:66px;background:#F7D728;border:3px solid #111;padding:4px 14px 0">02</span>""" + ico("gift", 56) + """<span style="font-weight:800;font-size:40px;line-height:1.15">Rancang pemberian<br>kepada bukan waris</span></div>
""").replace("{BAR}", bar("INGAT · JANGAN LUPA")), """
  WIPE('#penting .bar',0.0); IN('#p-t',0.1);
  IN('#p-1',{r275},{x:-60,y:0}); IN('#p-2',{r279},{x:-60,y:0});
""", sfx=[(275, "swish", .28), (279, "swish", .28)])

scene("lengkap", 284, ("""
  {BAR}
  <div class="ttl" id="l-t">Tak perlu <span class="hl">pilih</span></div>
  <div class="box" id="l-w" style="left:90px;top:410px;width:360px;height:140px;gap:14px">""" + ico("doc", 54) + """<span class="anton" style="font-size:66px">Wasiat</span></div>
  <div class="ab" id="l-p" style="left:495px;top:440px">""" + ico("plus", 90, sw=3.2) + """</div>
  <div class="box y" id="l-h" style="left:630px;top:410px;width:360px;height:140px;gap:14px">""" + ico("gift", 54) + """<span class="anton" style="font-size:66px">Hibah</span></div>
  <div class="ab" id="l-d" style="left:500px;top:575px">""" + ico("down", 80, sw=2.6) + """</div>
  <div class="box y" id="l-r" style="left:170px;top:670px;width:740px;height:130px;gap:20px"><span class="anton" style="font-size:78px">= Saling melengkapi</span>""" + ico("check", 64, sw=3) + """</div>
""").replace("{BAR}", bar("KESIMPULAN")), """
  WIPE('#lengkap .bar',0.0); IN('#l-t',0.1);
  POP('#l-w',{r291}); POP('#l-p',{r292},{s:0.2}); POP('#l-h',{r293});
  IN('#l-d',{r294},{y:-20}); SLAM('#l-r',{r295},{s:1.6});
""", sfx=[(291, "pop", .3), (293, "pop", .3), (295, "ding", .4)])

scene("soalan", 297, ("""
  {BAR}
  <div class="ttl" id="q-t" style="font-size:94px">Yang penting, <span class="hl">tahu:</span></div>
  <div class="box q" id="q-1" style="left:60px;top:390px;width:960px;height:120px;justify-content:flex-start;padding:0 26px;gap:22px">
    <span class="anton" style="font-size:60px;background:#F7D728;border:3px solid #111;padding:4px 12px 0">01</span>""" + ico("coin", 50) + """<span style="font-weight:800;font-size:42px">Aset apa yang kita ada?</span></div>
  <div class="box q" id="q-2" style="left:60px;top:540px;width:960px;height:120px;justify-content:flex-start;padding:0 26px;gap:22px">
    <span class="anton" style="font-size:60px;background:#F7D728;border:3px solid #111;padding:4px 12px 0">02</span>""" + ico("users", 50) + """<span style="font-weight:800;font-size:42px">Siapa yang nak dilindungi?</span></div>
  <div class="box q" id="q-3" style="left:60px;top:690px;width:960px;height:120px;justify-content:flex-start;padding:0 26px;gap:22px">
    <span class="anton" style="font-size:60px;background:#F7D728;border:3px solid #111;padding:4px 12px 0">03</span>""" + ico("gift", 50) + """<span style="font-weight:800;font-size:42px">Bagaimana harta diberikan?</span></div>
""").replace("{BAR}", bar("SEBELUM MERANCANG")), """
  WIPE('#soalan .bar',0.0); IN('#q-t',0.1);
  IN('#q-1',{r302},{x:-60,y:0}); IN('#q-2',{r307},{x:-60,y:0}); IN('#q-3',{r312},{x:-60,y:0});
""", sfx=[(302, "tick", .3), (307, "tick", .3), (312, "tick", .3)])

scene("cta", 317, ("""
  {BAR}
  <div class="ttl" id="k-t">Nak <span class="hl">checklist?</span></div>
  <div class="box" id="k-b" style="left:60px;top:400px;width:960px;height:190px;gap:30px">""" + ico("chat", 80) + """<span class="anton" style="font-size:96px">Komen</span>
    <span class="anton" id="k-kw" style="font-size:110px;background:#111;color:#F7D728;padding:10px 26px 2px">Hibah</span></div>
  <div class="box y" id="k-f" style="left:60px;top:640px;width:600px;height:110px;gap:16px"><span class="anton" style="font-size:60px">Follow untuk part 2</span>""" + ico("arrow", 50, sw=3) + """</div>
  <div class="lab" id="k-l" style="left:60px;top:785px;font-size:35px">→ jenis-jenis hibah &amp; mana sesuai</div>
""").replace("{BAR}", bar("CHECKLIST PERANCANGAN · PART 2")), """
  WIPE('#cta .bar',0.0); IN('#k-t',0.1);
  POP('#k-b',{r324}); SLAM('#k-kw',{r325},{s:1.8});
  IN('#k-f',{r329},{x:-50,y:0}); IN('#k-l',{r337},{y:10});
""", sfx=[(324, "pop", .35), (325, "stamp", .4), (329, "swish", .3), (337, "ding", .3)])

# ------------------------------------------------------------------ timing
import re
for k, sc in enumerate(SCENES):
    sc["start"] = max(0.0, round(T(sc["i0"]) - 0.12, 3)) if k else 0.0
for k, sc in enumerate(SCENES):
    sc["end"] = SCENES[k + 1]["start"] if k + 1 < len(SCENES) else D
    sc["dur"] = round(sc["end"] - sc["start"], 3)

def fill(js, start):
    return re.sub(r"\{r(\d+)\}", lambda m: f"{max(0.0, T(int(m.group(1))) - start):.3f}", js)

def css(sid, extra=""):
    return (BASE_CSS + extra).replace("#ROOT", f"#{sid}")

for sc in SCENES:
    sid = sc["sid"]
    js = fill(sc["js"], sc["start"])
    js += f"\n  OUT('#{sid} .sc',{sc['dur'] - 0.22:.3f});\n"
    doc = f"""<template>
  <style>{css(sid, sc['css'])}</style>
  <div id="{sid}" data-composition-id="{sid}" data-width="{W_}" data-height="{H_}">
  <div class="sc">{sc['body']}</div>
  </div>
  <script>
{JS_HELPERS}
{js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    open(os.path.join(PROJ, "compositions", f"{sid}.html"), "w").write(doc)
    SFX.append((sc["start"] + 0.0, "whoosh", 0.18))
    for i, f, v in sc["sfx"]:
        SFX.append((T(i), f, v))

# ------------------------------------------------------------------ captions
KEY = set("""wasiat hibah faraid waris waris-waris pusaka meninggal hidup bersyarat persetujuan sesiapa maksimum satu per tiga
hutang tanggungan tiada had ramai tertakluk dikeluarkan sah sempurna isteri rumah magik rukun syarat pemilikan penyerahan
dipertikaikan wasi pentadbir melengkapi aset lindungi checklist komen follow part 2 empat berbeza anak semestinya
berkuat kuasa siapa banyak bukan pilih penting""".split())
def clean(w): return re.sub(r"[^\w\-]", "", w.lower())

groups, cur = [], []
for k, w in enumerate(words):
    cur.append(w)
    nxt = words[k + 1] if k + 1 < len(words) else None
    txt = " ".join(x["text"] for x in cur)
    brk = (nxt is None or len(cur) >= 3 or len(txt) >= 14 or w["text"][-1] in ",.?!"
           or (nxt and nxt["start"] - w["end"] > 0.25) or (nxt and len(txt) + len(nxt["text"]) > 17))
    if brk:
        groups.append(cur); cur = []
cap_html = []
for gi, g in enumerate(groups):
    a = max(0.0, g[0]["start"] - 0.05)
    b = groups[gi + 1][0]["start"] - 0.05 if gi + 1 < len(groups) else D
    b = min(b, g[-1]["end"] + 0.6)
    spans = []
    for wi, w in enumerate(g):
        t = re.sub(r"[,.]$", "", w["text"])
        cls = "w k" if clean(t) in KEY else "w"
        spans.append(f'<span class="{cls}" data-t="{w["start"]:.3f}">{html.escape(t)}</span>')
    cap_html.append(f'      <div class="grp" data-a="{a:.3f}" data-b="{b:.3f}"><span class="pb">{" ".join(spans)}</span></div>')

captions = """<template>
  <style>
    #captions{position:absolute;inset:0;pointer-events:none}
    #captions .grp{position:absolute;left:120px;width:660px;top:846px;text-align:center;opacity:0;visibility:hidden;white-space:nowrap}
    #captions .pb{display:inline-block;background:#F7D728;border:4px solid #111;box-shadow:7px 7px 0 #111;padding:6px 22px 10px;
      font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:44px;line-height:1.15;color:#111}
    #captions .w{display:inline-block}
    #captions .w.k{background:#111;color:#F7D728;padding:0 10px;margin:0 2px}
  </style>
  <div id="captions" data-composition-id="captions" data-width="1080" data-height="1920">
""" + "\n".join(cap_html) + """
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    document.querySelectorAll('#captions .grp').forEach((g) => {
      const a = +g.dataset.a, b = +g.dataset.b;
      tl.set(g, { visibility: 'visible' }, a);
      tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: 0.06, immediateRender: false }, a);
      tl.fromTo(g.querySelector('.pb'), { y: 14, scale: 0.92 }, { y: 0, scale: 1, duration: 0.18, ease: 'back.out(2.2)', immediateRender: false }, a);
      tl.to(g, { opacity: 0, duration: 0.06 }, b - 0.06);
      tl.set(g, { opacity: 0, visibility: 'hidden' }, b);
    });
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
open(os.path.join(PROJ, "compositions", "captions.html"), "w").write(captions)

# ------------------------------------------------------------------ camera (punch-ins alternate per cut)
cam = []
for k, p in enumerate(pieces):
    s0 = 1.0 if k % 2 == 0 else 1.13
    s1 = s0 + 0.025
    def xy(s):
        x = min(0.0, max(1080 - 1080 * s, 540 - 478 * s))
        y = min(0.0, max(960 - 1920 * s, 385 - 945 * s))
        return round(x, 1), round(y, 1)
    x0, y0 = xy(s0); x1, y1 = xy(s1)
    cam.append([p["out0"], p["od"], x0, y0, s0, x1, y1, round(s1, 4)])

grade = html.escape(json.dumps(json.load(open(os.path.join(HERE, "grade.json"))), separators=(",", ":")), quote=True)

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
    <link href="https://fonts.googleapis.com/css2?family=Anton&family=Space+Mono:wght@400;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #FBFAF6; }}
      #root {{ width: 100%; height: 100%; position: relative; overflow: hidden; font-family: 'Plus Jakarta Sans', sans-serif; }}
      #paper {{ position: absolute; left: 0; top: 0; width: 1080px; height: 960px; z-index: 0; background-color: #FBFAF6;
        background-image: radial-gradient(circle, #1a1a1a 2px, transparent 2.4px); background-size: 40px 40px; background-position: 10px 10px; }}
      #stage {{ position: absolute; left: 0; top: 960px; width: 1080px; height: 960px; z-index: 1; overflow: hidden; background: #222; }}
      #cam {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 0 0; }}
      #aroll {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      #seam {{ position: absolute; left: 0; top: 954px; width: 1080px; height: 12px; z-index: 3; background: #111; }}
      #seam i {{ position: absolute; left: 0; top: 3px; height: 6px; width: 1080px; background: #F7D728; transform-origin: 0 50%; }}
      .scene {{ z-index: 5; }}
      #captions {{ z-index: 6; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
      <div id="paper" data-layout-ignore></div>
      <div id="stage" data-layout-ignore><div id="cam">
        <video id="aroll" data-color-grading="{grade}" class="clip" src="assets/aroll.mp4" data-start="0" data-duration="{D}" data-track-index="0" muted playsinline></video>
      </div></div>
      <div id="seam" data-layout-ignore><i id="seam-p"></i></div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{D}" data-volume="1" data-track-index="1"></audio>
{scene_divs}
      <div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{D}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
      <hf-audio-group id="sfx"></hf-audio-group>
{sfx_tags}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      const CAM = {json.dumps(cam)};
      CAM.forEach(([t, d, x0, y0, s0, x1, y1, s1]) => {{
        tl.set('#cam', {{ x: x0, y: y0, scale: s0 }}, t);
        tl.to('#cam', {{ x: x1, y: y1, scale: s1, duration: d, ease: 'none' }}, t);
      }});
      // progress line along the seam
      tl.fromTo('#seam-p', {{ scaleX: 0 }}, {{ scaleX: 1, duration: {D}, ease: 'none' }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(PROJ, "index.html"), "w").write(index)
json.dump({"id": "hibah-reel", "name": "hibah-reel"}, open(os.path.join(PROJ, "meta.json"), "w"), indent=2)
print(f"{len(SCENES)} scenes, {len(groups)} caption groups, {len(SFX)} sfx, D={D}")
for sc in SCENES:
    print(f"  {sc['sid']:8s} {sc['start']:7.2f} → {sc['end']:7.2f}")
