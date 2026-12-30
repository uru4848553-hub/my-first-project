"""ショート39〜61 の部品（2026-12-30）。1コマ目は模型の写真、調査は「写真をぼかした地」か方眼の上に描く。"""
import math
import re
from functools import lru_cache

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import floor_parts as P
from floor_parts import AMBER, CYAN, F, H, INK, NAVY, RED, W, WHITE, Beat, Scene, blueprint, caption, card, ease, fit, floor_tag, plain, when
from make_shorts_0102to0108 import BGM, BGM2, DOUKI, INC, ROLE, STAFF, C, alive, cta as _cta, over, series  # noqa: F401

GRAY = (150, 156, 172)
XC, XR = 480, 900          # スマホの右のボタン（x>900・y950〜1650）に字がかからないように、下の部品は左へ寄せる


def card(lines, x=XC, **k):
    return P.card(lines, x=x, **k)


def K(lines, at=0, until=None, **k):
    return Beat(card(tuple(lines) if isinstance(lines, list) else lines, **k), at, until, "drop")


def chips(im, u, labels, t0=.55, y=1392, head=None):
    """1コマ目の2拍目：4つの階の「？」の札（右のボタンを避けて 900 まで）"""
    d = ImageDraw.Draw(im)
    for k, lab in enumerate(labels):
        v = u - t0 - k * .22
        if v < 0:
            continue
        cx, cy = 158 + k * 212, y + 80 + int(40 * (1 - ease(v / .18))) + int(5 * math.sin(u * 4 + k))
        d.rounded_rectangle((cx - 98, cy - 82, cx + 98, cy + 82), 20, fill=(8, 16, 36), outline=AMBER, width=6)
        z = 48
        while F(z).getlength(lab) > 180:
            z -= 1
        d.text((cx, cy - 42), lab, font=F(z), fill=WHITE, anchor="mm")
        d.text((cx, cy + 30), "？", font=F(80), fill=AMBER, anchor="mm")


MONEY = ("年収300万", "年収500万", "年収700万", "年収1000万")

# 縦長の部屋：顔の位置（横, 縦）。最後のビルで顔のあたりを切り抜くのに使う
FACE = {"ken1": (.71, .47), "ken2": (.50, .43), "ken3": (.40, .53), "ken4": (.55, .45), "yui1": (.65, .41), "yui2": (.40, .43), "yui3": (.50, .44), "yui4": (.40, .48), "yui5": (.60, .43),
        "sho1": (.55, .40), "sho2": (.58, .53), "sho3": (.48, .45), "sho4": (.36, .47), "rik1": (.58, .37), "rik2": (.36, .37), "rik3": (.50, .43), "rik4": (.57, .35),
        "min1": (.50, .43), "min2": (.68, .40), "min3": (.50, .41), "min4": (.51, .41), "aoi1": (.62, .42), "aoi2": (.55, .43), "aoi3": (.66, .43), "aoi4": (.45, .43),
        "jun1": (.50, .31), "jun2": (.56, .30), "jun3": (.42, .40), "jun4": (.66, .36)}
P.FACE.update(FACE)
P.MIN_SHOW = 1.7
TAK = {"tak1": ("08U", .655, .60, .80), "tak2": ("14J", .40, .46, .92)}      # 前に作ったタクヤの写真を、図の上でも使う
FACE.update(sho2=(.55, .45), sho5=(.36, .38), sho6=(.36, .20), sho7=(.50, .29), tak4=(.47, .24), tak5=(.51, .35))
FACE.update(tak1=(.5, .42), tak2=(.5, .42))
P.FACE.update({k: v for k, v in FACE.items() if k not in TAK})


LOW = {"jun1", "jun2", "jun4", "rik1", "rik2", "rik4"}      # 顔が高い写真は、少し下げて字幕が髪にかからないようにする


def room(k, cx=.5, cy=None, hf=.95, light=1.0, flip=False):
    return (k, cx, cy or (.40 if k in LOW else .45), hf, light, flip)


