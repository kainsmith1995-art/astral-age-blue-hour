"""Build the original Astral Age pilot and its judge sheet using ffmpeg."""
import math, os, shutil, subprocess, tempfile

W, H = 1080, 1920
PALETTE = [("#09052b", "#321477", "#ff4fb3"), ("#071c3d", "#075b91", "#6fffe9"),
           ("#16052e", "#7b1fa2", "#ffd166"), ("#031b2e", "#006d77", "#a7fff0"),
           ("#200631", "#5e1769", "#ff80bf"), ("#041a3b", "#153f9c", "#77e7ff"),
           ("#19052b", "#4d167e", "#ffcc66"), ("#070625", "#24206e", "#fe6db2")]
TITLES = ["THE ASTRAL GATE", "A SIGNAL IN THE NEBULA", "MEET LYRA OF THE BLUE HOUR",
          "THE SIGIL WAKES", "THREE MOONS, ONE PROMISE", "CROSSING THE CHROME SEA",
          "THE STARS REMEMBER", "BEGIN THE NEXT AGE"]

def svg(i, path):
    a, b, glow = PALETTE[i]
    stars = []
    for n in range(44):
        x = (n * 233 + i * 71) % W
        y = (n * 137 + i * 193) % H
        r = 2 + ((n * 7 + i) % 5)
        stars.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{0.25 + (n%4)*.12}"/>')
    cx, cy = 540 + (i % 3 - 1) * 70, 1020
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{210+k*72}" fill="none" stroke="{glow}" stroke-width="{4 if k==0 else 2}" opacity="{.75-k*.12}"/>' for k in range(4))
    rays = "".join(f'<path d="M {cx} {cy} L {cx + math.cos(k*math.pi/6)*520:.1f} {cy + math.sin(k*math.pi/6)*520:.1f}" stroke="{glow}" stroke-width="3" opacity=".25"/>' for k in range(12))
    # A deliberately abstract, original hooded traveller silhouette.
    hood = f'<path d="M 430 1420 Q 440 1110 540 1040 Q 640 1110 650 1420 L 610 1600 L 470 1600 Z" fill="#080817" stroke="{glow}" stroke-width="8"/><path d="M 458 1130 Q 540 1010 622 1130 L 600 1280 Q 540 1350 480 1280 Z" fill="#111536" stroke="{glow}" stroke-width="6"/><ellipse cx="540" cy="1215" rx="35" ry="55" fill="#ffdfb5" opacity=".9"/><circle cx="528" cy="1208" r="5" fill="{glow}"/><circle cx="552" cy="1208" r="5" fill="{glow}"/>'
    crystal = f'<path d="M 820 670 L 900 840 L 840 1000 L 770 830 Z" fill="{glow}" opacity=".8" stroke="#fff" stroke-width="5"/><path d="M 820 670 L 840 1000 M 820 670 L 770 830 M 900 840 L 770 830" stroke="#fff" opacity=".7" stroke-width="3"/>'
    text = TITLES[i]
    subtitle = ["A PILOT FOR THE NEW AGE", "THE SKY HAS OPENED", "SHE CARRIES A LIVING STAR", "POWER HAS A MEMORY", "FOLLOW THE LIGHT", "NO MAP. NO MASTER.", "ANSWER THE CALL", "THE JOURNEY IS YOURS"][i]
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" viewBox="0 0 {W} {H}"><defs>
      <linearGradient id="bg" x2="1" y2="1"><stop stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="#050318"/></linearGradient>
      <radialGradient id="halo"><stop stop-color="{glow}" stop-opacity=".65"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>
      <filter id="soft"><feGaussianBlur stdDeviation="22"/></filter></defs>
      <rect width="1080" height="1920" fill="url(#bg)"/><ellipse cx="540" cy="950" rx="480" ry="650" fill="url(#halo)" filter="url(#soft)"/>
      {''.join(stars)}<ellipse cx="{cx}" cy="{cy}" rx="390" ry="430" fill="none" stroke="{glow}" stroke-width="20" opacity=".18"/>{rays}{rings}{crystal}{hood}
      <path d="M 150 260 H 930" stroke="{glow}" stroke-width="3" opacity=".65"/><text x="540" y="205" text-anchor="middle" fill="#fff" font-family="sans-serif" font-size="30" letter-spacing="12">ASTRAL AGE</text>
      <text x="540" y="1740" text-anchor="middle" fill="#fff" font-family="sans-serif" font-size="52" font-weight="bold" letter-spacing="5">{text}</text><text x="540" y="1800" text-anchor="middle" fill="{glow}" font-family="sans-serif" font-size="25" letter-spacing="7">{subtitle}</text>
      <path d="M 150 1840 H 930" stroke="{glow}" stroke-width="3" opacity=".65"/></svg>'''
    open(path, "w", encoding="utf-8").write(content)

def run(*args): subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main():
    root = os.path.dirname(os.path.abspath(__file__))
    with tempfile.TemporaryDirectory(prefix="astral-age-") as d:
        clips=[]
        for i in range(8):
            s=os.path.join(d, f"scene{i}.svg"); c=os.path.join(d, f"clip{i}.mp4"); svg(i,s)
            run("ffmpeg","-y","-v","error","-loop","1","-i",s,"-f","lavfi","-i",f"sine=frequency={220+i*37}:duration=4.5","-t","4.5","-vf","format=yuv420p","-r","24","-c:v","libx264","-preset","ultrafast","-crf","30","-c:a","aac","-shortest",c)
            clips.append(c)
        manifest=os.path.join(d,"list.txt")
        open(manifest,"w").write("".join(f"file '{c}'\n" for c in clips))
        run("ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",manifest,"-c","copy",os.path.join(root,"video.mp4"))
    print(os.path.join(root,"video.mp4"))

if __name__ == "__main__": main()
