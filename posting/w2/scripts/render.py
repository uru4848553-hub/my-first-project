import sys, os, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec import SPEC
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(D)
FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
W, H = 1080, 1920
NAVY = (11, 31, 68); NAVY2 = (20, 48, 100)
OR = (255, 140, 30); WHITE = (255, 255, 255); GRAY = (170, 180, 200); RED = (235, 60, 60)
GAP = 0.15; TAIL = 0.5
# ポーズ：シーンごとに静止ポーズを切り替える（ループ動画をやめ、繰り返し感をなくす）
POSES = {k: f"{SP}/build/poses/{k}.png" for k in ("point", "present", "think")}
RING = ["point", "present", "think"]  # 隣り合うシーンは必ず別ポーズ・3種を循環
OFFSET = {"n1":0,"n2":1,"n3":2,"n4":0,"n5":1,"n6":2,"n7":1}  # 動画ごとに開始ポーズをずらす

def f(sz): return ImageFont.truetype(FONT, sz)

def tw(d, s, ft): return d.textlength(s, font=ft)

def fit(d, s, maxw, sz):
    while sz > 30 and tw(d, s, f(sz)) > maxw: sz -= 4
    return f(sz)

def text(d, xy, s, ft, fill=WHITE, anchor="mm", stroke=8):
    d.text(xy, s, font=ft, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))

def mtext(d, cx, cy, s, sz, fill=WHITE, maxw=900, lh=1.15):
    lines = s.split("\n")
    ft = min((fit(d, l, maxw, sz) for l in lines), key=lambda x: x.size)
    tot = len(lines) * ft.size * lh
    y = cy - tot / 2 + ft.size * lh / 2
    for l in lines:
        text(d, (cx, y), l, ft, fill); y += ft.size * lh

def wrap(d, s, ft, maxw):
    import re
    toks = re.findall(r"[0-9][0-9.,%]*(?:万円|万人|万|億人|億|円|件|人|年度|年|か国|代|割|パーセント)?|[A-Za-z.]+|.", s)
    out, cur = [], ""
    for t in toks:
        if t == "\n": out.append(cur); cur = ""; continue
        if tw(d, cur + t, ft) > maxw and cur:
            if t in "、。？！）」": cur += t; out.append(cur); cur = ""; continue
            out.append(cur); cur = t
        else: cur += t
    if cur: out.append(cur)
    return out

def base():
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(H):  # 縦グラデーション
        t = y / H
        c = tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return im, d

def subtitle(d, s):
    ft = f(58); lh = 74
    lines = wrap(d, s, ft, 500)
    top = 1300; h = len(lines) * lh + 50
    d.rounded_rectangle([30, top, 610, top + h], radius=34, fill=WHITE, outline=OR, width=6)
    d.polygon([(600, top + 40), (680, top + 10), (606, top + 95)], fill=WHITE)
    y = top + 25 + lh / 2
    for l in lines:
        d.text((60, y), l, font=ft, fill=NAVY, anchor="lm"); y += lh

def source(d, s):
    ft = f(30)
    lines = s.split("\n")
    y = 1845 - len(lines) * 38
    for l in lines:
        d.text((70, y), l, font=ft, fill=GRAY); y += 38

# ---------- 図 ----------
def g_bars2(d, a, b, top=430, bot=1020):
    mx = max(a[1], b[1])
    for i, (lab, v, vs) in enumerate([a, b]):
        x = 290 + i * 500; h = int((bot - top - 120) * v / mx)
        col = GRAY if i == 0 else OR
        d.rectangle([x - 130, bot - h, x + 130, bot], fill=col)
        text(d, (x, bot - h - 55), vs, f(78), col if i else WHITE)
        text(d, (x, bot + 45), lab, f(52))