# ---------------------------------------------------------------- 1コマ目
def hook(no, l1, l2, labels=None, head=None, extra=None, size=104, y=272, caps=None, cy=.5, hf=.93, cx=.5, foot=None, footy=1470, punch=.93, flip=False, wide=False):
    """模型の写真に、問いの2行。0秒目から全部そろっている。foot＝番号札のない回の、下の一言"""
    key = f"hook{no}" + ("w" if wide else "")          # wide＝右を足した写真（主役を左へ寄せる。hook_pad.py）
    src = P.room(key, cx, cy, hf, 1.0, flip)
    near = P.room(key, cx, cy, hf * punch, 1.0, flip)          # 2秒目に、ぐっと寄る

    def f(u, d, T):
        im = P.drift(src if u < 1.9 else near, u, d)
        series(im, no)
        if extra:
            extra(im, u, d, T)
        if labels:
            chips(im, u, labels, head=head)
        if foot and u > .5:
            g, x, yy = card(foot, y=footy, size=84, tilt=-2)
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
# 図の場面でも、1コマ目の模型を上に残す（暗い地に札だけが続かないように）。数字は写真の中で見せたい所の高さ（0〜1）
SUBJ = {39: .52, 40: .52, 41: .56, 42: .36, 43: .60, 44: .47, 45: .42, 46: .52, 47: .47, 48: .43, 49: .46, 50: .67, 51: .50, 52: .58, 53: .44, 54: .66, 55: .72, 56: .60, 57: .50, 58: .57, 59: .42, 60: .44, 61: .53}


# 図の後ろの写真：場面が進むごとに替える（1場面で前半・後半の2枚）。同じ写真が続くと退屈になるため
BANDS = {
    39: "hook39 sho4 rik1 hook39", 40: "jun1 hook40 jun4 hook40 jun2 hook40 jun1 hook40 jun4 hook40 hook40 jun2", 41: "hook41 aoi1 min1 hook41",
    42: "aoi3 min2 jun2 aoi4", 43: "hook43 aoi1 aoi4 tak1 aoi2 hook43 aoi3 hook43 hook43 aoi4", 44: "hook44 aoi2 min1 tak4", 45: "hook45 min3 jun1 hook45",
    46: "hook46 yui1 hook46 rik4", 47: "hook47 aoi3 jun4 hook47", 48: "hook48 ken2 rik2 hook48", 49: "hook49 sho2 sho1 hook49", 50: "hook50 yui4 rik4 hook50",
    51: "hook51 sho3 sho3 hook51", 52: "ken3 hook52 yui2 hook52 hook52 ken2 ken3 yui2 hook52 hook52", 53: "hook53 yui1 ken3 hook53", 54: "hook54 sho2 hook54 min4",
    55: "ken4 hook55 ken2 hook55 ken4 hook55 ken3 hook55 ken1 ken3 hook55 ken2", 56: "hook56 jun2 ken4 hook56 jun4 hook56 jun1 hook56 hook56 jun4",
    57: "hook57 min1 jun3 hook57 tak5 hook57 min2 hook57 min4 hook57 hook57 min1", 58: "hook58 ken3 yui5 hook58", 59: "hook59 aoi1 min3 hook59",
    60: "hook60 jun2 jun1 hook60 jun4 hook60 jun3 hook60 hook60 jun1", 61: "hook61 sho4 rik2 hook61"}
_used = {}


def pick(bg):
    """この場面で使う写真2枚（場面を組む順に取り出す）"""
    if not isinstance(bg, str):
        return bg
    n = int(bg[4:])
    ks = BANDS[n].split()
    i = _used.get(n, 0)
    _used[n] = i + 2
    return ks[i % len(ks)], ks[(i + 1) % len(ks)]


