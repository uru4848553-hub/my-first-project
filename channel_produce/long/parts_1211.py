"""長尺第5・6弾（2026-12-11）で使う絵の部品（1920×1080）。make_long01.py の部品の上に作る。
人物の名前と階のラベルは set_cast() で切り替える。"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_long01 as L  # noqa: E402
from make_long01 import (AMBER, LINE, LINE_DIM, NAVY, WHITE, arrow, big, bubble, building, canvas,  # noqa: E402
                         heading, person, save_png, text)

CAST = {"labels": L.INCOMES, "names": L.NAMES}


def set_cast(labels, names):
    CAST["labels"], CAST["names"] = labels, names
    L.INCOMES, L.NAMES = labels, names


def bldg(d, **kw):
    return L.bldg(d, labels=CAST["labels"], names=CAST["names"], **kw)


def card(head, lines, amber=(), size=84, sub=None):
    return L.card(head, lines, amber=amber, size=size, sub=sub)


def reason(n, l1, l2):
    return L.reason(n, l1, l2)


def strength(floor, misread, power):
    def make():
        im, d = canvas()
        bldg(d, highlight=[floor], x=220, w=420)
        text(d, (1300, 330), "ほかの階からは", 40, fill=LINE_DIM)
        text(d, (1300, 410), f"「{misread}」", 54, fill=WHITE)
        arrow(d, (1300, 470), (1300, 560), color=AMBER, width=6)
        text(d, (1300, 620), f"{CAST['names'][floor]}の強み", 40, fill=LINE_DIM)
        text(d, (1300, 700), power, 64, fill=AMBER)
        return im
    return make


def tower(highlight=None, head=None, side=None):
    """ビル全体。side: [(階, 文字)] を右に出す"""
    def make():
        im, d = canvas()
        floors = bldg(d, highlight=highlight, x=300 if side else 700, w=480 if side else 520)
        if head:
            heading(d, head, y=110, color=WHITE)
        for i, s in side or []:
            a, top, b, bot = floors[i]
            on = highlight is not None and i in highlight
            text(d, (1240, (top + bot) / 2), s, 50, fill=AMBER if on else WHITE, anchor="lm")
        return im
    return make


def room_say(floor, sub, say, lines=(), color=AMBER, pose="stand"):
    """1つの階の部屋。人物＋吹き出し＋右側の小さな文字"""
    def make():
        im, d = canvas()
        box = L.room(d, floor, sub)
        person(d, 520, box[3] - 8, h=420, color=AMBER, pose=pose, width=6)
        if say:
            size = 50
            while size > 34 and L.bp.font(size).getlength(say) > 900:
                size -= 2
            bubble(d, (700, 260, 1680, 420), say, size, tail=(620, 470))
        for k, s in enumerate(lines):
            text(d, (1200, 560 + k * 100), s, 60 if k == 0 else 48, fill=color if k == 0 else WHITE)
        return im
    return make


def research(title, year, draw):
    return L.research(title, year, draw)


def bars(items, base=820, top=260, x0=420, x1=1500, label_size=44):
    """items: [(ラベル, 0〜1, 表示, 色)]"""
    def draw(d):
        n = len(items)
        gap = (x1 - x0) / n
        for k, (lab, v, shown, col) in enumerate(items):
            x = x0 + gap * (k + 0.5)
            h = v * (base - top - 80)
            d.rectangle([x - gap * 0.28, base - h, x + gap * 0.28, base], fill=col)
            for j, part in enumerate(lab.split("\n")):
                text(d, (x, base + 45 + j * (label_size + 8)), part, label_size, fill=WHITE)
            if shown:
                text(d, (x, base - h - 50), shown, 60, fill=col)
        d.line([(x0 - 60, base), (x1 + 60, base)], fill=WHITE, width=4)
    return draw


def count_people(n_total, n_hit, label_hit, label_rest, per_row=10):
    """n_total 人のうち n_hit 人をアンバーで"""
    def draw(d):
        rows = (n_total + per_row - 1) // per_row
        for k in range(n_total):
            r, c = divmod(k, per_row)
            x = 960 - (per_row - 1) * 65 + c * 130
            y = 330 + r * 150 + (4 - rows) * 40
            person(d, x, y + 110, h=110, color=AMBER if k < n_hit else LINE_DIM, width=4)
        text(d, (700, 900), label_hit, 46, fill=AMBER)
        text(d, (1240, 900), label_rest, 46, fill=LINE_DIM)
    return draw


def big_number(head, num, sub=None, color=AMBER):
    def make():
        im, d = canvas()
        heading(d, head)
        text(d, (960, 470), num, 200, fill=color)
        if sub:
            text(d, (960, 720), sub, 50, fill=WHITE)
        return im
    return make


def half_half(title, left, right):
    def make():
        im, d = canvas()
        text(d, (960, 260), title, 66, fill=WHITE)
        d.rectangle([420, 420, 900, 700], outline=AMBER, width=6)
        text(d, (660, 520), "半分は", 56, fill=WHITE)
        text(d, (660, 620), left, 64, fill=AMBER)
        d.rectangle([1020, 420, 1500, 700], outline=LINE, width=6)
        text(d, (1260, 520), "半分は", 56, fill=WHITE)
        text(d, (1260, 620), right, 64, fill=LINE)
        return im
    return make


def quiz(q, choices):
    def make():
        im, d = canvas()
        text(d, (960, 150), "ここで、1問", 46, fill=AMBER)
        big(d, q, y=320, size=64)
        for k, c in enumerate(choices):
            y = 560 + k * 110
            d.rounded_rectangle([460, y - 45, 1460, y + 45], radius=14, outline=LINE, width=4)
            text(d, (520, y), "ABC"[k], 48, fill=AMBER, anchor="lm")
            text(d, (980, y), c, 46, fill=WHITE)
        text(d, (960, 900), "画面を止めて、考えてみてほしい", 36, fill=LINE_DIM)
        return im
    return make


def ending():
    im, d = canvas()
    building(d, 820, 260, 280, 420, highlight=[2], width=5)
    text(d, (960, 780), "人生の断面図", 90, fill=WHITE)
    text(d, (960, 870), "次の図面を描いて、お待ちしています", 40, fill=LINE)
    return im


def save_all(scenes, out):
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    for key, fn in scenes.items():
        save_png(fn(), out / f"{key}_絵.png")
    print("ok:", len(scenes), "枚 →", out)
