"""ショート39〜61 の部品（2026-12-30）。1コマ目は模型の写真、調査は「写真をぼかした地」か方眼の上に描く。"""
import math
from functools import lru_cache

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import floor_parts as P
from floor_parts import AMBER, CYAN, F, H, INK, NAVY, RED, W, WHITE, Beat, Scene, blueprint, caption, card, ease, fit, floor_tag, note, plain, when
from make_shorts_0102to0108 import BGM, BGM2, DOUKI, INC, ROLE, STAFF, C, K, alive, chips, cta, over, series  # noqa: F401

GRAY = (150, 156, 172)
MONEY = ("300万", "500万", "700万", "1000万")

# 縦長の部屋：顔の位置（横, 縦）。最後のビルで顔のあたりを切り抜くのに使う
FACE = {"ken1": (.71, .47), "ken2": (.50, .43), "ken3": (.40, .53), "ken4": (.55, .45), "yui1": (.65, .41), "yui2": (.40, .43), "yui3": (.50, .44), "yui4": (.40, .48),
        "sho1": (.55, .40), "sho2": (.58, .53), "sho3": (.48, .45), "sho4": (.36, .47), "rik1": (.58, .37), "rik2": (.36, .37), "rik3": (.50, .43), "rik4": (.57, .35),
        "min1": (.50, .43), "min2": (.68, .40), "min3": (.50, .41), "min4": (.51, .41), "aoi1": (.62, .42), "aoi2": (.55, .43), "aoi3": (.66, .43), "aoi4": (.45, .43),
        "jun1": (.50, .31), "jun2": (.56, .30), "jun3": (.42, .40), "jun4": (.66, .36)}
P.FACE.update(FACE)


LOW = {"jun1", "jun2", "jun4", "rik1", "rik2", "rik4"}      # 顔が高い写真は、少し下げて字幕が髪にかからないようにする


def room(k, cx=.5, cy=None, hf=.95, light=1.0):
    return (k, cx, cy or (.40 if k in LOW else .45), hf, light)


# ---------------------------------------------------------------- 1コマ目
def hook(no, l1, l2, labels=None, head=None, extra=None, size=104, y=272, caps=None, cy=.5, hf=.93, cx=.5, foot=None):
    """模型の写真に、問いの2行。0秒目から全部そろっている。foot＝番号札のない回の、下の一言"""
    src = P.room(f"hook{no}", cx, cy, hf)

    def f(u, d, T):
        im = P.drift(src, u, d)
        series(im, no)
        if extra:
            extra(im, u, d, T)
        if labels:
            chips(im, u, labels, head=head)
        if foot and u > .5:
            g, x, yy = card(foot, y=1470, size=84, tilt=-2)
            im.paste(g, (x, int(yy - 90 * (1 - ease((u - .5) / .2)))), g)
        two = (l1, l2)
        for at, a, b in (caps or []):
            if u >= when(T, at) - .04:
                two = (a, b)
        t, x_, y_ = caption(two, size, y, 1000)
        im.paste(t, (x_, y_), t)
        return im
    return f


# ---------------------------------------------------------------- 1つの階
def floor(i, bg, caps, cards=(), inc=True, ask=None, key=None, se=(), tag=None):
    """caps＝[(行のタプル, 出る言葉, 消える言葉, 大きさ)]、cards＝[(文字, 出る言葉, 消える言葉, 縁の色, 上の小さな文字, 打ち消し)]"""
    who, job = (DOUKI, INC) if inc else (STAFF, ROLE)
    beats = [Beat(floor_tag(i, who[i], tag or job[i]), 0, None, "cut")]
    if ask:
        beats.append(Beat(card(ask[0], y=1330, size=104, sub=ask[1], edge=GRAY, tilt=2), .10, ask[2], "drop"))
    for ls, at, until, size in caps:
        ls = (ls,) if isinstance(ls, str) else ls
        beats.append(C(*ls, at=at, until=until, size=size, y=330 if len(ls) == 1 else 300))
    for c in cards:
        t, at, until, edge, sub, strike = (tuple(c) + (None,) * 6)[:6]
        beats.append(K(t, at, until, y=1330, size=112 if isinstance(t, str) else 88, edge=edge or AMBER, sub=sub, strike=bool(strike)))
    return Scene(key or f"S0{i + 2}", bg, beats, move=True, way=1 if i % 2 == 0 else -1, se=list(se))


