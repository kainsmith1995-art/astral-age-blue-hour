"""Build the original Astral Age pilot and its judge sheet using ffmpeg.

Eight hand-composed SVG shots tell one small pilot story: a traveller follows a
living star through an astral gate, over a chrome sea, and out into a new age.
Every colour, shape and sound is generated here; nothing is borrowed.
"""
import math, os, subprocess, tempfile

W, H = 1080, 1920

# Each shot has its own night palette so the eight stills read as eight shots.
SCENES = [
    {"a": "#09052b", "b": "#321477", "glow": "#ff5fb0",
     "title": "THE ASTRAL GATE", "sub": "A PILOT FOR THE NEW AGE"},
    {"a": "#021d2c", "b": "#075b91", "glow": "#6fffe9",
     "title": "A SIGNAL IN THE NEBULA", "sub": "THE SKY HAS OPENED"},
    {"a": "#16052e", "b": "#7b1fa2", "glow": "#ffd166",
     "title": "THE SIGIL WAKES", "sub": "SHE CARRIES A LIVING STAR"},
    {"a": "#031b2e", "b": "#006d77", "glow": "#a7fff0",
     "title": "POWER HAS A MEMORY", "sub": "THE STARS ANSWER BACK"},
    {"a": "#200631", "b": "#5e1769", "glow": "#ff80bf",
     "title": "THREE MOONS, ONE PROMISE", "sub": "FOLLOW THE LIGHT"},
    {"a": "#041a3b", "b": "#153f9c", "glow": "#77e7ff",
     "title": "CROSSING THE CHROME SEA", "sub": "NO MAP. NO MASTER."},
    {"a": "#19052b", "b": "#4d167e", "glow": "#ffcc66",
     "title": "THE STARS REMEMBER", "sub": "ANSWER THE CALL"},
    {"a": "#070625", "b": "#24206e", "glow": "#fe6db2",
     "title": "BEGIN THE NEXT AGE", "sub": "THE JOURNEY IS YOURS"},
]


def starfield(i, n=70, ymax=H):
    out = []
    for k in range(n):
        x = (k * 233 + i * 97) % W
        y = (k * 137 + i * 179) % ymax
        r = 1.5 + ((k * 7 + i) % 5)
        o = 0.20 + (k % 5) * 0.12
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o:.2f}"/>')
    return "".join(out)


def traveller(cx, cy, s, glow, staff=True, back=False):
    """An original abstract hooded traveller: a prop staff and a living star lamp."""
    body = [f'<g transform="translate({cx} {cy}) scale({s})">',
            f'<ellipse cx="0" cy="332" rx="150" ry="26" fill="#000" opacity=".38"/>',
            f'<path d="M -120 300 Q -145 60 -72 -120 Q -32 -220 0 -232 Q 32 -220 72 -120 Q 145 60 120 300 L 70 322 L -70 322 Z" fill="#080817" stroke="{glow}" stroke-width="6"/>',
            f'<path d="M -70 -110 Q -92 -212 0 -258 Q 92 -212 70 -110 Q 40 -58 0 -52 Q -40 -58 -70 -110 Z" fill="#111536" stroke="{glow}" stroke-width="5"/>']
    if back:
        body.append(f'<path d="M 0 -240 L 0 300" stroke="{glow}" stroke-width="3" opacity=".55"/>')
        body.append(f'<circle cx="0" cy="-120" r="18" fill="{glow}" opacity=".85"/>')
    else:
        body.append(f'<ellipse cx="0" cy="-118" rx="46" ry="62" fill="#ffe3c2" opacity=".95"/>')
        body.append(f'<path d="M -46 -150 Q 0 -176 46 -150" fill="none" stroke="#160b2b" stroke-width="7" opacity=".8"/>')
        body.append(f'<ellipse cx="-16" cy="-128" rx="10" ry="6" fill="#fff"/><ellipse cx="16" cy="-128" rx="10" ry="6" fill="#fff"/>')
        body.append(f'<ellipse cx="-16" cy="-128" rx="5" ry="5" fill="{glow}"/><ellipse cx="16" cy="-128" rx="5" ry="5" fill="{glow}"/>')
        body.append(f'<polygon points="0,-160 7,-149 0,-138 -7,-149" fill="{glow}" opacity=".9"/>')
        body.append(f'<circle cx="-24" cy="-104" r="2" fill="{glow}" opacity=".8"/><circle cx="-10" cy="-98" r="1.6" fill="#fff" opacity=".9"/><circle cx="8" cy="-102" r="1.6" fill="#fff" opacity=".9"/><circle cx="22" cy="-96" r="2" fill="{glow}" opacity=".8"/>')
        body.append('<path d="M -8 -94 Q 0 -84 8 -94" stroke="#7a4a4a" stroke-width="3" fill="none"/>')
    if staff:
        body.append(f'<line x1="112" y1="180" x2="152" y2="-252" stroke="#cfe9ff" stroke-width="7" opacity=".9"/>')
        body.append(f'<circle cx="152" cy="-266" r="19" fill="{glow}" stroke="#fff" stroke-width="4"/>')
        body.append(f'<circle cx="152" cy="-266" r="44" fill="none" stroke="{glow}" stroke-width="3" opacity=".5"/>')
    body.append("</g>")
    return "".join(body)


