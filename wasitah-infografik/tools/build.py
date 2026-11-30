"""Build index.html from tools/index.src.html: inline icons, place SFX, set the duration.

Tokens in the source:
  [[ico NAME SIZE COLOR WIDTH]]  -> inline stroke SVG icon
  [[DUR]] [[S10DUR]]             -> durations
  [[SFX]]                        -> <audio> tags for the sound effects below
Run from anywhere: python3 tools/build.py
"""
import json
import re
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# scene start times; the last scene runs to DUR
SCENES = {"s1": 0.0, "s2": 6.2, "s3": 16.5, "s4": 23.5, "s5": 31.0, "s6": 34.0,
          "s7": 60.4, "s8": 65.9, "s9": 72.9, "s10": 82.9}
DUR = 91.5
BEN = [0.0, 4.2, 8.4, 13.4, 17.6, 22.0]  # benefit start times inside s6

P = {
    "car": '<path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/>',
    "home": '<path d="M3 10l9-7 9 7v10a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    "bank": '<path d="M3 22h18"/><path d="M6 18v-7"/><path d="M10 18v-7"/><path d="M14 18v-7"/><path d="M18 18v-7"/><path d="M12 2l8 5H4z"/>',
    "coins": '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="M16.71 13.88l.7.71-2.82 2.82"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z"/><path d="M14 2v5h5"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
    "scale": '<path d="M16 16l3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1z"/><path d="M2 16l3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    "check": '<path d="M20 6L9 17l-5-5"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>',
    "snow": '<path d="M2 12h20"/><path d="M12 2v20"/><path d="M20 16l-4-4 4-4"/><path d="M4 8l4 4-4 4"/><path d="M16 4l-4 4-4-4"/><path d="M8 20l4-4 4 4"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4"/><path d="M8 2v4"/><path d="M3 10h18"/>',
    "cash": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/>',
    "help": '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
    "board": '<rect x="2" y="3" width="20" height="13" rx="2"/><path d="M12 16v4"/><path d="M8 21h8"/><path d="M6 8h6"/><path d="M6 11h9"/>',
    "heart": '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>',
    "vault": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="12" cy="12" r="4.5"/><path d="M12 7.5v1.5M12 15v1.5M7.5 12H9M15 12h1.5"/><path d="M6 21v1M18 21v1"/>',
    "usercheck": '<path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><path d="M17 11l2 2 4-4"/>',
    "scroll": '<path d="M8 21h12a2 2 0 0 0 2-2v-2H10v2a2 2 0 1 1-4 0V5a2 2 0 1 0-4 0v3h4"/><path d="M19 17V5a2 2 0 0 0-2-2H4"/><path d="M15 8h-5"/><path d="M15 12h-5"/>',
    "down": '<path d="M12 5v14"/><path d="M19 12l-7 7-7-7"/>',
    "bookmark": '<path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>',
    "plus": '<path d="M12 5v14"/><path d="M5 12h14"/>',
}