def g_people(d, n, k, top=440, bot=1010):
    if n == 100:  # 10×10の四角。5個だけオレンジ
        c = 54; g = 6; x0 = 540 - (10 * c + 9 * g) / 2; y0 = top + 10
        for i in range(100):
            x = x0 + (i % 10) * (c + g); y = y0 + (i // 10) * (c + g)
            d.rounded_rectangle([x, y, x + c, y + c], radius=10, fill=OR if i < k else (70, 90, 135))
        return
    r = 44; cw = 100
    for i in range(n):
        cx = 540 + (i - (n - 1) / 2) * cw; cy = 700
        col = OR if i < k else (90, 105, 140)
        d.ellipse([cx - r * 0.55, cy - r * 1.6, cx + r * 0.55, cy - r * 0.5], fill=col)
        d.rounded_rectangle([cx - r * 0.9, cy - r * 0.35, cx + r * 0.9, cy + r * 1.3], radius=int(r * 0.5), fill=col)
    text(d, (540, 900), f"10人中{k}人", f(80), OR)

def g_stamp(d, big, stamp):
    text(d, (540, 720), big, f(300), WHITE, stroke=10)
    ft = f(120)
    st = Image.new("RGBA", (520, 220), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([10, 10, 510, 210], radius=24, outline=RED, width=14)
    sd.text((260, 112), stamp + "年", font=ft, fill=RED, anchor="mm")
    st = st.rotate(14, expand=True)
    return st, (600, 780)

def g_cross(d):
    text(d, (540, 720), "申告不要", f(220), WHITE, stroke=10)
    d.line([(560, 600), (900, 860)], fill=RED, width=34)
    d.line([(900, 600), (560, 860)], fill=RED, width=34)
    text(d, (290, 920), "所得税 ○", f(64), WHITE)
    text(d, (760, 920), "住民税 ×", f(64), RED)

def hook(d, a):
    mtext(d, 540, 200, a["l1"], 104, WHITE, 900)
    mtext(d, 540, 340, a["l2"], 124, OR, 900)
    k = a["kind"]; extra = None
    if k == "bars2": g_bars2(d, a["a"], a["b"])
    elif k == "people": g_people(d, a["n"], a["k"])
    elif k == "stamp": extra = g_stamp(d, a["big"], a["stamp"])
    elif k == "cross": g_cross(d)
    return extra

def bars(d, a):
    mtext(d, 540, 200, a["title"], 72, WHITE, 900)
    rows = a["rows"]; unit = a["unit"]; mx = max(v for _, v in rows)
    reveal = a.get("reveal", len(rows)); hl = a.get("hl")
    if a.get("vertical"):
        n = len(rows); top, bot = 380, 980; bw = 120; step = 980 / n
        for i, (lab, v) in enumerate(rows):
            x = 50 + step * (i + 0.5); h = int((bot - top - 60) * v / mx)
            col = OR if i == n - 1 else (120, 140, 185)
            d.rectangle([x - bw / 2, bot - h, x + bw / 2, bot], fill=col)
            text(d, (x, bot - h - 34), f"{v:,}", f(40), WHITE, stroke=5)
            text(d, (x, bot + 34), lab, f(40), WHITE, stroke=5)
        text(d, (900, 330), "（件）", f(36), GRAY, stroke=0)
        return
    top = 330; rh = min(160, 640 / len(rows))
    for i, (lab, v) in enumerate(rows):
        if i >= reveal: break
        y = top + i * rh + rh / 2
        col = OR if (hl == lab or (hl is None and i == 0)) else (120, 140, 185)
        if a.get("twist"): col = OR if i < 2 else (120, 140, 185)
        text(d, (60, y - 30), lab, f(52), WHITE, anchor="lm", stroke=6)
        w = int(700 * v / mx)
        d.rectangle([60, y + 5, 60 + w, y + 55], fill=col)
        text(d, (1020, y - 30), f"{v}{unit}", f(60), col, anchor="rm", stroke=6)
    if a.get("note"): text(d, (540, 960), a["note"], f(64), OR)

def flow(d, a):
    mtext(d, 540, 200, a["title"], 72)
    n = len(a["steps"])
    for i, s in enumerate(a["steps"]):
        y = 370 + i * 230
        col = OR if i == n - 1 else (60, 90, 150)
        d.rounded_rectangle([220, y, 860, y + 150], radius=30, fill=col)
        text(d, (540, y + 75), s, f(72), WHITE, stroke=6)
        if i < n - 1: d.polygon([(500, y + 165), (580, y + 165), (540, y + 215)], fill=WHITE)

def big(d, a):
    if a.get("top"): mtext(d, 540, 260, a["top"], 76)
    mtext(d, 540, 640, a["big"], 190, OR, 900)
    if a.get("sub"): mtext(d, 540, 960, a["sub"], 54, WHITE, 900)

def vs(d, a):
    mtext(d, 540, 220, a["title"], 72)
    for i, (lab, val) in enumerate([a["a"], a["b"]]):
        x = 280 + i * 520; col = WHITE if i == 0 else OR
        d.rounded_rectangle([x - 240, 380, x + 240, 960], radius=36, outline=col, width=8)
        mtext(d, x, 520, lab, 70, col, 440)
        mtext(d, x, 760, val, 96, col, 440)
    text(d, (540, 670), "vs", f(70), WHITE)

def twist(d, a):
    text(d, (540, 240), "実は", f(130), OR, stroke=10)
    mtext(d, 540, 640, a["big"], 160, WHITE, 900)
    if a.get("sub"): mtext(d, 540, 960, a["sub"], 54, GRAY, 900)

CARD = dict(hook=hook, bars=bars, flow=flow, big=big, vs=vs, twist=twist)

def card(path, kind, args, sub, src):
    im, d = base()
    extra = CARD[kind](d, args)
    if extra:
        st, (x, y) = extra
        im.paste(st, (x, y), st); d = ImageDraw.Draw(im)
    subtitle(d, sub); source(d, src)
    im.save(path)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())

def build(v):
    sp = SPEC[v]; out = os.path.join(D, v); os.makedirs(out, exist_ok=True)
    scenes = sp["scenes"]; hook_args = scenes[0][2]
    durs = []
    for i, (nar, kind, args) in enumerate(scenes):
        a = args if args is not None else hook_args
        card(f"{out}/c{i}.png", kind, a, nar, sp["src"])
        dd = dur(f"{D}/aud/{v}_{i}.wav") + (GAP if i < len(scenes) - 1 else TAIL)
        durs.append(dd)
    T = sum(durs)
    ins = []; fl = []
    for i, dd in enumerate(durs):
        ins += ["-loop", "1", "-t", f"{dd:.3f}", "-i", f"{out}/c{i}.png"]
        if i == 0:  # 1秒目：最初から全部見えている。0.25秒で軽く寄って止まる
            z = f"(1.06-0.06*min(t/0.25\\,1)+0.015*t/{dd:.3f})"
        else:
            z = f"(1+0.025*t/{dd:.3f})"
        fl.append(f"[{i}:v]scale=w='trunc(1080*{z}/2)*2':h='trunc(1920*{z}/2)*2':eval=frame,crop=1080:1920,setsar=1,fps=30,format=yuv420p[s{i}]")
    n = len(durs)
    # シーンごとに静止ポーズ（3種を循環、動画ごとに開始をずらす）
    off = OFFSET.get(v, 0)
    seq = [RING[(i + off) % len(RING)] for i in range(n)]
    for i, dd in enumerate(durs):
        ins += ["-loop", "1", "-t", f"{dd:.3f}", "-i", POSES[seq[i]]]
    for i in range(n):
        hidx = n + i
        fl.append(f"[{hidx}:v]scale=-1:820,format=rgba[h{i}]")
        fl.append(f"[s{i}][h{i}]overlay=x=610:y=1130,format=yuv420p[sv{i}]")
    fl.append("".join(f"[sv{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vo]")
    ai = 2 * n
    for i in range(n):
        ins += ["-i", f"{D}/aud/{v}_{i}.wav"]
    fl.append("".join(f"[{ai + i}:a]apad=pad_dur={GAP if i < n - 1 else TAIL}[a{i}]" + ";" for i in range(n)).rstrip(";"))
    fl.append("".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[ao]")
    cmd = ["ffmpeg", "-loglevel", "error", "-y"] + ins + ["-filter_complex", ";".join(fl), "-map", "[vo]", "-map", "[ao]",
           "-t", f"{T:.3f}", "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{out}/out.mp4"]
    subprocess.run(cmd, check=True)
    print(v, f"{T:.1f}s")

if __name__ == "__main__":
    HIRO_OVERRIDE = os.environ.get("HIRO") or None
    for v in sys.argv[1:]:
        build(v)