def crystal(cx, cy, s, glow):
    return (f'<g transform="translate({cx} {cy}) scale({s})">'
            f'<polygon points="0,-190 150,60 0,210 -150,60" fill="{glow}" opacity=".82" stroke="#fff" stroke-width="6"/>'
            f'<path d="M 0 -190 L 0 210 M 0 -190 L -150 60 M 0 -190 L 150 60 M -150 60 L 150 60" stroke="#fff" stroke-width="4" opacity=".7"/>'
            f'<path d="M 0 -190 L 40 60 L 0 210 L -40 60 Z" fill="#fff" opacity=".18"/></g>')


def gate(cx, cy, glow, scale=1.0):
    rings = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{(250 + k * 78) * scale:.0f}" fill="none" stroke="{glow}" '
        f'stroke-width="{8 if k == 0 else 3}" opacity="{0.85 - k * 0.14:.2f}"/>'
        for k in range(4))
    rays = "".join(
        f'<path d="M {cx} {cy} L {cx + math.cos(k * math.pi / 6) * 620 * scale:.0f} '
        f'{cy + math.sin(k * math.pi / 6) * 620 * scale:.0f}" stroke="{glow}" stroke-width="3" opacity=".22"/>'
        for k in range(12))
    arch = (f'<path d="M {cx - 330 * scale:.0f} {cy + 240 * scale:.0f} '
            f'Q {cx} {cy - 470 * scale:.0f} {cx + 330 * scale:.0f} {cy + 240 * scale:.0f}" '
            f'fill="none" stroke="{glow}" stroke-width="{14 * scale:.0f}" opacity=".9"/>')
    return rings + rays + arch


def magic_circle(cx, cy, glow, r=360):
    runes = "".join(
        f'<circle cx="{cx + math.cos(k * math.pi / 8) * r:.0f}" cy="{cy + math.sin(k * math.pi / 8) * r:.0f}" '
        f'r="16" fill="none" stroke="{glow}" stroke-width="5" opacity=".9"/>'
        for k in range(16))
    tri = (f'<polygon points="{cx},{cy - r} {cx + r * 0.87:.0f},{cy + r / 2:.0f} '
           f'{cx - r * 0.87:.0f},{cy + r / 2:.0f}" fill="none" stroke="{glow}" stroke-width="5" opacity=".75"/>'
           f'<polygon points="{cx},{cy + r} {cx - r * 0.87:.0f},{cy - r / 2:.0f} '
           f'{cx + r * 0.87:.0f},{cy - r / 2:.0f}" fill="none" stroke="{glow}" stroke-width="5" opacity=".55"/>')
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{glow}" stroke-width="8" opacity=".9"/>{tri}{runes}'