@lru_cache(8)
def dim(key, full=False):
    """上：模型の写真（くっきり）、下：紺の地に溶ける。full＝図が出る前の、写真を大きく見せる形"""
    im = P.room(*TAK[key], over=1) if key in TAK else P.photo(key)
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    face = SUBJ[int(key[4:])] if key.startswith("hook") else FACE[key][1]
    top = int((700 if key.startswith("hook") else 610) - face * im.height)      # 人の顔が大きい写真は上へ（あごが札に隠れないように）
    end = top + im.height
    if top > 0:                                              # 上が足りないときは、上の端をのばしてつなぐ
        lay = Image.new("RGB", (W, H), (9, 17, 38))
        lay.paste(im.crop((0, 0, W, 40)).resize((W, top + 2)).filter(ImageFilter.GaussianBlur(30)), (0, 0))
    else:
        lay = Image.new("RGB", (W, H), (9, 17, 38))
    lay.paste(im, (0, top))
    low = (lambda y: (1 - .55 * min(1, max(0, (y - 1250) / 400))) * min(1, max(0, (end - y) / 260))) if full else (lambda y: min(1, max(0, (960 - y) / 170)))
    m = Image.new("L", (1, H))
    m.putdata([int(255 * (.30 + .64 * min(1, max(0, (y - 360) / 160))) * low(y)) for y in range(H)])
    out = Image.new("RGB", (W, H), (9, 17, 38))
    out.paste(lay, (0, 0), m.resize((W, H)))
    return out


def ground(bg, u=0.0, d=9.0, t=0.0):
    """図の地。t＝図が出はじめる秒（それまでは写真を大きく見せる）。後半は2枚目の写真へ替わる"""
    if not (isinstance(bg, tuple) and bg and isinstance(bg[0], str)):
        return blueprint(bg) if bg else blueprint()
    cut = max(d * .52, t + 1.2)
    a = 0 if d < 5 or u < cut else ease((u - cut) / .25)
    k = bg[1] if a > 0 else bg[0]
    p = 1 if t <= 0 else ease((u - t) / .35) if u > t else 0
    im = dim(k) if p >= 1 else dim(k, True) if p <= 0 else Image.blend(dim(k, True), dim(k), p)
    if 0 < a < 1:
        im = Image.blend(dim(bg[0]) if p >= 1 else dim(bg[0], True), im, a)
    return im.copy()


def begin(T, ats, lead=1.6):
    """図を出しはじめる秒：最初の数字を言う少し前。はじめから立っている棒があれば 0"""
    ts = [when(T, a) for a in ats if a is not None]
    t = min(ts) - lead if ts else 0
    return min(t, 2.0) if t > .9 else 0


def pill(im, s, col=AMBER):
    """題の上の札：何をくらべた数字か（小さな注記だけにしない）、調査ではなく見方だと分かる言葉"""
    d = ImageDraw.Draw(im)
    z = fit(s, 56, 900)
    w = F(z).getlength(s) + 52
    d.rounded_rectangle((540 - w / 2, 120, 540 + w / 2, 206), 14, fill=(9, 17, 38), outline=col, width=5)
    d.text((540, 163), s, font=F(z), fill=col, anchor="mm")


def sources(im, src, y=1428, u=0, T=None):
    src = [src] if isinstance(src, str) else list(src or ())
    for s in src:
        if s.startswith("^") and "|" in s:                       # ^言葉|文：その言葉を言ったときから出す
            at, s = s[1:].split("|")
            if u >= when(T, at) - .04:
                pill(im, s, CYAN)
        elif s.startswith("^"):
            pill(im, s[1:])
    for k, s in enumerate(s for s in src if not s.startswith("^")):
        z = 42
        while F(z).getlength(s) > 830:
            z -= 1
        yy = y + k * 70
        d = ImageDraw.Draw(im)
        d.text((XC, yy + 34), s, font=F(z), fill=(214, 224, 240), anchor="mm", stroke_width=5, stroke_fill=(9, 17, 38))


def drop(im, g, u, t0, dy=110):
    """札を上から落とす"""
    if u >= t0:
        p, x, y = g
        im.paste(p, (x, int(y - dy * (1 - ease((u - t0) / .2)) + (4 * math.sin(u * 2.1) if u > t0 + .2 else 0))), p)