# ---------------------------------------------------------------- 図の地
@lru_cache(None)
def dim(key, k=.34, blur=10, cy=.5, hf=.93):
    """1コマ目の写真をぼかして暗くした地。文字と図が読める"""
    im = P.room(key, .5, cy, hf, 1.0, False, W, H, 1.0).filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Brightness(im).enhance(k)
    return Image.blend(im, Image.new("RGB", im.size, (10, 20, 46)), .35)


def ground(bg):
    return blueprint(bg) if isinstance(bg, tuple) else dim(bg) if bg else blueprint()


def sources(im, src, y=1528):
    for k, s in enumerate((src,) if isinstance(src, str) else src or ()):
        g, x, yy = note(s, y + k * 78, 38)
        im.paste(g, (x, yy), g)


def drop(im, g, u, t0, dy=110):
    """札を上から落とす"""
    if u >= t0:
        p, x, y = g
        im.paste(p, (x, int(y - dy * (1 - ease((u - t0) / .2)) + (4 * math.sin(u * 2.1) if u > t0 + .2 else 0))), p)


def titles(im, caps, u, T, size=84, y=200):
    now = None
    for at, ls in caps:
        if u >= when(T, at) - .04:
            now = ls
    if now:
        t, x, yy = caption(tuple(now), size, y)
        im.paste(t, (x, yy), t)


def bars(bg, caps, items, src, cards=(), y0=1385, hmax=700, x0=110, x1=970, gapline=None):
    """items：[(ラベルの行, 高さ0〜1, 表示, 色, 出る言葉)]。出る言葉が -1 なら最初から立っている、None なら「？」のまま"""
    base = ground(bg)

    def f(u, d, T):
        im = base.copy()
        dr = ImageDraw.Draw(im)
        dr.line((x0 - 40, y0, x1 + 40, y0), fill=WHITE, width=7)
        gap = (x1 - x0) / len(items)
        tops = []
        for k, (lab, v, shown, col, at) in enumerate(items):
            cx = x0 + gap * (k + .5)
            for q, s in enumerate(lab):
                dr.text((cx, y0 + 38 + q * 54), s, font=F(fit(s, 50, gap - 12)), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=NAVY)
            t0 = 1e9 if at is None else when(T, at) - .05
            w = min(gap * .29, 150)
            if u < t0:
                top = y0 - hmax * .42
                o = int(u * 60) % 34
                for yy in range(int(top), y0 - 40, 34):
                    for xx in (cx - w, cx + w):
                        dr.line((xx, yy + o, xx, yy + o + 18), fill=(130, 158, 210), width=6)
                dr.line((cx - w, top, cx + w, top), fill=(130, 158, 210), width=6)
                dr.text((cx, y0 - hmax * .20 + 14 * math.sin(u * 5 + k)), "？", font=F(140), fill=col, anchor="mm", stroke_width=8, stroke_fill=NAVY)
                tops.append(None)
                continue
            p = ease((u - t0) / .5)
            top = y0 - hmax * v * p - 4
            tops.append(top if p > .98 else None)
            dr.rectangle((cx - w, top, cx + w, y0 - 4), fill=col)
            dr.rectangle((cx - w, top, cx - w + 14, y0 - 4), fill=tuple(min(255, c + 46) for c in col))
            ls = (shown,) if isinstance(shown, str) else shown
            below = 0
            for s in reversed(ls):
                z = fit(s, 112 if len(items) < 3 else 88, gap - (46 if len(items) < 3 else 14))
                dr.text((cx, top - 10 - z * .5 - below), s, font=F(int(z * (1 + .025 * math.sin(u * 4)))), fill=col, anchor="mm", stroke_width=10, stroke_fill=NAVY)
                below += z * 1.05
        if gapline:
            a, b, s, at = gapline
            t0 = when(T, at) - .05
            if u >= t0 and tops[a] and tops[b]:
                lo = max(tops[a], tops[b])                      # 低いほうの棒の上に、差の札を置く
                xa = x0 + gap * ((a if tops[a] == lo else b) + .5)
                drop(im, card(s, x=int(xa), y=int((lo + y0) / 2), size=78, edge=RED, tilt=-3, max_w=440), u, t0, 60)
        for t, at, until, kw in cards:
            t0 = when(T, at) - .04
            if t0 <= u < (1e9 if until is None else when(T, until) - .04):
                drop(im, card(tuple(t) if isinstance(t, list) else t, **kw), u, t0)
        sources(im, src)
        titles(im, caps, u, T)
        return im
    return alive(f, .035)