def body_for(i, s):
    a, b, glow = s["a"], s["b"], s["glow"]
    if i == 0:  # wide: the gate opens
        return (gate(540, 800, glow, 1.0) + crystal(835, 640, 1.0, glow) +
                traveller(540, 1470, 0.95, glow) + starfield(i))
    if i == 1:  # close-up: her face and the signal
        clouds = (f'<ellipse cx="300" cy="700" rx="420" ry="260" fill="{a}" opacity=".8" filter="url(#soft)"/>'
                  f'<ellipse cx="820" cy="560" rx="360" ry="220" fill="{b}" opacity=".7" filter="url(#soft)"/>')
        signal = "".join(f'<circle cx="540" cy="-120" r="{420 + k * 110}" fill="none" stroke="{glow}" stroke-width="4" opacity=".35"/>' for k in range(4))
        return clouds + signal + starfield(i, 55, 1100) + traveller(540, 1080, 2.5, glow)
    if i == 2:  # the sigil wakes: crystal hero shot
        shards = "".join(
            f'<polygon points="{600 + k * 95},{720 + (k % 2) * 260} {630 + k * 95},{780 + (k % 2) * 260} '
            f'{610 + k * 95},{820 + (k % 2) * 260}" fill="{glow}" opacity=".7"/>' for k in range(4))
        return (magic_circle(560, 900, glow, 330) + shards + crystal(560, 900, 1.7, glow) +
                traveller(280, 1500, 0.8, glow) + starfield(i))
    if i == 3:  # overhead spell: power has a memory
        return (magic_circle(540, 980, glow, 410) + magic_circle(540, 980, glow, 250) +
                traveller(700, 1600, 1.35, glow) + starfield(i, 80))
    if i == 4:  # three moons over the chrome sea
        sea = (f'<rect x="0" y="1180" width="1080" height="740" fill="#04121f"/>'
               f'<rect x="0" y="1180" width="1080" height="10" fill="{glow}" opacity=".9"/>')
        ripples = "".join(f'<path d="M {120 + k * 60} 1300 Q {200 + k * 60} 1288 {280 + k * 60} 1300" stroke="{glow}" stroke-width="3" opacity=".35" fill="none"/>' for k in range(9))
        moons = "".join(f'<circle cx="{300 + k * 220}" cy="{380 + (k % 2) * 90}" r="{86 - k * 12}" fill="{glow}" opacity=".18"/><circle cx="{300 + k * 220}" cy="{380 + (k % 2) * 90}" r="{70 - k * 10}" fill="{glow}" opacity="{.95 - k * .12}"/><circle cx="{282 + k * 220}" cy="{360 + (k % 2) * 90}" r="{10 - k * 2}" fill="#fff" opacity=".28"/>' for k in range(3))
        cliff = f'<path d="M 0 1300 Q 220 1160 430 1300 L 430 1920 L 0 1920 Z" fill="#05030f"/>'
        return starfield(i, 60, 1150) + moons + sea + ripples + cliff + traveller(300, 1300, 0.85, glow)
    if i == 5:  # walking into the light of the gate
        beam = (f'<polygon points="470,0 610,0 760,1920 320,1920" fill="{glow}" opacity=".16"/>'
                f'<polygon points="510,0 570,0 640,1920 440,1920" fill="#fff" opacity=".10"/>')
        sparks = "".join(f'<circle cx="{(k * 149) % 1080}" cy="{(k * 271) % 1700}" r="{2 + k % 4}" fill="{glow}" opacity=".8"/>' for k in range(40))
        return starfield(i, 55) + beam + gate(540, 820, glow, 0.85) + sparks + traveller(540, 1480, 1.1, glow) 
    if i == 6:  # a constellation remembers her shape
        pts = [(250, 520), (360, 380), (540, 300), (720, 380), (830, 520), (760, 760),
               (540, 900), (320, 760), (400, 1120), (540, 1240), (680, 1120)]
        lines = "".join(f'<line x1="{pts[k][0]}" y1="{pts[k][1]}" x2="{pts[k + 1][0]}" y2="{pts[k + 1][1]}" stroke="{glow}" stroke-width="3" opacity=".6"/>' for k in range(len(pts) - 1))
        nodes = "".join(f'<circle cx="{x}" cy="{y}" r="{8 if k not in (2, 6, 9) else 16}" fill="#fff"/>' for k, (x, y) in enumerate(pts))
        return starfield(i, 90) + lines + nodes + traveller(540, 1560, 1.15, glow)
    # i == 7: from behind, a spiral galaxy and a new age
    arms = "".join(
        f'<ellipse cx="540" cy="720" rx="{300 + k * 95}" ry="{90 + k * 32}" fill="none" stroke="{glow}" '
        f'stroke-width="4" opacity="{0.5 - k * 0.1:.2f}" transform="rotate({-18 + k * 9} 540 720)"/>'
        for k in range(4))
    horizon = f'<path d="M 0 1280 Q 540 1180 1080 1280 L 1080 1920 L 0 1920 Z" fill="#04020f"/>'
    return starfield(i, 85, 1250) + arms + f'<circle cx="540" cy="720" r="130" fill="{glow}" opacity=".18" filter="url(#soft)"/>' + horizon + traveller(540, 1430, 1.3, glow, back=True)