def hide(s, u, T):
    """まだ声が言っていない数字は「？」にしておく（字幕が答えを先に言わないように）"""
    def f(m):
        try:
            if m[0] == "1日":
                return m[0]
            t = when(T, m[1].replace(",", "") + m[2].replace("%", "パーセント"))
        except (Exception, SystemExit):
            return m[0]
        return m[0] if u >= t - .05 else "？" + m[2]
    return re.sub(r"([0-9][0-9,.]*)(万円|円|歳|日|%|割)", f, s)


def titles(im, caps, u, T, size=84, y=212):
    now = None
    for at, ls in caps:
        if u >= when(T, at) - .04:
            now = ls if at == 0 else [hide(s, u, T) for s in ls]
    if now:
        t, x, yy = caption(tuple(now), size, y)
        im.paste(t, (x, yy), t)


def bars(bg, caps, items, src, cards=(), y0=1306, hmax=450, x0=80, x1=880, gapline=None, emph=()):
    """emph＝ラベルを色の板で目立たせる棒の番号。items：[(ラベルの行, 高さ0〜1, 表示, 色, 出る言葉)]。出る言葉が -1 なら最初から立っている、None なら「？」のまま"""
    bg = pick(bg)

    def f(u, d, T):
        tb = begin(T, [q[4] for q in items])
        im = ground(bg, u, d, tb)
        dr = ImageDraw.Draw(im)
        if u < tb:
            titles(im, caps, u, T)
            return im
        dr.line((x0 - 20, y0, x1 + 20, y0), fill=WHITE, width=7)
        gap = (x1 - x0) / len(items)
        tops = []
        for k, (lab, v, shown, col, at) in enumerate(items):
            cx = x0 + gap * (k + .5)
            hot = k in emph
            if hot:
                g = 5 * abs(math.sin(u * 3.4)) if u < 2.4 else 0
                dr.rounded_rectangle((cx - gap * .5 + 14 - g, y0 + 6 - g, cx + gap * .5 - 14 + g, y0 + 10 + len(lab) * 50 + g), 18, fill=col)
            for q, s in enumerate(lab):
                dr.text((cx, y0 + (33 if hot else 36) + q * 50), s, font=F(fit(s, 50 if hot else 48, gap - (52 if hot else 12))), fill=NAVY if hot else WHITE, anchor="mm", stroke_width=0 if hot else 6, stroke_fill=NAVY)
            t0 = 1e9 if at is None else when(T, at) - .05
            w = min(gap * .29, 150)
            if u < t0:
                top = y0 - hmax * .5          # 答えの前は、全部同じ高さの枠（伸び縮みさせると本当の値に見える。Astra）
                dr.rectangle((cx - w, top, cx + w, y0 - 4), fill=tuple(int(c * (.24 + .10 * math.sin(u * 5 + k * 2)) + b * .7) for c, b in zip(col, (9, 17, 38))))
                o = int(u * 60) % 34
                for yy in range(int(top), y0 - 40, 34):
                    for xx in (cx - w, cx + w):
                        dr.line((xx, yy + o, xx, yy + o + 18), fill=(130, 158, 210), width=6)
                dr.line((cx - w, top, cx + w, top), fill=(130, 158, 210), width=6)
                dr.text((cx, (top + y0) / 2), "？", font=F(int(116 + 16 * math.sin(u * 5 + k * 2))), fill=col, anchor="mm", stroke_width=8, stroke_fill=NAVY)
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
                lo = max(tops[a], tops[b])                      # 低いほうの棒の数字の上に、差の札を置く（棒は隠さない）
                xa = x0 + gap * ((a if tops[a] == lo else b) + .5)
                drop(im, card(s, x=int(xa), y=int(lo - 205), size=78, edge=RED, tilt=-3, max_w=300 if len(items) < 3 else 230), u, t0, 60)
        for t, at, until, kw in cards:
            t0 = when(T, at) - .04
            if t0 <= u < (1e9 if until is None else when(T, until) - .04):
                drop(im, card(tuple(t) if isinstance(t, list) else t, **kw), u, t0)
        sources(im, src, u=u, T=T)
        titles(im, caps, u, T)
        return im
    return alive(f, .035)