def rows(bg, caps, items, src, y=560, step=236, h=196, size=92):
    """上から順に積む計算の行。items：[(左の文字, 右の値, 出る言葉, 色)]。最後の行だけ大きく"""
    base = ground(bg)

    def f(u, d, T):
        im = base.copy()
        dr = ImageDraw.Draw(im)
        for k, (a, b, at, col) in enumerate(items):
            t0 = when(T, at) - .05
            if u < t0:
                continue
            q = ease((u - t0) / .24)
            yy = y + k * step + int(60 * (1 - q))
            last = k == len(items) - 1
            g = int(5 * math.sin(u * 4)) if last else 0
            dr.rounded_rectangle((70 - g, yy - g, 1010 + g, yy + h + g), 26, fill=(250, 247, 238), outline=col, width=12 if last else 7)
            dr.text((112, yy + h / 2), a, font=F(za := fit(a, 52, 380)), fill=(84, 88, 104), anchor="lm")
            room_b = 968 - 112 - 34 - dr.textlength(a, font=F(za))
            dr.text((968, yy + h / 2), plain(b), font=F(fit(b, size, room_b)), fill=RED if "{" in b else INK, anchor="rm")
            if k:
                dr.polygon([(510, yy - 34), (570, yy - 34), (540, yy - 6)], fill=WHITE)
        sources(im, src)
        titles(im, caps, u, T)
        return im
    return alive(f, .035)


def person(dr, cx, cy, s, col):
    dr.ellipse((cx - s * .24, cy - s * .5, cx + s * .24, cy - s * .02), fill=col)
    dr.pieslice((cx - s * .42, cy + .04 * s, cx + s * .42, cy + s * .96), 180, 360, fill=col)


