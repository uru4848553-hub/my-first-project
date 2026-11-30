"""長尺第4弾「あなたの年収は何階？データで見る日本の会社員の4つの階」の場面の絵（1920×1080）。

python channel_produce/long/make_long04.py → channel_produce/long/04_年収は何階/media/S01a_絵.png …
数字はすべて国税庁「令和7年分 民間給与実態統計調査」（research/1130_企画決定.md）。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_long01 as L  # noqa: E402
from make_long01 import (AMBER, LINE, LINE_DIM, WHITE, arrow, bldg, canvas, card, desk, floor_room,  # noqa: E402
                         person, save_png, text)

BANDS = ["300万円以下", "300〜500万円", "500〜800万円", "800万円超"]
PCT = ["31.5%", "30.8%", "25.1%", "12.6%"]
NAMES = ["ケンタ", "ユイ", "ショウ", "リク"]
L.INCOMES, L.NAMES = BANDS, NAMES
OUT = HERE / "04_年収は何階" / "media"
SRC = "国税庁「令和7年分 民間給与実態統計調査」"
# 第16表 計（%）：100万以下〜2500万超
HIST = [("〜100", 7.2), ("〜200", 11.3), ("〜300", 13.1), ("〜400", 15.5), ("〜500", 15.3), ("〜600", 11.9),
        ("〜700", 7.8), ("〜800", 5.4), ("〜900", 3.6), ("〜1000", 2.5), ("〜1500", 4.7), ("〜2000", 1.2),
        ("〜2500", 0.3), ("2500超", 0.4)]


def b(d, **kw):
    return bldg(d, labels=BANDS, names=NAMES, **kw)


def src(d):
    """出典は右上に小さく（下の160pxは字幕の場所）"""
    text(d, (1880, 40), SRC, 28, fill=LINE_DIM, anchor="rm")


def tower(show=4, highlight=(), avg=False, note=None):
    def make():
        im, d = canvas()
        x0, x1, base, fh = 560, 1360, 900, 170
        d.polygon([(x0 - 30, base - 4 * fh), (960, base - 4 * fh - 110), (x1 + 30, base - 4 * fh)], outline=LINE, width=5)
        for i in range(4):
            top = base - (i + 1) * fh
            on = i in highlight
            d.rectangle([x0, top, x1, top + fh], outline=AMBER if on else LINE, width=8 if on else 4)
            text(d, (x0 + 40, top + 30), f"{i + 1}F", 30, fill=LINE_DIM)
            if i < show:
                text(d, (x0 + 250, top + fh / 2), BANDS[i], 46, fill=AMBER if on else WHITE)
                text(d, (x1 - 130, top + fh / 2), PCT[i], 56, fill=AMBER if on else WHITE)
        d.line([(480, base), (1440, base)], fill=WHITE, width=6)
        if avg:
            y = base - fh - fh * 0.935
            for x in range(500, 1420, 40):
                d.line([(x, y), (x + 22, y)], fill=AMBER, width=6)
            text(d, (1460, y), "平均 487万円", 46, fill=AMBER, anchor="lm")
        if note:
            text(d, (300, 500), note, 56, fill=AMBER)
        src(d)
        return im
    return make


def hist(highlight=(), avg=True, title="年収の分布（会社員5,163万人）"):
    def make():
        im, d = canvas()
        text(d, (960, 110), title, 48, fill=WHITE)
        x0, base, bw = 170, 800, 112
        for k, (lab, v) in enumerate(HIST):
            x = x0 + k * bw
            h = v * 36
            d.rectangle([x, base - h, x + bw - 18, base], fill=AMBER if k in highlight else LINE)
            text(d, (x + (bw - 18) / 2, base + 30), lab, 26, fill=WHITE)
            text(d, (x + (bw - 18) / 2, base - h - 26), f"{v}", 26, fill=WHITE)
        d.line([(150, base), (1780, base)], fill=WHITE, width=4)
        text(d, (960, base + 70), "年収（万円）", 32, fill=LINE_DIM)
        if avg:
            x = x0 + 4 * bw + (487 - 400) / 100 * bw
            for y in range(240, base, 36):
                d.line([(x, y), (x, y + 20)], fill=AMBER, width=5)
            text(d, (x + 20, 250), "平均 487万円", 40, fill=AMBER, anchor="lm")
        src(d)
        return im
    return make


def big_numbers():
    im, d = canvas()
    text(d, (960, 250), "1年を通して働いた会社員", 48, fill=LINE)
    text(d, (960, 420), "5,163万人", 150, fill=WHITE)
    text(d, (960, 640), "平均の年収", 48, fill=LINE)
    text(d, (960, 780), "487万円", 130, fill=AMBER)
    src(d)
    return im


def quiz():
    im, d = canvas()
    text(d, (960, 180), "1問", 60, fill=AMBER)
    text(d, (960, 320), "4階（年収800万円超）の会社員は、全体の何％？", 54, fill=WHITE)
    for k, opt in enumerate(["約5%", "約13%", "約25%"]):
        x = 500 + k * 460
        d.rectangle([x - 190, 470, x + 190, 690], outline=LINE, width=6)
        text(d, (x, 580), opt, 72, fill=WHITE)
    text(d, (960, 860), "画面を止めて、考えてみてほしい", 40, fill=LINE_DIM)
    return im


def stats_bars(title, items, unit=1.0, note=None):
    """横棒（ラベル・値・色）"""
    def make():
        im, d = canvas()
        text(d, (960, 120), title, 50, fill=WHITE)
        for k, (lab, v, col) in enumerate(items):
            y = 330 + k * 190
            text(d, (620, y), lab, 46, fill=WHITE, anchor="rm")
            d.rectangle([660, y - 50, 660 + v * unit, y + 50], fill=col)
            text(d, (680 + v * unit, y), f"{v}万円", 52, fill=col, anchor="lm")
        if note:
            text(d, (960, 840), note, 42, fill=AMBER)
        src(d)
        return im
    return make


def bonus():
    im, d = canvas()
    text(d, (960, 120), "年収の中身（株式会社・平均）", 50, fill=WHITE)
    rows = [("資本金2,000万円未満", 380, 36), ("資本金10億円以上", 533, 159)]
    for k, (lab, kyu, sho) in enumerate(rows):
        y = 380 + k * 260
        text(d, (600, y), lab, 44, fill=WHITE, anchor="rm")
        d.rectangle([640, y - 60, 640 + kyu * 1.25, y + 60], fill=LINE)
        d.rectangle([640 + kyu * 1.25, y - 60, 640 + (kyu + sho) * 1.25, y + 60], fill=AMBER)
        text(d, (640 + kyu * 0.625, y), f"給料・手当 {kyu}万", 36, fill=(10, 20, 46))
        text(d, (660 + (kyu + sho) * 1.25, y), f"ボーナス {sho}万", 44, fill=AMBER, anchor="lm")
    text(d, (960, 820), "ボーナスの差は4倍以上", 56, fill=AMBER)
    src(d)
    return im


def room_scene(floor, sub, label):
    def draw(d, box):
        person(d, 420, box[3] - 6, h=360, color=AMBER)
        d.rounded_rectangle([1100, 360, 1600, 560], radius=20, outline=AMBER, width=6)
        text(d, (1350, 420), "年収", 44, fill=WHITE)
        text(d, (1350, 500), label, 64, fill=AMBER)
    return floor_room(floor, sub, draw)


def first_floor_people():
    im, d = canvas()
    text(d, (960, 150), "1階に住む人は、ばらばら", 52, fill=WHITE)
    for k, lab in enumerate(["パート・アルバイト", "契約社員", "子育てと両立", "働き始めたばかり"]):
        x = 330 + k * 420
        person(d, x, 760, h=330, color=LINE if k % 2 else AMBER, width=5)
        text(d, (x, 840), lab, 42, fill=WHITE)
    return im


def strength(floor, misread, power):
    def make():
        im, d = canvas()
        b(d, highlight=[floor], x=220, w=420)
        text(d, (1300, 330), "ほかの階からは", 40, fill=LINE_DIM)
        text(d, (1300, 410), f"「{misread}」", 54, fill=WHITE)
        arrow(d, (1300, 470), (1300, 560), color=AMBER, width=6)
        text(d, (1300, 620), f"{NAMES[floor]}の強み", 40, fill=LINE_DIM)
        text(d, (1300, 700), power, 58, fill=AMBER)
        return im
    return make


def fourth_floor():
    im, d = canvas()
    text(d, (960, 150), "4階：800万円超", 56, fill=WHITE)
    d.rectangle([360, 300, 1560, 520], outline=LINE, width=6)
    text(d, (960, 410), "約650万人（12.6%）", 64, fill=WHITE)
    d.rectangle([360, 580, 960, 800], outline=AMBER, width=6)
    text(d, (660, 650), "うち1,000万円超", 44, fill=AMBER)
    text(d, (660, 740), "約340万人（6.6%）", 50, fill=AMBER)
    src(d)
    return im


def age_tenure():
    return stats_bars("4階は、年齢と勤続年数でも決まりやすい（男性・平均）",
                      [("男性 全体", 597, LINE), ("55〜59歳", 734, AMBER), ("勤続30〜34年", 838, AMBER)], unit=1.2)


def factors(title, items, amber_last=False):
    def make():
        im, d = canvas()
        text(d, (960, 140), title, 52, fill=WHITE)
        for k, lab in enumerate(items):
            x = 260 + (k % 3) * 700
            y = 360 + (k // 3) * 260
            d.rectangle([x - 200, y - 80, x + 200, y + 80], outline=AMBER, width=6)
            text(d, (x, y), lab, 46, fill=WHITE)
        return im
    return make


def gender():
    return stats_bars("階を分けていたもの：性別も", [("男性", 597, LINE), ("女性", 342, AMBER)], unit=1.4)


def stairs():
    im, d = canvas()
    floors = b(d, highlight=[0, 1, 2], x=300, w=440)
    for i in range(3):
        a, top, bb, bot = floors[i]
        x, y = bb - 100, bot
        step = (bot - top) / 5
        for k in range(5):
            d.line([(x, y), (x + 20, y), (x + 20, y - step)], fill=AMBER, width=4)
            x, y = x + 20, y - step
    for k, lab in enumerate(["ケンタ：資格を取る", "ユイ：会社を移る", "ショウ：専門を深める"]):
        text(d, (1380, 360 + k * 130), lab, 50, fill=WHITE)
    text(d, (1380, 800), "このビルには、階段がある", 52, fill=AMBER)
    return im


def ask(line1, line2):
    def make():
        im, d = canvas()
        b(d, x=340, w=460, poses=["look_up", "stand", "stand", "look_down"])
        text(d, (1380, 440), line1, 56, fill=WHITE)
        text(d, (1380, 550), line2, 56, fill=AMBER)
        return im
    return make


SCENES = {
    "S01a": big_numbers,
    "S01b": hist(highlight=(3,)),
    "S01c": ask("5,163万人を", "4階建てのビルに"),
    "S02a": tower(show=4),
    "S02b": quiz,
    "S02c": tower(show=2, highlight=(0, 1)),
    "S02d": tower(show=4, highlight=(2, 3), note="8人に1人"),
    "S02e": tower(show=4, highlight=(0, 1), avg=True, note="6割超"),
    "S03a": room_scene(0, "倉庫・契約社員", "280万円"),
    "S03b": first_floor_people,
    "S03c": stats_bars("働き方で分けると（平均）", [("正社員", 559, LINE), ("正社員以外", 210, AMBER)], unit=1.6),
    "S03d": stats_bars("業種で分けると（平均）", [("全体", 487, LINE), ("宿泊・飲食サービス", 276, AMBER)], unit=1.6,
                       note="一番低い業種"),
    "S03e": strength(0, "努力が足りない？", "社会を止めずに動かす現場の力"),
    "S04a": room_scene(1, "事務の主任", "450万円"),
    "S04b": hist(highlight=(3, 4), title="一番人が多いのは、300万円台と400万円台"),
    "S04c": card("", ["自分は普通。", "それは統計の上でも正しい"], amber=(1,), size=84),
    "S04d": tower(show=4, highlight=(0, 1), avg=True, note="6割超が500万円以下"),
    "S04e": strength(1, "目立たない？", "普通の毎日を崩さずに続ける力"),
    "S05a": room_scene(2, "大きなメーカーの係長", "700万円"),
    "S05b": card("2階と3階を分けるもの", ["会社の大きさ"], amber=(0,), size=110),
    "S05c": stats_bars("会社の大きさ（株式会社・平均）", [("資本金2,000万円未満", 416, LINE), ("資本金10億円以上", 692, AMBER)],
                       unit=1.3),
    "S05d": bonus,
    "S05e": card("", ["どの大きさの会社にいるかで、", "毎年の冬に差がつく"], amber=(1,), size=80),
    "S05f": strength(2, "恵まれている？", "大きな仕組みで仕事を進める力"),
    "S06a": room_scene(3, "設備会社の部長", "1,100万円"),
    "S06b": fourth_floor,
    "S06c": age_tenure(),
    "S06d": stats_bars("業種で分けると（平均）", [("電気・ガス・水道", 854, AMBER), ("宿泊・飲食サービス", 276, LINE)],
                       unit=1.2, note="一番高い業種と、一番低い業種"),
    "S06e": strength(3, "楽をしている？", "長く続けて信頼を積み上げる力"),
    "S07a": tower(show=4),
    "S07b": factors("階を分けていたもの", ["正社員かどうか", "業種", "会社の大きさ", "続けた年数", "性別"]),
    "S07c": card("", ["同じように頑張っていても、", "立っている場所で階が変わる"], amber=(1,), size=80),
    "S07d": card("", ["今の階は、その人の値打ちではなく", "立っている場所の地図"], amber=(1,), size=76),
    "S08a": card("", ["階は、", "変えられないのか"], amber=(1,), size=96),
    "S08b": factors("多くは「場所」だった（場所は変えやすい）", ["業種", "会社の大きさ", "働き方"]),
    "S08c": stairs,
    "S09a": ask("5,163万人のビルで", "あなたは、何階？"),
    "S09b": ask("あなたの隣の階には", "誰が住んでいる？"),
    "S10": L.s11,
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    for key, fn in SCENES.items():
        save_png(fn(), OUT / f"{key}_絵.png")
    print("ok:", len(SCENES), "枚 →", OUT)


if __name__ == "__main__":
    main()
