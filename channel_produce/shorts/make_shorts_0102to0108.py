"""1/2〜1/8 のショート7本（No.35〜38 新作、No.21〜23 直し）。CAPD 2026-12-27 の D。部品は floor_parts.py。

python channel_produce/shorts/make_shorts_0102to0108.py            → 7本とも
python channel_produce/shorts/make_shorts_0102to0108.py 35 --sheet → 確認用の一覧だけ

変えたこと：1コマ目を毎回新しく Pillow で描く／最後は声と文字でコメントを頼む（声は No.29 の「1から4〜」を使い回し、費用0）
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import floor_parts as P  # noqa: E402
from floor_parts import (AMBER, CYAN, F, INK, MOVE, NAVY, RED, WHITE, H, W, Beat, Scene, blueprint, caption, card, ease,  # noqa: E402
                         fit, floor_tag, layer, note, overview, shadowed, when)

BGM = HERE.parent / "long/08_同じ転職の誘い/bgm.mp3"
BGM2 = HERE / "34_同じ課長の話/bgm_元.mp3"
CTA = HERE / "_共通/narr_1から4.mp3"
INC = ["年収300万", "年収500万", "年収700万", "年収1000万"]
DOUKI = ["ケンタ", "ユイ", "ショウ", "リク"]
ROLE = ["平社員", "係長", "課長", "部長"]
STAFF = ["ミナト", "アオイ", "タクヤ", "ジュン"]


def C(*lines, at=0, until=None, size=88, y=300, how="pop", **k):
    return Beat(caption(tuple(lines), size, y, **k), at, until, how)


def K(lines, at=0, until=None, **k):
    return Beat(card(tuple(lines) if isinstance(lines, list) else lines, **k), at, until, "drop")


def floor(i, bg, beats, inc=True, key=None, ask=None, **k):
    """1つの階。ask＝(札の文字, 上の小さな文字, 答えの出る言葉)：答えが出るまで「？」の札を見せておく"""
    who, job = (DOUKI, INC) if inc else (STAFF, ROLE)
    if ask:
        beats = [Beat(card(ask[0], y=1330, size=110, sub=ask[1], edge=(150, 156, 172), tilt=2), .10, ask[2], "drop")] + beats
    return Scene(key or f"S0{i + 2}", bg, [Beat(floor_tag(i, who[i], job[i]), 0, None, "cut")] + beats, move=True, way=1 if i % 2 == 0 else -1, **k)


# ================================================================ 1コマ目の絵（毎回新しく描く）
def grad(c0, c1, glow=None, gy=1000):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H)[..., None]
    a = np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t
    if glow:
        g = np.exp(-(((xx - 540) / 560) ** 2 + ((yy - gy) / 560) ** 2))[..., None]
        a = a * (1 - g * .75) + np.array(glow, np.float32) * g * .75
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def series(im, no, fg=NAVY, bg=AMBER):
    d = ImageDraw.Draw(im)
    s = f"断面図 No.{no}"
    w = F(46).getlength(s) + 52
    d.rounded_rectangle((540 - w / 2, 172, 540 + w / 2, 244), 14, fill=bg)
    d.text((540, 206), s, font=F(46), fill=fg, anchor="mm")


def chips(im, u, labels, t0=.55, y=1392, head=None):
    """1コマ目の2拍目：4つの階の「？」の札が順に出る（年収別・役職別だと分かるように）"""
    d = ImageDraw.Draw(im)
    if head and u >= t0:
        d.text((540, y - 44), head, font=F(50), fill=WHITE, anchor="mm", stroke_width=9, stroke_fill=NAVY)
    for k, lab in enumerate(labels):
        v = u - t0 - k * .22
        if v < 0:
            continue
        s = ease(v / .18)
        cx = 186 + k * 236
        cy = y + 80 + int(40 * (1 - s)) + int(5 * math.sin(u * 4 + k))
        d.rounded_rectangle((cx - 108, cy - 82, cx + 108, cy + 82), 20, fill=(8, 16, 36), outline=AMBER, width=6)
        d.text((cx, cy - 42), lab, font=F(fit(lab, 50, 190)), fill=WHITE, anchor="mm")
        d.text((cx, cy + 30), "？", font=F(80), fill=AMBER, anchor="mm")


def hook(bg, obj, no, l1, l2, xy=(540, 965), sway=2.2, y=272, size=104, labels=None, scale=.86, caps=None, extra=None, head=None):
    """地＋まんなかの絵（ゆっくり大きくなりながら揺れる）＋問いの2行。0秒目から全部そろっている。
    caps＝声に合わせて問いを替えるとき [(言葉, 1行目, 2行目)]"""
    base = bg.copy()
    series(base, no)

    def f(u, d, T):
        im = base.copy()
        s = scale * (.92 + .08 * min(1, u / max(d, .1)) + .02 * math.sin(u * 3))
        g = obj.resize((int(obj.width * s), int(obj.height * s)), Image.BILINEAR).rotate(sway * math.sin(u * 2.6 + .6), Image.BICUBIC)
        im.paste(g, (int(xy[0] - g.width / 2), int(xy[1] - g.height / 2)), g)
        if extra:
            extra(im, u, d, T)
        if labels:
            chips(im, u, labels, head=head)
        two = (l1, l2)
        for at, a, b in (caps or []):
            if u >= when(T, at) - .04:
                two = (a, b)
        t, x_, y_ = caption(two, size, y, 1000)
        im.paste(t, (x_, y_), t)
        return im
    return f


def art_otoshidama():
    """水引のついた大きなポチ袋から、お札がのぞく"""
    im, d = layer(900, 1000)
    for k, (dx, r, col) in enumerate([(-120, -9, (196, 214, 188)), (0, 2, (214, 202, 178)), (120, 12, (190, 206, 214))]):
        n, nd = layer(300, 620)
        nd.rounded_rectangle((0, 0, 299, 619), 10, fill=col, outline=(120, 124, 110), width=5)
        nd.rectangle((22, 22, 277, 597), outline=(140, 146, 132), width=3)
        nd.ellipse((80, 190, 220, 330), outline=(140, 146, 132), width=4)
        nd.text((150, 92), "?", font=F(110), fill=(96, 104, 92), anchor="mm")
        n = n.rotate(r, Image.BICUBIC, expand=True)
        im.alpha_composite(n, (450 + dx - n.width // 2, 20))
    d.rounded_rectangle((180, 250, 720, 980), 22, fill=(252, 248, 240), outline=(226, 216, 200), width=4)
    d.polygon([(180, 272), (720, 272), (720, 350), (450, 430), (180, 350)], fill=(244, 236, 224), outline=(222, 210, 192))
    d.rectangle((180, 900, 720, 958), fill=RED)
    for k in range(5):
        y = 640 + k * 13
        c = RED if k < 3 else (236, 236, 240)
        d.line((180, y, 720, y), fill=c, width=9)
    for s in (-1, 1):
        for k in range(3):
            a = 70 + k * 16
            d.ellipse((450 + s * 78 - a, 664 - a * .62, 450 + s * 78 + a, 664 + a * .62), outline=RED if k < 2 else (240, 240, 244), width=9)
    d.ellipse((418, 634, 482, 698), fill=RED)
    d.text((450, 520), "お年玉", font=F(104), fill=RED, anchor="mm")
    d.text((450, 812), "中学生の おいへ", font=F(50), fill=INK, anchor="mm")
    return shadowed(im, 22, (10, 22), 120)


def art_kakizome():
    """机の上の半紙に、大きな「今年こそ」。下の行はまだ空白"""
    im, d = layer(860, 1040)
    d.rectangle((60, 20, 800, 1020), fill=(250, 248, 242))
    rng = np.random.default_rng(1)
    for _ in range(260):
        x, y = rng.integers(66, 790), rng.integers(26, 1010)
        d.line((x, y, x + rng.integers(4, 20), y + rng.integers(-3, 4)), fill=(236, 232, 222), width=2)
    for k, ch in enumerate("今年こそ"):
        y = 170 + k * 232
        t, td = layer(330, 330)
        td.text((165, 165), ch, font=F(232), fill=(22, 22, 26), anchor="mm")
        t = t.rotate([-3, 2, -2, 3][k], Image.BICUBIC)
        im.alpha_composite(t, (430, y - 165 + 10))
    for k in range(7):
        d.rounded_rectangle((180, 110 + k * 116, 280, 196 + k * 116), 10, outline=(206, 60, 54), width=5)
    d.text((230, 960), "？", font=F(110), fill=(206, 60, 54), anchor="mm")
    d.rectangle((40, 0, 820, 34), fill=(36, 38, 48))
    return shadowed(im, 24, (12, 26), 170)


def art_payslip():
    """給与明細：基本給の行が「+？円」"""
    im, d = layer(900, 900)
    d.rounded_rectangle((40, 20, 860, 880), 16, fill=(250, 250, 246))
    d.rectangle((40, 20, 860, 150), fill=(36, 78, 128))
    d.text((450, 86), "給与明細", font=F(80), fill=WHITE, anchor="mm")
    for k, (a, b) in enumerate([("基本給", "変わらず"), ("手当", "変わらず"), ("昇給", "")]):
        y = 250 + k * 150
        d.line((80, y + 76, 820, y + 76), fill=(196, 204, 214), width=4)
        d.text((90, y), a, font=F(66), fill=INK, anchor="lm")
        if b:
            d.text((810, y), b, font=F(56), fill=(128, 134, 146), anchor="rm")
    d.rounded_rectangle((330, 480, 830, 620), 14, fill=(255, 236, 190), outline=AMBER, width=8)
    d.text((580, 548), "+ ？ 円", font=F(98), fill=RED, anchor="mm")
    s, sd = layer(260, 260)
    sd.ellipse((8, 8, 252, 252), outline=(204, 44, 40), width=12)
    sd.text((130, 94), "相談", font=F(66), fill=(204, 44, 40), anchor="mm")
    sd.text((130, 168), "する？", font=F(60), fill=(204, 44, 40), anchor="mm")
    im.alpha_composite(s.rotate(14, Image.BICUBIC), (560, 640))
    d.text((90, 760), "言わないと、このまま", font=F(42), fill=(128, 134, 146), anchor="lm")
    return shadowed(im.rotate(-3, Image.BICUBIC, expand=True), 24, (12, 26), 150)


def art_clock():
    """18時ちょうどの大きな時計"""
    im, d = layer(900, 900)
    d.ellipse((30, 30, 870, 870), fill=(24, 30, 46), outline=(210, 170, 90), width=26)
    d.ellipse((74, 74, 826, 826), fill=(250, 246, 234))
    for k in range(60):
        a = math.radians(k * 6)
        r0, r1 = (318, 352) if k % 5 == 0 else (338, 352)
        d.line((450 + math.sin(a) * r0, 450 - math.cos(a) * r0, 450 + math.sin(a) * r1, 450 - math.cos(a) * r1), fill=INK, width=14 if k % 5 == 0 else 5)
    for h in range(1, 13):
        a = math.radians(h * 30)
        d.text((450 + math.sin(a) * 268, 450 - math.cos(a) * 268), str(h), font=F(74), fill=RED if h == 6 else INK, anchor="mm")
    d.line((450, 450, 450, 640), fill=INK, width=30)
    d.line((450, 450, 450, 160), fill=INK, width=20)
    d.ellipse((416, 416, 484, 484), fill=RED)
    return shadowed(im, 26, (12, 26), 170)


def clock_people(im, u, d, T):
    """時計の下に、席を立てない人たちの影"""
    dr = ImageDraw.Draw(im)
    for k in range(4):
        x, y = 150 + k * 215, 1690 + (6 * math.sin(u * 2.2 + k * 1.7))
        col = (255, 184, 40) if k == 1 else (16, 18, 34)
        yy = y - (min(1, u / .9) * 34 if k == 1 else 0)
        dr.ellipse((x - 46, yy - 210, x + 46, yy - 118), fill=col)
        dr.rounded_rectangle((x - 78, yy - 108, x + 78, yy + 90), 44, fill=col)
        dr.rounded_rectangle((x - 104, 1690, x + 104, 1990), 14, fill=(46, 40, 52))
        dr.rectangle((x - 66, 1614, x + 26, 1690), fill=(66, 78, 104))


def art_batball():
    """木のバットと、縫い目のあるボール。合計の値札"""
    im, d = layer(980, 940)
    b, bd = layer(900, 220)
    n = 900
    for x in range(n):
        t = x / n
        r = 26 + 62 * max(0, min(1, (t - .28) / .45)) ** 1.2 if t > .06 else 38
        if t > .97:
            r *= math.sqrt(max(0, 1 - ((t - .97) / .03) ** 2))
        for q in range(int(-r), int(r) + 1, 3):
            sh = 1 - .45 * ((q / max(r, 1) + .35) ** 2)
            bd.rectangle((x, 110 + q, x + 1, 113 + q), fill=(int(222 * sh), int(164 * sh), int(96 * sh), 255))
    bd.rectangle((60, 82, 250, 140), fill=(60, 40, 36))
    for k in range(9):
        bd.line((66 + k * 21, 82, 78 + k * 21, 140), fill=(96, 70, 62), width=5)
    b = b.rotate(38, Image.BICUBIC, expand=True)
    im.alpha_composite(b, (60, 10))
    cx, cy, r = 730, 640, 158
    for q in range(r, 0, -3):
        s = 1 - .34 * (q / r) ** 2.4
        d.ellipse((cx - q - 6, cy - q - 6, cx + q - 6 + 0, cy + q - 6), fill=(int(255 * s), int(253 * s), int(246 * s)))
    for sgn in (-1, 1):
        pts = [(cx - 6 + sgn * (150 - 92 * math.cos(a)), cy - 6 + 132 * math.sin(a)) for a in np.linspace(-1.05, 1.05, 22)]
        d.line(pts, fill=RED, width=7)
        for px, py in pts[1:-1:2]:
            d.line((px - 14, py - 5, px + 14, py + 5), fill=RED, width=6)
    d.rounded_rectangle((70, 700, 540, 890), 24, fill=(255, 222, 120), outline=INK, width=8)
    d.ellipse((96, 776, 134, 814), fill=INK)
    d.text((330, 742), "2つ合わせて", font=F(44), fill=INK, anchor="mm")
    d.text((330, 826), "1,100円", font=F(98), fill=RED, anchor="mm")
    return shadowed(im, 20, (10, 22), 150)


def diff_tag(im, u, d, T):
    """「バットは1,000円高い」の札。合計の値札と同時に見えるので、見る人が自分で計算できる"""
    v = u - when(T, "バットは")
    if v > 0:
        g, x, y = card("バット ＝ ボール {+1,000円}", y=1225, size=64, edge=AMBER, tilt=-2)
        im.paste(g, (x, int(y + 60 * (1 - ease(v / .2)))), g)


def art_car():
    """ボンネットから煙が出た車と、6万円の請求書"""
    im, d = layer(1000, 900)
    for x, y, r, a in [(230, 300, 90, 150), (160, 210, 110, 120), (270, 130, 96, 90), (120, 90, 80, 60)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(206, 212, 224, a))
    body = (196, 58, 48)
    d.rounded_rectangle((60, 470, 940, 690), 66, fill=body)
    d.polygon([(330, 480), (430, 320), (720, 320), (840, 480)], fill=body)
    d.polygon([(368, 474), (446, 348), (566, 348), (566, 474)], fill=(150, 196, 224))
    d.polygon([(590, 474), (590, 348), (706, 348), (794, 474)], fill=(150, 196, 224))
    d.polygon([(70, 500), (330, 470), (300, 380), (110, 410)], fill=(168, 46, 40))
    d.rectangle((60, 600, 940, 626), fill=(150, 40, 34))
    d.ellipse((74, 520, 148, 590), fill=(255, 238, 170))
    d.rectangle((890, 520, 940, 580), fill=(255, 120, 90))
    for x in (250, 750):
        d.ellipse((x - 100, 600, x + 100, 800), fill=(24, 26, 32))
        d.ellipse((x - 52, 648, x + 52, 752), fill=(176, 182, 194))
    b, bd = layer(480, 330)
    bd.rounded_rectangle((0, 0, 479, 329), 16, fill=(252, 250, 242), outline=INK, width=7)
    bd.text((240, 66), "修理代", font=F(62), fill=INK, anchor="mm")
    bd.line((40, 116, 440, 116), fill=(190, 194, 204), width=5)
    bd.text((240, 212), "60,000円", font=F(92), fill=RED, anchor="mm")
    im.alpha_composite(b.rotate(-6, Image.BICUBIC, expand=True), (470, 30))
    return shadowed(im, 22, (10, 24), 150)


def art_raise():
    """昇給の辞令と、上がり続ける階段。幸せのメーターは「？」"""
    im, d = layer(960, 960)
    for k in range(4):
        x, h = 60 + k * 210, 170 + k * 150
        d.rectangle((x, 900 - h, x + 200, 900), fill=[(66, 116, 170), (84, 142, 196), (108, 170, 220), AMBER][k], outline=NAVY, width=6)
        d.text((x + 100, 900 - h + 56), ["300万", "500万", "700万", "1000万"][k], font=F(50), fill=NAVY if k > 1 else WHITE, anchor="mm")
    cx, cy, r = 260, 330, 170
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 210, 80), outline=NAVY, width=10)
    d.ellipse((cx - 76, cy - 60, cx - 36, cy - 4), fill=NAVY)
    d.ellipse((cx + 36, cy - 60, cx + 76, cy - 4), fill=NAVY)
    d.line((cx - 70, cy + 74, cx + 70, cy + 74), fill=NAVY, width=14)
    d.text((cx + 176, cy - 160), "？", font=F(150), fill=RED, anchor="mm", stroke_width=10, stroke_fill=WHITE)
    return shadowed(im, 20, (10, 22), 150)


# ================================================================ 調査の場面
@lru_cache(None)
def face(r, size=210):
    """その人の顔のあたりを丸く切り抜いた小さな写真"""
    key, cx, cy, hf = r[:4]
    im = P.room(key, cx, cy - hf * .5 + hf * P.HEAD.get(key, .40), .34, 1.0, False, size, size, 1.0).convert("RGBA")
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((4, 4, size - 4, size - 4), fill=255)
    im.putalpha(m)
    ImageDraw.Draw(im).ellipse((4, 4, size - 4, size - 4), outline=AMBER, width=8)
    return im


def bars(title, items, src, pics=(), y0=1385, hmax=720, x0=120, x1=930):
    """items：[(ラベルの行, 値0〜1, 表示, 色, 出る言葉)]。棒は声に合わせて伸びる"""
    @lru_cache(None)
    def ground():
        im = blueprint().copy()
        for k, s in enumerate((src,) if isinstance(src, str) else src):      # 長い出典は2行に分ける
            g, x, y = note(s, 1510 + k * 80, 40)
            im.paste(g, (x, y), g)
        t, x, y = caption(title, 78, 210)
        im.paste(t, (x, y), t)
        ImageDraw.Draw(im).line((x0 - 60, y0, x1 + 60, y0), fill=WHITE, width=7)
        return im

    def f(u, d, T):
        im = ground().copy()
        dr = ImageDraw.Draw(im)
        gap = (x1 - x0) / len(items)
        for k, (lab, v, shown, col, at) in enumerate(items):
            t0 = when(T, at) - .05
            cx = x0 + gap * (k + .5)
            for q, s in enumerate(lab):
                z = fit(s, 54, gap - 10)
                dr.text((cx, y0 + 38 + q * 58), s, font=F(z), fill=WHITE, anchor="mm")
            if u < t0:
                x_, w_ = int(cx - gap * .29), int(gap * .58)       # 答えが出るまで：枠だけの棒と、ゆれる「？」
                top = y0 - hmax * .46
                for yy in range(int(top), y0 - 10, 34):
                    o = int(u * 60) % 34
                    if yy + o + 18 < y0:
                        dr.line((x_, yy + o, x_, yy + o + 18), fill=(120, 150, 206), width=6)
                        dr.line((x_ + w_, yy + o, x_ + w_, yy + o + 18), fill=(120, 150, 206), width=6)
                dr.line((x_, top, x_ + w_, top), fill=(120, 150, 206), width=6)
                dr.text((cx, y0 - hmax * .22 + 14 * math.sin(u * 5 + k)), "？", font=F(150), fill=col, anchor="mm")
                continue
            p = ease((u - t0) / .55)
            top = y0 - hmax * v * p - 4
            dr.rectangle((cx - gap * .29, top, cx + gap * .29, y0 - 4), fill=col)
            dr.rectangle((cx - gap * .29, top, cx - gap * .29 + 14, y0 - 4), fill=tuple(min(255, c + 46) for c in col))
            pul = 1 + .03 * math.sin(u * 4)
            mine = [p_ for p_ in pics if p_[1] == k]                   # 物語の人の顔を、棒の上にのせる
            for q, (r, _, at_) in enumerate(mine):
                v = u - when(T, at_)
                if v > 0:
                    fc = face(r)
                    im.paste(fc, (int(cx + (q - (len(mine) - 1) / 2) * 190 - 105), int(top - 390 + 60 * (1 - ease(v / .2)) + 6 * math.sin(u * 3 + q))), fc)
            dr.text((cx, top - 78), shown, font=F(int(fit(shown, 124, gap - 10) * pul)), fill=col, anchor="mm", stroke_width=10, stroke_fill=NAVY)
        return im
    return alive(f)


def zoom(im, s):
    """画面の少し下を中心に、わずかに寄る（止まって見えないように）"""
    w, h = W / s, H / s
    return im.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) * .55, (W - w) / 2 + w, (H - h) * .55 + h))


def alive(f, k=.045):
    """図の場面：最初から最後まで、ゆっくり寄り続ける"""
    return lambda u, d, T: zoom(f(u, d, T), 1 + k * min(1, u / d))


def plain_bg(tint=(10, 20, 46)):
    def f(u, d, T):
        b = blueprint(tint)
        s = 1 + .05 * u / d
        w, h = W / s, H / s
        return b.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
    return f


def over(rooms, labels, lits=None, nums=None, ring=None):
    """4つの部屋のビル。lits：[(言葉か秒, 光らせる階)]。最初の0.5秒で、4階の部屋から全体へ引く"""
    def f(u, d, T):
        lit = None
        for at, v in (lits or []):
            if u >= when(T, at) - .04:
                lit = v
        im = overview(tuple(rooms), tuple(labels), lit, nums, int((u - ring) / .42) % 4 if ring is not None and u >= ring else None)
        if u < .5:
            q = ease(u / .5)
            z = .5 + .5 * q
            w, h = W * z, H * z
            cx, cy = W / 2, 660 + (H / 2 - 660) * q
            x, y = min(max(cx - w / 2, 0), W - w), min(max(cy - h / 2, 0), H - h)
            return im.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))
        return zoom(im, 1 + .06 * (u - .5) / max(d - .5, .1))      # ずっと寄り続ける（止まって見えないように）
    return f


def cta(rooms, labels, key, l1="あなたは{何階}？", l2="{1〜4}の数字でコメント"):
    return Scene(key, over(rooms, labels, [(0, (0,)), (.28, (0, 1)), (.56, (0, 1, 2)), (.84, None)], ring=1.2),
                 [C(l1, l2, size=92, y=172)], se=[("ピコン", 0.05, .5)])


def closing(key, bg, beats, **k):
    return Scene(key, bg, beats, **k)


# ================================================================ 7本の場面
KEN, YUI, SHO, RIK = ("14A", .62, .5, 1.0), ("12B", .665, .60, .80), ("14H", .50, .42, .96), ("08I", .33, .55, .88)
MIN, AOI, TAK, JUN = ("08I", .33, .55, .88), ("13G", .375, .55, .86), ("08U", .655, .60, .80), ("14J", .665, .44, .92)


def s35():
    lab = ["3,000円＋いい袋", "5,000円・同じだけ", "1万円・見栄", "5,000円・お返し"]
    rooms = (KEN, YUI, SHO, RIK)
    col = dict(edge=RED, y=1330)
    return "35_同じお年玉", [
        Scene("S01", hook(grad((150, 24, 30), (96, 10, 22), (236, 88, 66)), art_otoshidama(), 35, "中学生に{お年玉}", "{いくら}渡す？", labels=("300万", "500万", "700万", "1000万")), se=[("ピロン", 0, .35)]),
        floor(0, KEN, [C("{3,000円}", until="でも", at=0, size=150, y=330), C("でも、{ポチ袋}だけは", "いいものを選んだ", at="でも"), K("3,000円", 0, sub="お年玉", size=120, **col)]),
        floor(1, YUI, [C("{5,000円}", at="5,000円", until="うちの", size=150, y=330), C("うちの子も", "{同じだけ}もらうから", at="うちの"), K("5,000円", "5,000円", sub="お年玉", size=120, **col)], ask=("？円", 'お年玉', "5,000円")),
        floor(2, SHO, [C("{1万円}", at="1万円", until="妹に", size=170, y=330), C("妹に、{見栄}を張った", at="妹に", size=96, y=340), K("10,000円", "1万円", sub="お年玉", size=120, **col)], ask=("？円", 'お年玉', "1万円")),
        floor(3, RIK, [C("なんと…", at=.55, until="5,000円", size=130, y=330), C("{5,000円}", at="5,000円", until="多く", size=150, y=330),
                       C("多く渡すと、弟が", "{お返し}に困るから", at="多く"), K("5,000円", "5,000円", sub="お年玉", size=120, **col)], ask=("？円", 'お年玉', "5,000円"), se=[("ピコン", "5,000円", .5)]),
        Scene("S06", ranking((YUI, RIK)), se=[("シャッ", "いちばん", .4)]),
        closing("S07", over(rooms, lab, [(0, None)]), [C("袋の中は、{年収}だけじゃない", at=0, until="相手への", size=86, y=212), C("相手への、{気づかい}だ", at="相手への", size=100, y=212)]),
        cta(rooms, lab, "S08"),
    ], (BGM, 8.0)


def ranking(faces):
    """お年玉：相手の学年ごとの1位の金額。中学生だけが大きく光る"""
    rows = [("小学校 低学年", "2,001〜3,000円"), ("小学校 高学年", "4,001〜5,000円"), ("中学生", "4,001〜5,000円"), ("高校生", "9,001〜1万円")]

    def f(u, d, T):
        im = plain_bg((40, 14, 26))(u, d, T)
        t, x, y = caption(("全国5,000人の調査", "渡す額の{第1位}"), 88, 210)
        im.paste(t, (x, y), t)
        dr = ImageDraw.Draw(im)
        for k, (a, b) in enumerate(rows):
            t0 = (.15, .7, 1.25, 1.25)[k]
            if u < t0:
                continue
            q = ease((u - t0) / .3)
            on = k == 2 and u >= when(T, "中学生") - .04
            y0 = 560 + k * 224
            x0 = 90 + int(70 * (1 - q))
            g = 10 if on else 0
            dr.rounded_rectangle((x0 - g, y0 - g, x0 + 860 + g, y0 + 176 + g), 24, fill=(255, 240, 206) if on else (32, 34, 62), outline=AMBER if on else (96, 104, 140), width=10 if on else 4)
            dr.text((x0 + 36, y0 + 48), a, font=F(48), fill=INK if on else (190, 200, 222), anchor="lm")
            show = k != 2 or u >= when(T, "中学生") - .04
            if on and show:
                for q, r in enumerate(faces):
                    fc = face(r, 104)
                    im.paste(fc, (x0 + 596 + q * 116, y0 + 2), fc)
            dr.text((x0 + 824, y0 + (134 if on and show else 116)), b if show else "？", font=F((62 if show else 90) if on else 66), fill=RED if on else (226, 232, 246), anchor="rm")
        g, x, y = note("インテージ調べ・2027年のお年玉（2026年12月公表）", 1480, 38)
        im.paste(g, (x, y), g)
        return im
    return alive(f)


def s36():
    aoi = AOI
    tak = ("14B", .52, .36, 1.0)
    rooms = (MIN, aoi, tak, JUN)
    lab = ["遅刻をしない", "抱えこまない", "夕飯を家で食べる", "最後まで聞く"]
    paper = dict(edge=INK, y=1330, size=96)
    def goal(i, bg, a, b, at, **k):
        return floor(i, bg, [C("今年こそ、", f"{a}", at=0, until=at, size=96), C("今年こそ、", f"{b}", at=at, size=96), K(b, at, sub="今年の目標", **paper)], ask=("？", "今年の目標", at), inc=False, **k)
    q = {"S06": Scene("S06", over(rooms, lab, [(0, None)]), [C("続きやすい目標が", "{2つ}ある", at=0, until="どれだと", size=96, y=172), C("{どれ}だと思う？", at="どれだと", size=116, y=212)], se=[("ピコン", "どれだと", .5)])}
    say = plain_bg((30, 22, 40))
    return "36_今年こそ", [
        Scene("S01", hook(grad((74, 50, 36), (38, 24, 20), (176, 122, 80)), art_kakizome(), 36, "{続きやすい}目標は", "この中の{どれ}？", y=262, scale=.78, labels=ROLE), se=[("シャッ", 0, .5)]),
        floor(0, MIN, [C("今年こそ、", "遅刻を{しない}", at=0, size=96), K("遅刻を{しない}", 0, sub="今年の目標", **paper)], inc=False), goal(1, aoi, "", "{抱えこまない}", "仕事を"),
        goal(2, tak, "", "夕飯を家で{食べる}", "夕飯を"), goal(3, JUN, "", "最後まで{聞く}", "部下の"),
        q["S06"],
        Scene("S07", bars(("1年後に", "{続いた}と答えた人"), [(("「〜しない」", "目標"), .47 / .62, "47%", CYAN, "47パーセント"), (("「〜する」", "目標"), .59 / .62, "59%", AMBER, "59パーセント")],
                          "スウェーデンの研究（2020年・1,066人・本人の答え）"),
              [K(["1,066人を", "{1年}追いかけた"], .05, until="1年後", y=800, size=96, tilt=2), K(["1年後も", "{続いた}のは？"], "1年後", until="47パーセント", y=800, size=110)], se=[("ピコン", "59パーセント", .5)], pad=.8),
        Scene("S08", say, [C("だから、{言いかえる}", at=0, size=96, y=250), K("遅刻をしない", 0, y=700, size=100, edge=(120, 130, 150)),
                           Beat(card("遅刻をしない", y=700, size=100, edge=(120, 130, 150), strike=True), "ではなく", None, "cut"),
                           Beat(caption(("↓",), 170, 800), "10分", None, "pop"), K(["10分早く", "家を{出る}"], "10分", y=1230, size=124, tilt=2),
                           Beat(note("言いかえの一例です（効果を試した研究ではありません）", 1500, 38), "10分", None, "fade")], se=[("シャッ", "ではなく", .5)]),
        Scene("S09", over(rooms, lab, [(0, None), ("「する」", (2, 3)), ("「しない」", (0, 1)), ("コメントで", ())],
                          nums=(("しない", CYAN), ("しない", CYAN), ("する", AMBER), ("する", AMBER))),
              [C("あなたの目標は？", at=0, until="「する」", size=104, y=212), C("「する」なら {1}", at="「する」", until="「しない」", size=120, y=212),
               C("「しない」なら {2}", at="「しない」", until="コメントで", size=120, y=212), C("あなたの目標は？", "{数字1つ}でコメント", at="コメントで", size=96, y=172),
               K("する → {1}", "コメントで", y=800, size=150, tilt=-2), K("しない → {2}", "コメントで", y=1140, size=150, tilt=2, edge=CYAN)]),
    ], (BGM2, 7.0)


def s37():
    rooms = (MIN, AOI, TAK, JUN)
    lab = ["言わない", "言う（紙1枚）", "自分の分は言えない", "待っている"]
    c = dict(y=1330, size=118)
    return "37_同じ賃上げ", [
        Scene("S01", hook(grad((20, 74, 78), (8, 34, 44), (64, 160, 150)), art_payslip(), 37, "{上げてほしい}と", "言う？ 言わない？", labels=ROLE), se=[("ピロン", 0, .35)]),
        floor(0, MIN, [C("{言わない}", at=0, until="目を", size=150, y=330), C("{目をつけられそう}で", "こわい", at="目を"), K("言わない", 0, edge=(120, 130, 150), **c)], inc=False),
        floor(1, AOI, [C("{言う}", at="言う", until="この1年", size=170, y=330), C("1年の成果を", "{紙1枚}にまとめた", at="この1年"), K("言う", "言う", edge=AMBER, **c)], ask=("言う？", None, "言う"), inc=False),
        floor(2, TAK, [C("{部下の分}は", "言えた", at="部下の", until="自分の", size=100), C("{自分の分}は", "言えなかった", at="自分の", size=100), K("部下の分 ○", "部下の", until="自分の", edge=AMBER, **c), K("自分の分 ×", "自分の", edge=(120, 130, 150), **c)], ask=("言う？", None, "部下の"), inc=False),
        floor(3, JUN, [C("実は、{待っている}", at="待っている", until="材料が", size=108, y=330), C("{材料}があれば", "上に、かけあえるのに", at="材料が"), K("待っている", "待っている", edge=AMBER, **c)], ask=("言う？", None, "待っている"), inc=False, se=[("ピコン", "待っている", .5)]),
        Scene("S06", raise_fig(), se=[("チャリン", "13900円", .5)]),
        Scene("S07", updown(), [C("あなたの{昇給}は", "これより…", at=0, until="交渉は", size=100, y=212),
                           C("交渉は、{文句}じゃない", at="交渉は", size=92, y=280), K("文句", "交渉は", until="比べる", y=880, size=150, strike=True, edge=(120, 130, 150)), K(["比べる数字を", "{1つ}持っていく"], "比べる", y=800, size=104, tilt=2), Beat(caption(("↑",), 170, 940), "1つ", None, "pop"), K("平均 約13,900円", "1つ", y=1240, size=92, edge=CYAN, tilt=0)]),
        cta(rooms, lab, "S08"),
    ], (BGM, 24.0)


def raise_fig():
    """去年の賃上げの平均：声が答えを言うまで数字が回り、「13,900円」で止まる"""
    def f(u, d, T):
        im = plain_bg((10, 36, 44))(u, d, T)
        t0 = when(T, "13900") - .04
        t, x, y = caption(("去年の{賃上げ}", "平均は{いくら}？" if u < t0 else "平均は、{月に}"), 100, 210)
        im.paste(t, (x, y), t)
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((70, 640, 1010, 1080), 34, fill=(250, 248, 240), outline=AMBER, width=12)
        show = "約13,900円" if u >= t0 else "？？？円"
        dr.text((540, 750), "1人あたり 月", font=F(66), fill=(110, 112, 122), anchor="mm")
        z = int(164 * (1 + .05 * math.sin(u * 5))) if u < t0 else int(164 * (1 + .12 * max(0, 1 - (u - t0) / .2)))
        if u < t0:                                       # 答えの前に、見る人に予想してもらう
            q = ease((u - 1.1) / .2)
            if u > 1.1:
                g, x, y = card("1万円より、{上}？ 下？", y=1290, size=96, edge=CYAN, tilt=2 * math.sin(u * 4))
                im.paste(g, (x, int(y + 90 * (1 - q))), g)
        dr.text((540, 920), show, font=F(z), fill=RED if u >= t0 else (150, 150, 160), anchor="mm")
        t1 = when(T, "4.4") - .04
        if u >= t1:
            g, x, y = card("+4.4%", y=1290, size=190, edge=AMBER, tilt=-3)
            im.paste(g, (x, int(y - 120 * (1 - ease((u - t1) / .22)))), g)
        for s, y0 in (("定期昇給などを含む平均", 1450), ("厚生労働省（2026年）従業員100人以上の会社", 1528)):
            g, x, y = note(s, y0, 44 if y0 == 1450 else 40)
            im.paste(g, (x, y), g)
        return im
    return alive(f)


def updown():
    """あなたの昇給は、平均の線より上か下か"""
    def f(u, d, T):
        im = plain_bg((10, 36, 44))(u, d, T)
        if u >= when(T, "交渉は") - .04:
            return im
        dr = ImageDraw.Draw(im)
        a, b = when(T, "上？") - .05, when(T, "下？") - .05
        for on, y0, s, dy in ((a <= u < b, 760, "上", -1), (u >= b, 1270, "下", 1)):
            col = AMBER if on else (70, 116, 126)
            dr.text((700, y0), s + "？", font=F(248 if on else 230), fill=col, anchor="mm")
            cx, cy = 330, y0 + (int(18 * math.sin(u * 6)) if on else 0)
            dr.polygon([(cx, cy + dy * 130), (cx - 120, cy), (cx + 120, cy)], fill=col)
            dr.rectangle((cx - 48, min(cy, cy - dy * 110), cx + 48, max(cy, cy - dy * 110)), fill=col)
        dr.line((70, 1010, 1010, 1010), fill=WHITE, width=12)
        g, x, y = card("平均 約13,900円", y=1010, size=92, tilt=0)
        im.paste(g, (x, y), g)
        return im
    return f


def s38():
    aoi, tak, jun = AOI, ("11C", .725, .52, .76), ("14D", .60, .54, .80)
    rooms = (MIN, aoi, tak, jun)
    lab = ["帰りたい", "帰れない", "帰りづらい", "もう帰る"]
    c = dict(y=1330, size=126)
    return "38_同じ定時", [
        Scene("S01", hook(grad((36, 30, 74), (214, 96, 54), (250, 164, 92), 1300), art_clock(), 38, "18時、{定時}。", "あなたなら{帰る}？", xy=(540, 1010), size=112, extra=clock_people), se=[("ピロン", 0, .45)]),
        floor(0, MIN, [C("{帰りたい}", at=0, until="でも", size=150, y=330), C("誰も、", "{席を立たない}", at="でも", size=124), K("帰りたい", 0, edge=CYAN, **c)], inc=False),
        floor(1, aoi, [C("{帰れない}", at="帰れない", until="仕事が", size=150, y=330), C("仕事が、まだ", "{終わらない}", at="仕事が", size=100), K("帰れない", "帰れない", edge=RED, **c)], ask=("帰る？", '18時', "帰れない"), inc=False),
        floor(2, tak, [C("{帰りづらい}", at="帰りづらい", until="部下が", size=140, y=330), C("{部下}が、まだ", "残っている", at="部下が", size=100), K("帰りづらい", "帰りづらい", edge=(150, 156, 172), **c)], ask=("帰る？", '18時', "帰りづらい"), inc=False),
        floor(3, jun, [C("{もう、帰る}", at="もう", until="自分が", size=150, y=330), C("自分が帰れば", "{みんなも}帰れる", at="自分が", size=100), K("もう、帰る", "もう", edge=AMBER, **c)], ask=("帰る？", '18時', "もう"), inc=False, se=[("ピコン", "もう", .5)]),
        Scene("S06", bars(("帰れない{理由}", "（{2010年}の調査）"), [(("まわりが", "残っているから"), .098 / .68, "1割未満", CYAN, "1割も"), (("仕事の量が", "多いから"), .63 / .68, "6割超", AMBER, "6割を")],
                          "JILPT 2010年・週3日以上 残業する人・3つまで回答", pics=((MIN, 0, "1割も"), (tak, 0, "1割も"))),
              [K(["残業が多い人に", "{理由}を聞いた"], .05, until="「まわりが", y=800, size=96, tilt=2), K(["「まわりが", "残っている」", "は{何割}？"], "「まわりが", until="1割も", y=735, size=100),
               K(["いちばん", "多いのは…"], "一番の", until="仕事の量", x=735, y=1010, size=66)], se=[("ピコン", "6割を", .5)], pad=1.5),
        Scene("S07", over(rooms, lab, [(0, (1,))]), [C("最多の理由は、{仕事の量}", at=0, until="仕事の量", size=92, y=212), C("減らすのは、気まずさより", "{仕事の量}", at="仕事の量", size=96, y=172)]),
        cta(rooms, lab, "S08"),
    ], (BGM2, 20.0)


def s21():
    ken, sho = ("14G", .62, .55, .92), ("08U", .655, .60, .80)
    rooms = (ken, YUI, sho, RIK)
    lab = ["0秒で 100円", "1秒で 100円", "3秒で 待てよ", "5秒で 50円"]
    sec = ["0秒", "1秒", "3秒", "5秒"]
    c = dict(y=1330, size=130)

    def fl(i, bg, beats, key, **k):
        return Scene(key, bg, [Beat(floor_tag(i, DOUKI[i], f"{sec[i]}で答えた" if i < 2 else f"{sec[i]}考えた"), 0, None, "cut")] + beats, move=True, way=1 if i % 2 == 0 else -1, **k)
    return "21_バットとボール", [
        Scene("S01", hook(grad((26, 98, 74), (10, 48, 44), (92, 178, 120)), art_batball(), 21, "{ボール}は、いくら？", "合わせて{1,100円}", scale=.80, xy=(540, 830), head="考えた秒数で、答えが変わる", labels=("0秒", "1秒", "3秒", "5秒"),
                         extra=diff_tag,
                         caps=[("バットは", "合計{1,100円}", "バットが{1,000円}高い"), ("ボールは、", "じゃあ、{ボール}は", "{いくら}？")]), se=[("ピロン", 0, .35)]),
        fl(0, ken, [C("{すぐに}答えた", at=0, until="100円", size=108, y=330), C("{100円！}", at="100円", size=170, y=320), K("100円", .35, sub="ボールは", edge=CYAN, **c)], "S03"),
        fl(1, YUI, [C("ユイも、{100円}", at=0, until="少しだけ", size=108, y=330), C("少しだけ", "{引っかかった}けれど", at="少しだけ", size=96), K("100円…？", "100円", sub="ボールは", edge=CYAN, **c)], "S04"),
        fl(2, sho, [C("手を止めた", at=0, until="待てよ", size=108, y=330), C("{待てよ}", at="待てよ", until="それだと", size=170, y=320), C("それだと、合計が", "{1,200円}になる", at="それだと", size=96),
                    K(["ボール 100円", "バット 1,100円"], "それだと", y=1320, size=84, edge=RED)], "S05"),
        fl(3, RIK, [C("{紙に}書いた", at=0, until="答えは", size=108, y=330), C("答えは、{50円}", at="答えは", size=120, y=330), K(["ボール 50円", "バット 1,050円"], "50円", y=1320, size=84, sub="合わせて 1,100円", edge=AMBER)], "S06", se=[("ピコン", "50円", .5)]),
        Scene("S07", bars(("「{100円}」と答えた", "学生の割合"), [(("ハーバード・MIT", "などの名門"), .52 / .85, "半分以上", CYAN, "半分以上"), (("ほかの大学", "（一部）"), .82 / .85, "8割超", AMBER, "8割")],
                          ("出典：カーネマン著『ファスト＆スロー』", "金額は円に置きかえ・4人の秒数はイメージ")),
              [K(["アメリカの", "{大学生}に出すと"], .05, until="ハーバードや", y=800, size=96, tilt=2), K(["ハーバード", "MIT"], "ハーバードや", until="半分以上", y=800, size=130, sub="名門の学生でも…")], se=[("ピコン", "8割", .5)]),
        cta(rooms, lab, "S09", "最初に{100円}と思った？", "正直に、{1〜4}でコメント"),
    ], (BGM, 10.0)


def s22():
    ken, sho, rik = ("13C", .455, .60, .80), ("08U", .655, .60, .80), RIK
    rooms = (ken, YUI, sho, rik)
    lab = ["分割にする", "旅行をやめる", "痛いけど払う", "気づかない"]
    c = dict(y=1330, size=116)
    return "22_急な出費", [
        Scene("S01", hook(grad((70, 78, 100), (30, 36, 54), (150, 164, 190)), art_car(), 22, "車の修理代{6万円}", "今すぐ{払える}？", labels=("300万", "500万", "700万", "1000万")), se=[("ドサッ", 0, .6)]),
        floor(0, ken, [C("カードの{分割}に", "しよう", at=0, size=100), K("分割払い", 0, sub="修理代 6万円", edge=RED, **c)], key="S03"),
        floor(1, YUI, [C("{貯金}はある", at="貯金は", until="でも", size=120, y=330), C("でも、夏の{旅行}は", "やめよう", at="でも", size=96), K("夏の旅行", "夏の", y=1330, size=116, sub="修理代 6万円", edge=CYAN, strike=True)], ask=("どうする？", '修理代 6万円', "夏の"), key="S04"),
        floor(2, sho, [C("{痛い}けど、払える", at="痛いけど", size=104, y=330), K("貯金から", "痛いけど", sub="修理代 6万円", edge=AMBER, **c)], ask=("どうする？", '修理代 6万円', "痛いけど"), key="S05"),
        floor(3, rik, [C("来月の{明細}を", "見るまで…", at="来月の", until="気づかない", size=100), C("{気づかない}", at="気づかない", size=140, y=330), K("カードの明細", "来月の", until="気づかない", y=1330, size=100, sub="来月", edge=(150, 156, 172)), K("あれ、6万円？", "気づかない", y=1330, size=100, sub="来月の明細", edge=(150, 156, 172))], ask=("どうする？", '修理代 6万円', "来月の"), key="S06", se=[("ピコン", "気づかない", .5)]),
        Scene("S07", bars(("約6万円の急な出費", "{すぐ払える}人は？"), [(("現金・貯金・", "カード一括で払う"), .63 / .8, "63%", CYAN, "63パーセント"), (("それ以外", "（分割・借りる…）"), .37 / .8, "37%", AMBER, ("63パーセント", 1.0))],
                          ("37%は、分割や借りて払う人も含む", "米FRB（2025年）400ドルの急な出費"), pics=((ken, 1, ("63パーセント", 1.0)),)),
              [K(["アメリカの", "{中央銀行}が聞いた"], .05, until="約6万円", y=800, size=96, tilt=2), K(["400ドル", "＝{約6万円}"], "約6万円", until="63パーセント", y=800, size=130)], se=[("ピコン", "63パーセント", .5)], pad=.9),
        Scene("S08", over(rooms, lab, [(0, None)]), [C("差は、{性格}じゃない", at=0, until="クッションの", size=100, y=212), C("差は、{クッション}の厚さ", at="クッションの", until="同じ衝撃", size=90, y=212), C("同じ衝撃を", "{どこで}受け止めるか", at="同じ衝撃", size=92, y=172)]),
        cta(rooms, lab, "S09"),
    ], (BGM2, 34.0)


def s23():
    ken, sho = ("12A", .325, .52, .84), ("11C", .725, .52, .76)
    rooms = (ken, YUI, sho, RIK)
    lab = ["家賃の心配が消える", "塾を1つ増やせる", "思ったほど残らない", "何も変わらない"]
    c = dict(y=1330, sub="年収 +100万円")
    return "23_年収が100万上がったら", [
        Scene("S01", hook(grad((92, 58, 150), (36, 24, 84), (190, 120, 200)), art_raise(), 23, "年収が{+100万円}", "幸せは、{増える}？", labels=("300万", "500万", "700万", "1000万")), se=[("ピロン", 0, .35)]),
        floor(0, ken, [C("{家賃の心配}が", "1つ消える", at=0, size=100), K("家賃の心配", 0, until="消える", size=108, edge=(150, 156, 172), **c), Beat(card("家賃の心配", size=108, strike=True, edge=AMBER, **c), "消える", None, "cut")], key="S03"),
        floor(1, YUI, [C("子どもの{塾}を", "1つ増やせる", at="子どもの", size=100), K("塾 +1", "子どもの", size=130, edge=AMBER, **c)], ask=("何が変わる？", "年収 +100万円", "子どもの"), key="S04"),
        floor(2, sho, [C("{税金}で", at="税金で", until="思ったほど", size=130, y=330), C("思ったほど", "{残らない}", at="思ったほど", size=100), K("手取りは…？", "税金で", size=104, edge=CYAN, **c)], ask=("何が変わる？", '年収 +100万円', "税金で"), key="S05"),
        floor(3, RIK, [C("正直…", at="正直", until="何も", size=130, y=330), C("{何も}変わらない", at="何も", size=112, y=330), K("変化なし", "何も", size=120, edge=(150, 156, 172), **c)], ask=("何が変わる？", '年収 +100万円', "何も"), key="S06"),
        Scene("S07", happy(), se=[("シャッ", "多くの人は", .5), ("ピコン", "2割の人", .5)]),
        Scene("S08", over(rooms, lab, [(0, None)]), [C("{お金で消える}悩みは", "どの階にもある", at=0, until="消えない悩みは", size=88, y=172), C("{消えない}悩みは", "お金の外にある", at="消えない悩みは", size=92, y=172)]),
        cta(rooms, lab, "S09"),
    ], (BGM, 14.0)


def happy():
    """年収と幸せの折れ線：まず通説（頭打ち）→ ×→ 多くの人（上がり続ける）→ 一番つらい2割（頭打ち）"""
    x0, x1, y0, y1 = 150, 890, 1330, 690

    def curve(kind):
        pts = []
        for t in np.linspace(0, 1, 60):
            v = {"old": .62 * min(t, .5) / .5 + 0 * t, "up": .14 + .80 * t, "low": -.02 + .34 * min(t, .55) / .55}[kind]
            pts.append((x0 + 20 + (x1 - x0 - 40) * t, y0 - 20 - (y0 - y1 - 20) * v))
        return pts

    def f(u, d, T):
        im = plain_bg((26, 18, 54))(u, d, T)
        b, c, e = (when(T, s) - .05 for s in ("ところが", "多くの人は", "頭打ちになったのは"))
        if u < b:
            cap = ("これまでの{通説}", "幸せは{頭打ち}")
        elif u < c:
            cap = ("ところが…", "{2023年}の研究")
        elif u < e:
            cap = ("多くの人は、幸せも", "{上がり続けていた}")
        else:
            cap = ("頭打ちは、幸せが低い", "{下位 約2割}の人")
        t, x, y = caption(cap, 90, 210)
        im.paste(t, (x, y), t)
        dr = ImageDraw.Draw(im)
        dr.line((x0, y0, x1 + 30, y0), fill=WHITE, width=7)
        dr.line((x0, y0, x0, y1 - 60), fill=WHITE, width=7)
        dr.text((x1 + 20, y0 + 44), "年収 →", font=F(48), fill=WHITE, anchor="rm")
        dr.text((x0 + 26, y1 - 60), "幸せ ↑", font=F(48), fill=WHITE, anchor="lm")

        def line(kind, t0, dur, col, w=16):
            p = ease((u - t0) / dur)
            n = max(2, int(60 * p))
            pts = curve(kind)[:n]
            dr.line(pts, fill=col, width=w, joint="curve")
            q = pts[-1]
            r = 20 + 4 * math.sin(u * 5)
            dr.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=col)
        if u >= .15 and u < c:
            line("old", .15, 1.6, (170, 178, 202) if u < b else (96, 102, 128))
            if u >= b:
                v = ease((u - b) / .2)
                for dx in (-1, 1):                          # 通説に大きな×
                    dr.line((540 - dx * 210 * v, 1080 - 210 * v, 540 + dx * 210 * v, 1080 + 210 * v), fill=RED, width=44)
                if u >= b + 1.0:
                    g, x, y = card(("もう一度", "{調べ直すと}…"), y=1080, size=110, edge=AMBER)
                    im.paste(g, (x, int(y - 100 * (1 - ease((u - b - 1.0) / .2)))), g)
        if u >= c:
            line("up", c, 1.6, AMBER)
            dr.text((x1 - 330, 790), "多くの人", font=F(58), fill=AMBER, anchor="mm", stroke_width=8, stroke_fill=NAVY)
        if u >= e:
            line("low", e, 1.2, CYAN)
            dr.text((x1 - 20, 1230), "幸せが低い約2割", font=F(54), fill=CYAN, anchor="rm", stroke_width=8, stroke_fill=NAVY)
        if u >= b:
            g, x, y = note("米国の働く大人 約3.3万人：世帯年収と幸せの関係", 1480, 40)
            im.paste(g, (x, y), g)
            g, x, y = note("2023年の研究（昇給の後を追ったものではない）", 1562, 36)
            im.paste(g, (x, y), g)
        return im
    return alive(f)


ALL = {35: s35, 21: s21, 36: s36, 22: s22, 37: s37, 23: s23, 38: s38}


def main(args):
    nums = [int(a) for a in args if a.isdigit()] or list(ALL)
    for n in nums:
        folder, scenes, bgm = ALL[n]()
        v = {s.key: CTA for s in scenes if s.key == ("S08" if n > 30 else "S09") and n != 36}
        P.render(HERE / folder, scenes, bgm=bgm, voices=v, rate=1.2 if n == 23 else P.RATE, sheet="--sheet" in args or None)


if __name__ == "__main__":
    main(sys.argv[1:])