def people(bg, caps, n, cols, on, at, src, col=AMBER, size=None, cards=(), off=(74, 92, 134), y=620, h=720):
    """人の形を n 人並べ、声に合わせて on 人を光らせる"""
    base = ground(bg)
    nr = -(-n // cols)
    s = size or min(900 / cols, h / nr) * .84

    def f(u, d, T):
        im = base.copy()
        dr = ImageDraw.Draw(im)
        t0 = when(T, at) - .05
        lit = 0 if u < t0 else int(on * ease((u - t0) / .7) + .5)
        cw, ch = 900 / cols, h / nr
        for k in range(n):
            hot = k < lit
            person(dr, 90 + cw * (k % cols + .5), y + ch * (k // cols + .5) + (4 * math.sin(u * 5 + k) if hot else 0), s, col if hot else off)
        for t, a, b, kw in cards:
            t1 = when(T, a) - .04
            if t1 <= u < (1e9 if b is None else when(T, b) - .04):
                drop(im, card(tuple(t) if isinstance(t, list) else t, **kw), u, t1)
        sources(im, src)
        titles(im, caps, u, T)
        return im
    return alive(f, .035)


def big(bg, caps, val, at, src, sub=None, cards=(), wait="？", col=AMBER, y=860, size=230):
    """大きな数字を1つ。答えの前は「？」が揺れる"""
    base = ground(bg)

    def f(u, d, T):
        im = base.copy()
        dr = ImageDraw.Draw(im)
        t0 = when(T, at) - .05
        dr.rounded_rectangle((70, y - 220, 1010, y + 200), 34, fill=(250, 248, 240), outline=col, width=12)
        if sub:
            dr.text((540, y - 140), sub, font=F(fit(sub, 58, 860)), fill=(110, 112, 122), anchor="mm")
        s = val if u >= t0 else wait
        z = fit(s, size, 860)
        z = int(z * (1 + .10 * max(0, 1 - (u - t0) / .2))) if u >= t0 else int(z * (1 + .05 * math.sin(u * 5)))
        dr.text((540, y + (36 if sub else -10)), s, font=F(z), fill=RED if u >= t0 else (150, 150, 160), anchor="mm")
        for t, a, b, kw in cards:
            t1 = when(T, a) - .04
            if t1 <= u < (1e9 if b is None else when(T, b) - .04):
                drop(im, card(tuple(t) if isinstance(t, list) else t, **kw), u, t1)
        sources(im, src)
        titles(im, caps, u, T)
        return im
    return alive(f, .035)


def verdict(bg, title, items, src=None, h=360, y=520):
    """言い切り：条件 → 答え。items：[(条件, 条件が出る言葉, 答え, 答えが出る言葉, 色)]。title は1組か、[(言葉, 行)]"""
    caps = title if isinstance(title, list) else [(0, title)]

    def f(u, d, T):
        im = dim(bg, .5, 6).copy() if isinstance(bg, str) else ground(bg).copy()
        dr = ImageDraw.Draw(im)
        for k, (a, ta, b, tb, col) in enumerate(items):
            t0, t1 = when(T, ta) - .05, when(T, tb) - .05
            if u < t0:
                continue
            yy = y + k * (h + 60) + int(70 * (1 - ease((u - t0) / .22)))
            hot = u >= t1
            dr.rounded_rectangle((60, yy, 1020, yy + h), 30, fill=(250, 247, 238) if hot else (22, 34, 66), outline=col, width=12)
            dr.text((540, yy + 84), a, font=F(fit(a, 64, 880)), fill=(84, 88, 104) if hot else WHITE, anchor="mm")
            dr.line((120, yy + 146, 960, yy + 146), fill=col, width=5)
            if hot:
                z = fit(b, 116, 880)
                s = z * (1 + .12 * max(0, 1 - (u - t1) / .18) + .012 * math.sin(u * 4))
                dr.text((540, yy + 246), plain(b), font=F(int(s)), fill=RED if "{" in b else INK, anchor="mm")
            else:
                dr.text((540, yy + 246 + 8 * math.sin(u * 5)), "？", font=F(120), fill=col, anchor="mm")
        if src:
            sources(im, src)
        titles(im, caps, u, T)
        return im
    return alive(f, .03)


def cta2(key, bg, q, one, two, a1, a2, last="コメントで"):
    """最後の2択：大きな1と2"""
    def f(u, d, T):
        im = dim(bg, .5, 6).copy()
        dr = ImageDraw.Draw(im)
        for k, (s, at, col) in enumerate(((one, a1, AMBER), (two, a2, CYAN))):
            t0 = when(T, at) - .05 if not isinstance(at, (int, float)) else at
            on = u >= t0
            yy = 560 + k * 440
            q_ = ease((u - t0) / .2) if on else 0
            pul = int(8 * math.sin(u * 6)) if u >= when(T, last) and int(u * 2.4) % 2 == k else 0
            dr.rounded_rectangle((60 - pul, yy - pul, 1020 + pul, yy + 380 + pul), 34, fill=(16, 28, 58), outline=col if on else (90, 100, 130), width=12)
            dr.ellipse((96, yy + 80, 316, yy + 300), fill=col if on else (90, 100, 130))
            dr.text((206, yy + 186), str(k + 1), font=F(int(170 * (.8 + .2 * q_))), fill=NAVY, anchor="mm")
            ls = (s,) if isinstance(s, str) else s
            for n, t in enumerate(ls):
                dr.text((350, yy + 190 + (n - (len(ls) - 1) / 2) * 104), t, font=F(fit(t, 88, 640)), fill=WHITE if on else (150, 158, 184), anchor="lm")
        titles(im, [(0, q), (last, (q[0], "{数字1つ}でコメント"))], u, T, 92)
        return im
    return Scene(key, alive(f, .03), se=[("ピコン", a1, .4), ("ピコン", a2, .4)])


def fig(key, bg, se=(), pad=.45, beats=()):
    return Scene(key, bg, list(beats), se=list(se), pad=pad)