def shade(im, box, a):
    """終わった札を暗くする"""
    box = tuple(int(v) for v in box)
    im.paste(Image.blend(im.crop(box), Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (9, 17, 38)), a), box[:2])


def switch(f1, at, f2):
    """at の言葉から、別の図に切り替える（前の図を残さない）"""
    return lambda u, d, T: f1(u, d, T) if u < when(T, at) - .04 else f2(u, d, T)


def shot(key, caps, cards=(), flip=False):
    """写真を大きく見せて、字幕と札を出す"""
    def f(u, d, T):
        im = P.drift(P.room(key, .5, .40, 1.25, 1.0, flip), u, d)
        for t, at, kw in cards:
            t0 = when(T, at) - .04
            if u >= t0:
                drop(im, card(tuple(t) if isinstance(t, list) else t, **kw), u, t0)
        titles(im, caps, u, T, 96, 300)
        return im
    return f


def rows(bg, caps, items, src, y=890, step=186, h=152, size=88, cards=(), arrow=True, focus=False):
    """上から順に積む計算の行。items：[(左の文字, 右の値, 出る言葉, 色)]。最後の行だけ大きく"""
    bg = pick(bg)

    def f(u, d, T):
        tb = begin(T, [q[2] for q in items], 1.3)
        im = ground(bg, u, d, tb)
        dr = ImageDraw.Draw(im)
        if u < tb:
            titles(im, caps, u, T)
            return im
        for k, (a, b, at, col) in enumerate(items):
            t0 = when(T, at) - .05
            if u < t0:                                          # 声が来る前の行は、暗い枠と「？」で先に見せておく
                if u >= t0 - 1.5:
                    yy = y + k * step
                    dr.rounded_rectangle((60, yy, XR, yy + h), 26, fill=(20, 32, 62), outline=(96, 112, 150), width=6)
                    dr.text((100, yy + h / 2), a, font=F(fit(a, 52, 400)), fill=(176, 188, 214), anchor="lm")
                    dr.text((XR - 60, yy + h / 2 + 6 * math.sin(u * 5 + k)), "？", font=F(96), fill=col, anchor="rm")
                continue
            q = ease((u - t0) / .24)
            yy = y + k * step + int(40 * (1 - q))
            last = k == len(items) - 1
            g = int(5 * math.sin(u * 4)) if last else 0
            dr.rounded_rectangle((60 - g, yy - g, XR + g, yy + h + g), 26, fill=(250, 247, 238), outline=col, width=12 if last else 7)
            dr.text((100, yy + h / 2), a, font=F(za := fit(a, 52, 380)), fill=(84, 88, 104), anchor="lm")
            room_b = XR - 40 - 100 - 30 - dr.textlength(a, font=F(za))
            dr.text((XR - 40, yy + h / 2), plain(b), font=F(fit(b, size, room_b)), fill=RED if "{" in b else INK, anchor="rm")
            nxt = when(T, items[k + 1][2]) - .05 if focus and k + 1 < len(items) else 1e9
            if u >= nxt:                                        # 次の段に進んだら、前の段は暗くする
                shade(im, (54, yy - 6, XR + 6, yy + h + 6), .5 * ease((u - nxt) / .25))
                dr = ImageDraw.Draw(im)
            if k and arrow:
                dr.polygon([(450, yy - 30), (510, yy - 30), (480, yy - 4)], fill=WHITE)
        for t, at, until, kw in cards:
            t0 = when(T, at) - .04
            if u >= t0:
                drop(im, card(t, **kw), u, t0)
        sources(im, src, u=u, T=T)
        titles(im, caps, u, T)
        return im
    return alive(f, .035)


def person(dr, cx, cy, s, col):
    dr.ellipse((cx - s * .24, cy - s * .5, cx + s * .24, cy - s * .02), fill=col)
    dr.pieslice((cx - s * .42, cy + .04 * s, cx + s * .42, cy + s * .96), 180, 360, fill=col)