# (scene, seconds into scene, sound, volume)
SFX = [
    ("s1", 0.02, "impact", 0.40), ("s1", 0.5, "whoosh", 0.26), ("s1", 0.55, "stamp", 0.36),
    ("s1", 2.15, "swish", 0.24), ("s1", 2.4, "pop", 0.30), ("s1", 2.95, "stamp", 0.34),
    ("s1", 3.8, "pop", 0.24), ("s1", 3.98, "pop", 0.24), ("s1", 4.16, "pop", 0.24), ("s1", 4.34, "pop", 0.24),
    ("s2", 0.0, "whoosh", 0.26), ("s2", 0.1, "pop", 0.26),
    ("s2", 1.4, "swish", 0.24), ("s2", 2.8, "swish", 0.24), ("s2", 4.2, "swish", 0.24), ("s2", 6.0, "ding", 0.20),
    ("s3", -0.6, "riser", 0.26), ("s3", 0.85, "impact", 0.40), ("s3", 1.12, "ding", 0.22),
    ("s3", 3.8, "tick", 0.24), ("s3", 5.4, "pop", 0.28),
    ("s4", 0.0, "whoosh", 0.26), ("s4", 0.1, "pop", 0.26), ("s4", 2.1, "swish", 0.22), ("s4", 3.1, "swish", 0.18),
    ("s4", 3.6, "swish", 0.22), ("s4", 5.1, "ding", 0.24),
    ("s5", 0.0, "whoosh", 0.26), ("s5", 0.15, "tick", 0.26), ("s5", 0.32, "tick", 0.26), ("s5", 0.5, "tick", 0.26),
    ("s5", 0.68, "tick", 0.26), ("s5", 0.86, "tick", 0.26), ("s5", 1.0, "stamp", 0.34),
    ("s6", 0.0, "whoosh", 0.26),
] + [("s6", r, "swish", 0.22) for r in BEN[1:]] + [
    ("s6", BEN[4] + 0.75, "stamp", 0.40), ("s6", BEN[5] + 0.75, "stamp", 0.40),
    ("s7", -0.4, "whoosh", 0.24),
] + [("s7", 0.7 + 0.22 * k, "pop", 0.26) for k in range(6)] + [
    ("s7", 2.3, "ding", 0.20),
    ("s8", 0.0, "whoosh", 0.26), ("s8", 0.1, "pop", 0.26), ("s8", 1.5, "swish", 0.22), ("s8", 2.05, "pop", 0.28),
    ("s8", 2.25, "swish", 0.22), ("s8", 3.9, "lock", 0.34),
    ("s9", 0.0, "whoosh", 0.26), ("s9", 0.1, "pop", 0.26), ("s9", 1.65, "cash", 0.34), ("s9", 2.1, "pop", 0.26),
    ("s9", 5.4, "ding", 0.22), ("s9", 6.7, "ding", 0.22),
    ("s10", 0.0, "whoosh", 0.24), ("s10", 2.85, "swish", 0.22), ("s10", 3.8, "impact", 0.30), ("s10", 3.9, "ding", 0.22),
    ("s10", 5.0, "pop", 0.28), ("s10", 5.25, "pop", 0.28),
]


def icon(m):
    name, size, color, width = m.group(1).split()
    return (f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{P[name]}</svg>')


def wav_len(name):
    with wave.open(str(ROOT / "assets" / "sfx" / f"{name}.wav")) as w:
        return w.getnframes() / w.getframerate()


def main():
    src = (ROOT / "tools" / "index.src.html").read_text()
    out = re.sub(r"\[\[ico ([^\]]+)\]\]", icon, src)
    lines = []
    lanes = []  # end time per track lane, to keep overlapping clips on separate lanes
    for i, (t, name, vol) in enumerate(sorted((round(SCENES[sc] + r, 3), n, v) for sc, r, n, v in SFX)):
        d = round(min(wav_len(name), DUR - t), 3)
        lane = next((k for k, end in enumerate(lanes) if end <= t), None)
        if lane is None:
            lanes.append(0)
            lane = len(lanes) - 1
        lanes[lane] = t + d
        lines.append(f'      <audio id="sfx{i:02d}" class="clip" src="assets/sfx/{name}.wav" data-start="{t}" '
                     f'data-duration="{d}" data-volume="{vol}" data-audio-group="sfx" data-track-index="{3 + lane}"></audio>')
    out = out.replace("[[SFX]]", "\n".join(lines))
    names = list(SCENES)
    for k, name in enumerate(names):
        end = SCENES[names[k + 1]] if k + 1 < len(names) else DUR
        out = out.replace(f"[[CLIP {name}]]", f'data-start="{SCENES[name]:g}" data-duration="{round(end - SCENES[name], 3):g}"')
    out = out.replace("[[SCENES]]", json.dumps(SCENES)).replace("[[BEN]]", json.dumps(BEN)).replace("[[DUR]]", f"{DUR:g}")
    assert "[[" not in out, re.findall(r"\[\[[^\]]*\]\]", out)[:5]
    (ROOT / "index.html").write_text(out)
    print("index.html written,", len(SFX), "sfx,", len(lanes), "sfx lanes")


if __name__ == "__main__":
    main()
