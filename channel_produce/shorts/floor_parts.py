"""形式6のショート：模型の部屋を4つ積み重ねたビルを、カメラが1階から4階へのぼる（2026-12-27、No.35〜38・21〜23）。

新しい費用をかけずに、長尺で作った模型の写真（long/*/seedance_src/*.jpg）を部屋に使う。
- 1コマ目は毎回 Pillow で新しく描く（make_shorts_0102to0108.py の hook_XX）
- 声は1.12倍＋文の途中の長い間を0.28秒に詰める（録り直しなし）。文字は声の言葉に合わせて出す
- 最後は4つの部屋を並べたビルの全体に引いて、1〜4の数字でコメントを頼む

部品だけをここに置き、場面の定義は make_shorts_*.py に書く。
"""
import math
import re
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent / "long"))
sys.path.insert(0, str(HERE))
from core.script import parse_script  # noqa: E402
import photo_render as R  # noqa: E402
import sfx  # noqa: E402

W, H, FPS = 1080, 1920, 30
SR = 48000
RATE, MAX_GAP = 1.16, 0.24
LEAD, PAD, PAD_LAST = 0.05, 0.14, 0.38
WHITE, AMBER, CYAN, NAVY, INK = (255, 255, 255), (255, 184, 40), (128, 208, 255), (8, 16, 36), (28, 30, 40)
RED = (214, 48, 44)
F = R.font
SLAB = 70          # 階と階のあいだのコンクリートの厚み
HEAD = {"11C": .47, "12A": .45, "14B": .44, "11H": .44}          # 最後のビルで見せる顔の高さ（部屋の切り抜きの中の割合）
FACE = {}          # 縦長の部屋の、顔の位置（parts_0109.py が入れる）
MOVE = 0.32        # 上の階へのぼる時間


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ 声
def load_wav(path, rate=1.0):
    af = f"atempo={rate}," if rate != 1.0 else ""
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-af", f"{af}aresample={SR}", "-ac", "1",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def quiet_spans(x, thr_db=-38, min_d=0.10):
    """無音の区間 [(開始秒, 終了秒)]"""
    hop = SR // 100
    n = len(x) // hop
    rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    q = rms < 10 ** (thr_db / 20)
    out, s = [], None
    for i, v in enumerate(list(q) + [False]):
        if v and s is None:
            s = i
        elif not v and s is not None:
            if (i - s) / 100 >= min_d:
                out.append((s / 100, i / 100))
            s = None
    return out


def tighten(x, keep=MAX_GAP):
    """文の途中の長い間を keep 秒まで詰める（つなぎ目は無音の中なので音は切れない）"""
    parts, last = [], 0
    for a, b in quiet_spans(x):
        if b - a > keep:
            m0, m1 = int((a + keep / 2) * SR), int((b - keep / 2) * SR)
            parts.append(x[last:m0])
            last = m1
    parts.append(x[last:])
    return np.concatenate(parts)


def voice(path, rate=RATE):
    x = load_wav(path, rate)
    sp = quiet_spans(x, min_d=0.02)
    a = int(sp[0][1] * SR) if sp and sp[0][0] == 0 else 0
    b = int(sp[-1][0] * SR) if sp and sp[-1][1] >= len(x) / SR - 0.03 else len(x)
    return tighten(x[max(0, a - 1200):min(len(x), b + 2400)])