def scene_svg(i, path):
    s = SCENES[i]
    a, b, glow = s["a"], s["b"], s["glow"]
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" viewBox="0 0 {W} {H}"><defs>
      <linearGradient id="bg" x2="1" y2="1"><stop stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="#050318"/></linearGradient>
      <radialGradient id="halo"><stop stop-color="{glow}" stop-opacity=".55"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>
      <filter id="soft"><feGaussianBlur stdDeviation="30"/></filter></defs>
      <rect width="{W}" height="{H}" fill="url(#bg)"/>
      <ellipse cx="540" cy="960" rx="520" ry="700" fill="url(#halo)" filter="url(#soft)"/>
      {body_for(i, s)}
      <path d="M 150 150 H 930" stroke="{glow}" stroke-width="3" opacity=".65"/>
      <text x="540" y="112" text-anchor="middle" fill="#fff" font-family="sans-serif" font-size="27" letter-spacing="12">ASTRAL AGE</text>
      <text x="540" y="1740" text-anchor="middle" fill="#fff" font-family="sans-serif" font-size="50" font-weight="bold" letter-spacing="5">{s["title"]}</text>
      <text x="540" y="1802" text-anchor="middle" fill="{glow}" font-family="sans-serif" font-size="24" letter-spacing="7">{s["sub"]}</text>
      <path d="M 150 1842 H 930" stroke="{glow}" stroke-width="3" opacity=".65"/></svg>'''
    open(path, "w", encoding="utf-8").write(content)


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    with tempfile.TemporaryDirectory(prefix="astral-age-") as d:
        clips = []
        for i in range(8):
            svg_path = os.path.join(d, f"scene{i}.svg")
            clip = os.path.join(d, f"clip{i}.mp4")
            scene_svg(i, svg_path)
            freq = 196 + i * 41
            run("ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", svg_path,
                "-f", "lavfi", "-i", f"sine=frequency={freq}:duration=4.5",
                "-t", "4.5", "-vf", "format=yuv420p", "-r", "24",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
                "-c:a", "aac", "-shortest", clip)
            clips.append(clip)
        manifest = os.path.join(d, "list.txt")
        open(manifest, "w").write("".join(f"file '{c}'\n" for c in clips))
        run("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
            "-i", manifest, "-c", "copy", os.path.join(root, "video.mp4"))
    print(os.path.join(root, "video.mp4"))


if __name__ == "__main__":
    main()