def people(bg, caps, n, cols, on, at, src, col=AMBER, size=None, cards=(), off=(74, 92, 134), y=890, h=500, pair=False, clear=None):
    """pair＝1つを「上司と部下」の2人組で描く。人の形を n 人並べ、声に合わせて on 人を光らせる"""
    bg = pick(bg)
    nr = -(-n // cols)
    s = size or min(840 / cols, h / nr) * .84

    def f(u, d, T):
        tb = begin(T, [at] + [c[1] for c in cards], 2.4)
        im = ground(bg, u, d, tb)
        dr = ImageDraw.Draw(im)
        if u < tb:
            titles(im, caps, u, T)
            return im
        t0 = when(T, at) - .05
        lit = 0 if u < t0 else int(on * ease((u - t0) / .7) + .5)
        cw, ch = 840 / cols, h / nr
        for k in range(0 if clear and u >= when(T, clear) - .04 else n):      # clear の言葉を言ったら、人の形を消す（次の話と混ざらないように）
            hot = k < lit
            px, py = 60 + cw * (k % cols + .5), y + ch * (k // cols + .5) + (4 * math.sin(u * 5 + k) if hot else 0)
            if pair:
                person(dr, px - s * .31, py - s * .10, s * .74, col if hot else off)
                person(dr, px + s * .31, py + s * .10, s * .74, WHITE if hot else (52, 68, 106))
                dr.line((px - s * .5, py + s * .52, px + s * .5, py + s * .52), fill=col if hot else off, width=8)
            else:
                person(dr, px, py, s, col if hot else off)
        for t, a, b, kw in cards:
            t1 = when(T, a) - .04
            if t1 <= u < (1e9 if b is None else when(T, b) - .04):
                drop(im, card(tuple(t) if isinstance(t, list) else t, **kw), u, t1)
        sources(im, src, u=u, T=T)
        titles(im, caps, u, T)
        return im
    return alive(f, .035)


def big(bg, caps, val, at, src, sub=None, cards=(), wait="？", col=AMBER, y=1100, size=210):
    """大きな数字を1つ。答えの前は「？」が揺れる"""
    bg = pick(bg)

    def f(u, d, T):
        im = ground(bg, u, d)
        dr = ImageDraw.Draw(im)
        t0 = when(T, at) - .05
        dr.rounded_rectangle((60, y - 200, XR, y + 180), 34, fill=(250, 248, 240), outline=col, width=12)
        if sub:
            dr.text((XC, y - 130), sub, font=F(fit(sub, 58, 780)), fill=(110, 112, 122), anchor="mm")
        s = val if u >= t0 else wait
        z = fit(s, size, 760)
        z = int(z * (1 + .10 * max(0, 1 - (u - t0) / .2))) if u >= t0 else int(z * (1 + .05 * math.sin(u * 5)))
        dr.text((XC, y + (36 if sub else -10)), s, font=F(z), fill=RED if u >= t0 else (150, 150, 160), anchor="mm")
        for t, a, b, kw in cards:
            t1 = when(T, a) - .04
            if t1 <= u < (1e9 if b is None else when(T, b) - .04):
                drop(im, card(tuple(t) if isinstance(t, list) else t, **kw), u, t1)
        sources(im, src, u=u, T=T)
        titles(im, caps, u, T)
        return im
    return alive(f, .035)


def cta(rooms, labels, key, **k):
    """最後のビル。右のボタンに札がかからないように、絵だけ左へ寄せる"""
    sc = _cta(rooms, labels, key, **k)
    g, n = sc.bg, 44

    def f(u, d, T):
        im = g(u, d, T)
        out = Image.new("RGB", im.size)
        out.paste(im, (-n, 0))
        out.paste(im.crop((W - n, 0, W, H)), (W - n, 0))
        return out
    sc.bg = f
    return sc


def verdict(bg, title, items, src=None, h=270, y=880, warn=()):
    """言い切り：条件 → 答え。items：[(条件, 条件が出る言葉, 答え, 答えが出る言葉, 色)]。title は1組か、[(言葉, 行)]"""
    caps = title if isinstance(title, list) else [(0, title)]
    bg = pick(bg)

    def f(u, d, T):
        im = ground(bg, u, d)
        dr = ImageDraw.Draw(im)
        for k, (a, ta, b, tb, col) in enumerate(items):
            t0, t1 = when(T, ta) - .05, when(T, tb) - .05
            if u < t0:
                continue
            yy = y + k * (h + 34) + int(50 * (1 - ease((u - t0) / .22)))
            hot = u >= t1
            dr.rounded_rectangle((60, yy, XR, yy + h), 30, fill=(250, 247, 238) if hot else (22, 34, 66), outline=col, width=12)
            dr.text((XC, yy + 62), a, font=F(fit(a, 58, 780)), fill=(84, 88, 104) if hot else WHITE, anchor="mm")
            dr.line((110, yy + 112, 850, yy + 112), fill=col, width=5)
            if hot:
                z = fit(b, 108, 770)
                s = z * (1 + .12 * max(0, 1 - (u - t1) / .18) + .012 * math.sin(u * 4))
                dr.text((XC, yy + 190), plain(b), font=F(int(s)), fill=RED if "{" in b else INK, anchor="mm")
            else:
                dr.text((XC, yy + 190 + 6 * math.sin(u * 5)), "？", font=F(104), fill=col, anchor="mm")
            nxt = when(T, items[k + 1][1]) - .05 if k + 1 < len(items) else 1e9
            if u >= nxt:                                        # 次の条件に進んだら、前の札は少し暗くする
                shade(im, (50, yy - 8, XR + 10, yy + h + 8), .34 * ease((u - nxt) / .25))
                dr = ImageDraw.Draw(im)
        if warn and u >= when(T, items[0][3]):
            for q, s in enumerate(warn):
                dr.text((XC, 1512 + q * 66), plain(s), font=F(fit(s, 56, 820)), fill=AMBER, anchor="mm", stroke_width=6, stroke_fill=NAVY)
        if src:
            sources(im, src, 1470, u, T)
        titles(im, caps, u, T)
        pill(im, "ここからは、数字をもとにした見方", CYAN)
        return im
    return alive(f, .03)


def cta2(key, bg, q, one, two, a1, a2, last="コメントで", c1=AMBER, c2=CYAN):
    """最後の2択：大きな1と2"""
    bg = pick(bg)

    def f(u, d, T):
        im = ground(bg, u, d)
        dr = ImageDraw.Draw(im)
        for k, (s, at, col) in enumerate(((one, a1, c1), (two, a2, c2))):
            t0 = when(T, at) - .05 if not isinstance(at, (int, float)) else at
            on = u >= t0
            yy = 880 + k * 304
            q_ = ease((u - t0) / .2) if on else 0
            pul = int(8 * math.sin(u * 6)) if u >= when(T, last) and int(u * 2.4) % 2 == k else 0
            dr.rounded_rectangle((60 - pul, yy - pul, XR + pul, yy + 270 + pul), 34, fill=(16, 28, 58), outline=col if on else (90, 100, 130), width=12)
            dr.ellipse((92, yy + 42, 278, yy + 228), fill=col if on else (90, 100, 130))
            dr.text((185, yy + 135), str(k + 1), font=F(int(146 * (.8 + .2 * q_))), fill=NAVY, anchor="mm")
            ls = (s,) if isinstance(s, str) else s
            for n, t in enumerate(ls):
                dr.text((312, yy + 137 + (n - (len(ls) - 1) / 2) * 96), t, font=F(fit(t, 82, 550)), fill=WHITE if on else (150, 158, 184), anchor="lm")
        titles(im, [(0, q), (last, (q[0], "{数字1つ}でコメント"))], u, T, 92)
        return im
    return Scene(key, alive(f, .03), se=[("ピコン", a1, .4), ("ピコン", a2, .4)])


def fig(key, bg, se=(), pad=.45, beats=()):
    return Scene(key, bg, list(beats), se=list(se), pad=pad)