def phrase_times(x, text):
    """「、。？！」で区切った言葉ごとの (開始, 終了, 文字)。文の切れ目を長い無音に合わせ、読点は近い無音に寄せる"""
    total = len(x) / SR
    ph = [p for p in re.split(r"(?<=[、。？！])", text) if p.strip()]
    sil = [s for s in quiet_spans(x, min_d=0.07) if s[0] > 0.15 and s[1] < total - 0.1]
    w = [R.mora(p) for p in ph]
    pau = [1.8 if p[-1] in "。？！" else 1.0 for p in ph]
    pau[-1] = 0
    full = sum(w) + sum(pau)
    n = len(ph) - 1
    # DP：各切れ目に無音を1つ割り当てる（無音を使わない切れ目も許す）
    ideal, acc = [], 0
    for i in range(n):
        acc += w[i]
        ideal.append((acc + pau[i] / 2) / full * total)
        acc += pau[i]
    m = len(sil)
    INF = 1e9
    dp = np.full((n + 1, m + 1), INF)
    dp[0, :] = 0
    choice = {}
    for i in range(1, n + 1):
        end = ph[i - 1][-1] in "。？！"
        for j in range(m + 1):
            best, how = dp[i - 1, j] + (1.2 if end else 0.45), None
            if j > 0:
                a, b = sil[j - 1]
                c = dp[i - 1, j - 1] + abs((a + b) / 2 - ideal[i - 1]) * 1.0 - min(b - a, .28) * (2.0 if end else 1.0)
                if c < best:
                    best, how = c, j - 1
                if dp[i, j - 1] < best:
                    best, how = dp[i, j - 1], "left"
            dp[i, j] = best
            choice[i, j] = how
    marks = [None] * n
    i, j = n, m
    while i > 0:
        how = choice[i, j]
        if how == "left":
            j -= 1
            continue
        if how is not None:
            marks[i - 1] = sil[how]
            j -= 1
        i -= 1
    # 無音のない切れ目は、両隣の時刻から拍の数で割り振る
    out, k, t0 = [], 0, 0.0
    while k <= n:
        e = k
        while e < n and marks[e] is None:
            e += 1
        t1 = marks[e][0] if e < n else total
        ws = sum(w[k:e + 1])
        t = t0
        for q in range(k, e + 1):
            u = t + (t1 - t0) * w[q] / ws
            out.append((t, u, ph[q]))
            t = u
        t0 = marks[e][1] if e < n else total
        k = e + 1
    return out


def when(times, at):
    if at is None or isinstance(at, (int, float)):
        return at
    if isinstance(at, tuple):                      # (言葉, ずらす秒)：言葉の少し後に出す
        return R.when(times, at[0]) + at[1]
    return R.when(times, at)


# ------------------------------------------------------------------ 絵の部品
def layer(w=W, h=H):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def rich(s):
    """「同じ{お年玉}」→ [(文字, アンバーか)]"""
    return [(p, k % 2 == 1) for k, p in enumerate(re.split(r"[{}]", s)) if p]


def plain(s):
    return s.replace("{", "").replace("}", "")


def fit(s, size, max_w):
    while F(size).getlength(plain(s)) > max_w and size > 40:
        size -= 2
    return size


@lru_cache(None)
def caption(lines, size=88, y=300, max_w=930, col=WHITE, hi=AMBER):
    """画面の上の大きな文字（白＋アンバー、紺の太い縁）。lines はタプル。戻り値：(画像, x, y)"""
    sizes = [fit(s, size, max_w) for s in lines]
    hgt = sum(int(z * 1.32) for z in sizes) + 60
    im, d = layer(W, hgt)
    cy = 30
    for s, z in zip(lines, sizes):
        cy += int(z * .66)
        x = (W - F(z).getlength(plain(s))) / 2
        for pass_ in (0, 1):
            xx = x
            for p, on in rich(s):
                if pass_ == 0:
                    d.text((xx, cy), p, font=F(z), fill=NAVY, anchor="lm", stroke_width=max(9, z // 8), stroke_fill=NAVY)
                else:
                    d.text((xx, cy), p, font=F(z), fill=hi if on else col, anchor="lm")
                xx += F(z).getlength(p)
        cy += int(z * .66)
    return im, 0, y


@lru_cache(None)
def floor_tag(floor, who, job, y=176):
    """左上の札：4階建ての小さなビル（今の階が光る）＋「2F 係長 アオイ」"""
    s1, s2 = f"{floor + 1}F", f"{job}　{who}"
    w = 92 + F(62).getlength(s1) + 26 + F(50).getlength(s2) + 40
    im, d = layer(int(w), 112)
    d.rounded_rectangle((0, 0, w - 1, 111), 20, fill=(8, 16, 36, 235), outline=AMBER, width=4)
    for k in range(4):
        y1 = 94 - k * 21
        d.rectangle((24, y1 - 17, 70, y1), fill=AMBER if k == floor else (60, 84, 124))
    d.text((92, 56), s1, font=F(62), fill=AMBER, anchor="lm")
    d.text((92 + F(62).getlength(s1) + 26, 57), s2, font=F(50), fill=WHITE, anchor="lm")
    return im, 60, y


def shadowed(im, blur=16, off=(10, 14), alpha=150):
    pad = 40
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0)
    a.paste(im.getchannel("A").point(lambda v: v * alpha // 255), (pad + off[0], pad + off[1]))
    a = a.filter(ImageFilter.GaussianBlur(blur))
    out.putalpha(a)
    out.alpha_composite(im, (pad, pad))
    return out


@lru_cache(None)
def card(lines, x=540, y=1330, size=92, bg=(250, 247, 238), fg=INK, edge=AMBER, tilt=-3, sub=None, strike=False, max_w=760):
    """紙の札（少し傾けて置く）。sub は上の小さな文字"""
    lines = (lines,) if isinstance(lines, str) else lines
    sizes = [fit(s, size, max_w) for s in lines]
    w = int(max([F(z).getlength(plain(s)) for s, z in zip(lines, sizes)] + [F(44).getlength(sub) if sub else 0])) + 96
    h = sum(int(z * 1.25) for z in sizes) + 56 + (62 if sub else 0)
    im, d = layer(w, h)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=bg + (255,), outline=edge + (255,), width=8)
    cy = 28
    if sub:
        d.text((w / 2, cy + 28), sub, font=F(44), fill=(110, 112, 122), anchor="mm")
        cy += 62
    for s, z in zip(lines, sizes):
        cy += int(z * .625)
        xx = (w - F(z).getlength(plain(s))) / 2
        for p, on in rich(s):
            d.text((xx, cy), p, font=F(z), fill=RED if on else fg, anchor="lm")
            xx += F(z).getlength(p)
        cy += int(z * .625)
    if strike:
        d.line((40, h / 2 + (31 if sub else 0), w - 40, h / 2 + (31 if sub else 0)), fill=RED, width=14)
    im = shadowed(im.rotate(tilt, Image.BICUBIC, expand=True))
    return im, int(x - im.width / 2), int(y - im.height / 2)


@lru_cache(None)
def note(s, y=1440, size=38):
    """出典などの小さめの文字（暗い板つき）"""
    z = fit(s, size, 800)
    w = int(F(z).getlength(s)) + 48
    im, d = layer(w, z + 34)
    d.rounded_rectangle((0, 0, w - 1, z + 33), 12, fill=(8, 16, 36, 205))
    d.text((w / 2, (z + 34) / 2), s, font=F(z), fill=(214, 224, 240), anchor="mm")
    return im, (W - w) // 2, y


# ------------------------------------------------------------------ 部屋
@lru_cache(None)
def photo(key):
    own = HERE / "_共通/部屋" / f"{key}.jpg"        # ショートのために描いた縦長の部屋（2026-12-30〜。ken1、hook39 など）
    if own.exists():
        return Image.open(own).convert("RGB")
    hit = list((HERE.parent / "long").glob(f"{key[:2]}_*/seedance_src/{key[2:]}.jpg"))
    return Image.open(hit[0]).convert("RGB")


@lru_cache(None)
def room(key, cx, cy, hf, light=1.0, flip=False, w=W, h=H, over=1.12):
    """写真 key の、中心 (cx, cy)・高さ hf（割合）を、w:h に切り抜いて大きくしたもの"""
    im = photo(key)
    ch = im.height * hf
    cw = ch * w / h
    x0 = min(max(cx * im.width - cw / 2, 0), im.width - cw)
    y0 = min(cy * im.height - ch / 2, im.height - ch)
    if y0 < 0:       # 写真の上が足りないとき：上の端を折り返してぼかし、暗くつなげる（文字が顔にかからないように、人を下げるため）
        n = min(math.ceil(-y0), im.height)
        big = Image.new("RGB", (im.width, im.height + n))
        cap = im.crop((0, 0, im.width, n)).transpose(Image.FLIP_TOP_BOTTOM)
        big.paste(cap.resize((im.width // 24, max(1, n // 24))).filter(ImageFilter.GaussianBlur(3)).resize((im.width, n), Image.BICUBIC), (0, 0))
        big.paste(im, (0, n))
        im, y0 = big, y0 + n
        k = 90       # 継ぎ目をなじませる
        band = im.crop((0, n - k, im.width, n + k)).filter(ImageFilter.GaussianBlur(26))
        m = Image.new("L", (1, k * 2))
        m.putdata([int(255 * (1 - abs(q - k) / k)) for q in range(k * 2)])
        im.paste(band, (0, n - k), m.resize(band.size))
    im = im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((int(w * over), int(h * over)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(3, 60, 2))
    if light != 1.0:
        im = ImageEnhance.Brightness(im).enhance(light)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if h == H:       # 文字の後ろ（上）と下を暗くする
        g = np.ones(im.height, np.float32)
        yy = np.arange(im.height) / im.height
        g *= 1 - .62 * np.clip((.42 - yy) / .22, 0, 1)
        g *= 1 - .45 * np.clip((yy - .78) / .2, 0, 1)
        im = Image.fromarray((np.asarray(im) * g[:, None, None]).astype(np.uint8))
    return im


def drift(im, u, d, w=W, h=H, way=1):
    """ゆっくり寄る（way=1）／引く（-1）。止まって見えないように、少し斜めにも動かす"""
    p = min(1.0, u / max(d, .1))
    p = p if way > 0 else 1 - p
    mw, mh = im.width - w, im.height - h
    iw, ih = w + mw * (1 - p), h + mh * (1 - p)
    x = (im.width - iw) * (.5 + .25 * math.sin(p * 2.2))
    y = (im.height - ih) * (.5 - .3 * p)
    return im.resize((w, h), Image.BILINEAR, box=(x, y, x + iw, y + ih))


@lru_cache(None)
def slab():
    rng = np.random.default_rng(3)
    a = np.clip(74 + rng.normal(0, 7, (SLAB, W, 1)), 0, 255) * np.array([[[.92, .96, 1.06]]])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 5), fill=(150, 160, 176))
    d.rectangle((0, SLAB - 10, W, SLAB), fill=(22, 26, 36))
    for x in range(40, W, 160):
        d.line((x, 26, x + 70, 26), fill=(52, 58, 72), width=4)
    return im


@lru_cache(None)
def blueprint(base=(10, 20, 46)):
    """研究の場面の地（紺の方眼＋真ん中の明かり）"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 980) / 760) ** 2))
    a = np.array(base, np.float32)[None, None] * (1 + 1.5 * glow[..., None])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for k, x in enumerate(range(0, W, 54)):
        d.line((x, 0, x, H), fill=(34, 58, 104) if k % 5 == 0 else (22, 40, 78), width=2)
    for k, y in enumerate(range(0, H, 54)):
        d.line((0, y, W, y), fill=(34, 58, 104) if k % 5 == 0 else (22, 40, 78), width=2)
    return im


@lru_cache(None)
def overview(rooms, labels, lit=None, nums=None, ring=None):
    """4つの部屋を積み重ねたビルの全体（最後の場面）。lit＝光らせる階（None は全部）。nums＝丸数字の代わりの札（文字, 色）。ring＝枠を付ける階"""
    im = blueprint().copy()
    x0, x1, base, fh = 76, 926, 1540, 258
    d = ImageDraw.Draw(im)
    d.polygon([(x0 - 26, base - fh * 4 - 14), (x1 + 26, base - fh * 4 - 14), (x1 - 20, base - fh * 4 - 62), (x0 + 20, base - fh * 4 - 62)], fill=(84, 92, 110))
    d.rectangle((x0 - 16, base - fh * 4 - 16, x1 + 16, base + 14), fill=(70, 78, 96))
    for k in range(4):
        key, cx, cy, hf = rooms[k][:4]
        y1 = base - fh * k
        hy = cy - hf * .5 + hf * HEAD.get(key, .40)       # 顔のあたりを大きく見せる（1人だけ）
        if key in FACE:                                    # 縦長の写真：横幅いっぱいで、顔のあたりを切り抜く
            pw, ph = photo(key).size
            cell = room(key, .5, FACE[key][1] + .02, pw / ph * (fh - 16) / (x1 - x0), 1.0, len(rooms[k]) > 5 and rooms[k][5], x1 - x0, fh - 16, 1.0)
        else:
            cell = room(key, cx + .02, max(hy, .16), .32, 1.0, False, x1 - x0, fh - 16, 1.0)
        on = lit is None or k in lit
        if not on:
            cell = ImageEnhance.Brightness(cell).enhance(.32)
        im.paste(cell, (x0, y1 - fh + 8))
        cy_ = y1 - fh / 2
        if nums:
            t, col = nums[k]
            w = F(60).getlength(t) + 44
            d.rounded_rectangle((x0 + 18, cy_ - 50, x0 + 18 + w, cy_ + 50), 16, fill=col if on else (92, 98, 112), outline=NAVY, width=6)
            d.text((x0 + 18 + w / 2, cy_ - 2), t, font=F(60), fill=NAVY, anchor="mm")
        else:
            d.ellipse((x0 + 20, cy_ - 68, x0 + 156, cy_ + 68), fill=AMBER if on else (92, 98, 112), outline=NAVY, width=6)
            d.text((x0 + 88, cy_ - 2), str(k + 1), font=F(102), fill=NAVY, anchor="mm")
        if ring == k:
            d.rectangle((x0 - 4, y1 - fh + 4, x1 + 4, y1 - 4), outline=AMBER, width=12)
        z = fit(labels[k], 58, 520)
        w = F(z).getlength(labels[k]) + 40
        d.rounded_rectangle((x1 - 14 - w, y1 - 98, x1 - 14, y1 - 20), 12, fill=(8, 16, 36))
        d.text((x1 - 34, y1 - 60), labels[k], font=F(z), fill=WHITE if on else (130, 138, 152), anchor="rm")
    return im


# ------------------------------------------------------------------ 動画の組み立て
MIN_SHOW = 0


class Beat:
    """文字や札を1つ出す。at/until は秒か、台本の中の言葉。how：pop（ぽんと出る）/ fade / cut / drop（上から落ちる）"""
    def __init__(self, img, at=0, until=None, how="pop"):
        self.img, self.at, self.until, self.how = img, at, until, how


class Scene:
    def __init__(self, key, bg, beats=(), move=False, way=1, se=(), pad=PAD):
        """bg：部屋（room の引数のタプル）か、関数 f(u, d, T)→画像。move：下の階から上へのぼる"""
        self.key, self.bg, self.beats, self.move, self.way, self.se, self.pad = key, bg, list(beats), move, way, list(se), pad


def put(im, beat, u, d):
    t0, t1 = beat.t0, beat.t1
    if u < t0 or u >= t1:
        return
    g, x, y = beat.img
    v = u - t0
    if beat.how == "pop" and v < .16:
        s = .82 + .18 * ease(v / .16) + (.05 * math.sin(v / .16 * math.pi))
        gg = g.resize((max(1, int(g.width * s)), max(1, int(g.height * s))), Image.BILINEAR)
        im.paste(gg, (int(x + (g.width - gg.width) / 2), int(y + (g.height - gg.height) / 2)), gg)
        return
    if beat.how == "drop" and v < .22:
        y = y - int(150 * (1 - ease(v / .22)))
    if beat.how == "fade" and v < .18:
        a = g.getchannel("A").point(lambda q, k=v / .18: int(q * k))
        im.paste(g, (x, y), a)
        return
    if g.width < 1000 and beat.how in ("drop", "pop"):      # 札はわずかに揺らして、止まって見えないように
        y += int(round(5 * math.sin((u + x) * 2.1)))
    im.paste(g, (int(x), int(y)), g)


def render(folder, scenes, out="完成_ナレーション入り.mp4", bgm=None, bgm_gain=.10, voices=None, rate=RATE, sheet=None, only=None):
    """folder の script.md と narr/ から動画を作る。voices＝{場面: 音声ファイル}（差し替え）"""
    folder = Path(folder)
    parsed = parse_script((folder / "script.md").read_text(encoding="utf-8-sig"))
    if parsed.errors:
        raise SystemExit("\n".join(parsed.errors))
    texts = {sec.key: sec.text for sc in parsed.scenes for sec in sc.sections}
    t = 0.0
    for i, s in enumerate(scenes):
        x = voice((voices or {}).get(s.key, folder / "narr" / f"{s.key}.mp3"), rate)
        s.x, s.t = x, t
        s.times = [(a + LEAD, b + LEAD, c) for a, b, c in phrase_times(x, texts[s.key])]
        s.d = LEAD + len(x) / SR + (PAD_LAST if i == len(scenes) - 1 else s.pad)
        s.f0 = round(t * FPS)
        t += s.d
        for b in s.beats:
            b.t0 = max(0, when(s.times, b.at) - (0 if isinstance(b.at, (int, float)) else .04))
            b.t1 = 1e9 if b.until is None else when(s.times, b.until) - (0 if isinstance(b.until, (int, float)) else .04)
        for b in s.beats:                      # 場面の終わりぎわに出る答えの札は、読める長さ（MIN_SHOW 秒）だけ早めに出す
            late = b.t0 - max(.3, s.d - MIN_SHOW)
            if MIN_SHOW and b.how == "drop" and late > 0 and b.t1 > s.d:
                old, b.t0 = b.t0, b.t0 - late
                for c in s.beats:
                    if c is not b and abs(c.t1 - old) < .01 and c.how == "drop":
                        c.t1 = b.t0
    total = t
    nf = round(total * FPS)
    for i, s in enumerate(scenes):
        s.f1 = scenes[i + 1].f0 if i + 1 < len(scenes) else nf

    def base(s, u):
        if callable(s.bg):
            return s.bg(u, s.d, s.times)
        return drift(room(*s.bg), u, s.d, way=s.way)

    def with_text(s, u):
        im = base(s, u)
        for b in s.beats:
            put(im, b, u, s.d)
        return im

    def frame(n):
        i = max(k for k, s in enumerate(scenes) if s.f0 <= n)
        s = scenes[i]
        u = (n - s.f0) / FPS
        im = with_text(s, u)
        if s.move and u < MOVE and i:
            q = ease_io(u / MOVE)
            prev = with_text(scenes[i - 1], scenes[i - 1].d + u)
            off = int((H + SLAB) * q)          # 部屋が下へ流れる＝カメラが上へのぼる（札と字幕も部屋といっしょに動く）
            both = Image.new("RGB", (W, H))
            both.paste(prev, (0, off))
            both.paste(slab(), (0, off - SLAB))
            both.paste(im, (0, off - SLAB - H))
            im = both
        return im

    if sheet:
        shots = [n for s in scenes for n in np.linspace(s.f0 + 9, s.f1 - 2, 3).astype(int)] if sheet is True else [int(q * FPS) for q in sheet]
        cols = 9
        w, h = 270, 480
        page = Image.new("RGB", (cols * w, -(-len(shots) // cols) * h))
        for k, n in enumerate(shots):
            f = frame(min(n, nf - 1)).resize((w, h), Image.BILINEAR)
            ImageDraw.Draw(f).text((6, h - 26), f"{n / FPS:.1f}", font=F(20), fill=(255, 255, 0))
            page.paste(f, (k % cols * w, k // cols * h))
        p = f"/tmp/w/sheet_{folder.name[:2]}.jpg"
        page.save(p, quality=84)
        print(p, f"{total:.1f}秒")
        for s in scenes:
            print(f"  {s.key} {s.t:5.2f} " + " ".join(f"{a:.2f}{c}" for a, b, c in s.times))
        return total

    # 音
    mix = np.zeros((nf * SR) // FPS + SR, np.float32)
    def add(x, at, g=1.0):
        a = int(max(0, at) * SR)
        x = x[:len(mix) - a]
        mix[a:a + len(x)] += x * g
    for s in scenes:
        add(s.x, s.f0 / FPS + LEAD)
    peak = float(np.sqrt((mix ** 2).mean()))
    tmp = Path("/tmp/w/build") / folder.name[:2]
    tmp.mkdir(parents=True, exist_ok=True)
    def fx(name):
        p = tmp / f"{name}.wav"
        if not p.exists():
            sfx.make(name, p)
        return load_wav(p)
    for i, s in enumerate(scenes):
        if s.move:
            add(fx("トン"), s.f0 / FPS + MOVE * .75, .55)
        for name, at, g in s.se:
            add(fx(name), s.f0 / FPS + when(s.times, at), g)
    if bgm:
        path, start = bgm
        b = load_wav(path)[int(start * SR):]
        b = np.tile(b, 1 + len(mix) // len(b))[:len(mix)]
        b = b / (np.sqrt((b ** 2).mean()) + 1e-9) * peak * bgm_gain * 1.8
        b[:int(.15 * SR)] *= np.linspace(0, 1, int(.15 * SR))
        mix += b
    mix = mix[:nf * SR // FPS]
    mix = mix / max(1.0, np.abs(mix).max() / .95)
    wavp = tmp / "mix.wav"
    with wave.open(str(wavp), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    dst = folder / out
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(wavp), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest", str(dst)], stdin=subprocess.PIPE)
    for n in range(nf):
        p.stdin.write(frame(n).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("書き出しに失敗しました")
    print(f"ok: {dst}（{total:.1f}秒）")
    return total
