"""長尺第8弾「同じ転職の誘い」を書き出す（全部の場面を模型の写真・Seedance の上に作る）。

python channel_produce/long/make_long08.py              → 08_同じ転職の誘い/完成.mp4（全部）
python channel_produce/long/make_long08.py S05b S07c    → その場面だけ作り直して、つなぎ直す
python channel_produce/long/make_long08.py --sheet      → 確認用の一覧（/tmp/sheet_*.jpg）
ダイチ＝からし色（アンバー）、レン＝青（シアン）。写真は seedance_src/A〜P.jpg、動画は同名の .mp4
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
from core.script import parse_script  # noqa: E402
import photo_render as R  # noqa: E402

FOLDER = HERE / "08_同じ転職の誘い"
WHITE, AMBER, CYAN, GREY = (255, 255, 255, 255), (255, 186, 48, 255), (128, 208, 255, 255), (196, 206, 222, 255)
NAVY = (8, 16, 36, 255)
F = R.font


# 読ませるために かな書きにした言葉を、字幕だけ元の表記に戻す
R.SHOW.update({"にせんにじゅうごねん": "2025年", "あのよる": "あの夜", "おちついたら": "落ち着いたら", "はんとしご": "半年後", "はんとし": "半年", "そとでも": "外でも", "そとの世界": "外の世界", "からのまま": "空のまま", "変える、が出た人は、変えない、": "「変える」が出た人は、「変えない」"})


# ---------- 文字の部品 ----------
def T(*items, box=None):
    """items: (x, y, 文字, 大きさ, 色[, anchor])。box=(x0,y0,x1,y1) で暗い板を敷く"""
    im, d = R.layer()
    if box:
        d.rounded_rectangle(box, 26, fill=(8, 16, 36, 205))
    for it in items:
        x, y, s, size, col = it[:5]
        d.text((x, y), s, font=F(size), fill=col, anchor=it[5] if len(it) > 5 else "mm", stroke_width=max(4, size // 13), stroke_fill=NAVY)
    return im


def tag(s, col=AMBER):
    """左上の札：いつ・誰"""
    im, d = R.layer()
    w = F(50).getlength(s)
    d.rounded_rectangle((60, 50, 60 + w + 76, 138), 14, fill=(8, 16, 36, 225))
    d.rectangle((60, 50, 74, 138), fill=col)
    d.text((104, 94), s, font=F(50), fill=WHITE, anchor="lm")
    return im


def name(x, y, s, sub, col):
    """人の近くに置く名札"""
    im, d = R.layer()
    w = max(F(58).getlength(s), F(44).getlength(sub)) + 60
    d.rounded_rectangle((x - w / 2, y - 72, x + w / 2, y + 72), 18, fill=(8, 16, 36, 225), outline=col, width=5)
    d.text((x, y - 28), s, font=F(58), fill=col, anchor="mm")
    d.text((x, y + 38), sub, font=F(44), fill=WHITE, anchor="mm")
    return im


def say(x, y, lines, tip, size=58):
    """声に出したセリフ（白い吹き出し、しっぽは話す人へ）"""
    im, d = R.layer()
    lines = [lines] if isinstance(lines, str) else lines
    w = max(F(size).getlength(s) for s in lines) / 2 + 48
    h = len(lines) * size * 1.35 / 2 + 26
    if tip:       # tip=None は、画面にいない誰かの声
        dx = max(-w + 60, min(w - 60, tip[0] - x))
        edge = y + h - 4 if tip[1] > y else y - h + 4
        d.polygon([(x + dx * .7 - 32, edge), (x + dx * .7 + 32, edge), tip], fill=(255, 255, 255, 245))
    d.rounded_rectangle((x - w, y - h, x + w, y + h), 34, fill=(255, 255, 255, 245))
    for i, s in enumerate(lines):
        d.text((x, y + (i - (len(lines) - 1) / 2) * size * 1.35), s, font=F(size), fill=(12, 22, 48, 255), anchor="mm")
    return im


def think(x, y, lines, tip, col=CYAN, size=56):
    """心の声（暗い丸い板＋小さな丸）"""
    im, d = R.layer()
    lines = [lines] if isinstance(lines, str) else lines
    w = max(F(size).getlength(s) for s in lines) / 2 + 56
    h = len(lines) * size * 1.35 / 2 + 30
    d.rounded_rectangle((x - w, y - h, x + w, y + h), 60, fill=(8, 16, 36, 225), outline=col, width=5)
    for k, r in ((.35, 17), (.7, 11)):
        ey = y + h if tip[1] > y else y - h
        px, py = x + (tip[0] - x) * (0.5 + k / 2), ey + (tip[1] - ey) * k
        d.ellipse((px - r, py - r, px + r, py + r), fill=(8, 16, 36, 225), outline=col, width=4)
    for i, s in enumerate(lines):
        d.text((x, y + (i - (len(lines) - 1) / 2) * size * 1.35), s, font=F(size), fill=WHITE, anchor="mm")
    return im


def phone(x, y, who, state, col=CYAN, btn=(60, 190, 110, 255)):
    im, d = R.layer()
    d.rounded_rectangle((x - 170, y - 320, x + 170, y + 320), 46, fill=(14, 22, 44, 250), outline=(210, 220, 235, 255), width=8)
    d.ellipse((x - 74, y - 215, x + 74, y - 67), fill=(34, 52, 92, 255), outline=col, width=5)
    d.text((x, y - 141), who[0], font=F(72), fill=col, anchor="mm")
    d.text((x, y + 5), who, font=F(60), fill=WHITE, anchor="mm")
    d.text((x, y + 80), state, font=F(38), fill=GREY, anchor="mm")
    d.ellipse((x - 58, y + 150, x + 58, y + 266), fill=btn)
    d.arc((x - 30, y + 182, x + 30, y + 240), 200, 340, fill=WHITE, width=12)
    return im


def merge(*ims):
    out = ims[0].copy()
    for im in ims[1:]:
        out.alpha_composite(im)
    return out


def choice(y=430):
    im, d = R.layer()
    for x, n, s, col in ((640, "1", "移る", AMBER), (1280, "2", "残る", CYAN)):
        d.ellipse((x - 115, y - 115, x + 115, y + 115), fill=(8, 16, 36, 225), outline=col, width=11)
        d.text((x, y - 4), n, font=F(140), fill=col, anchor="mm")
        d.text((x, y + 190), s, font=F(84), fill=WHITE, anchor="mm", stroke_width=7, stroke_fill=NAVY)
    return im


# 調査の帯グラフ（厚労省の実際の割合：増えた44.9・変わらない24.6・減った27.4、残りは不詳）
def bar(x0, w, col, label, pct):
    im, d = R.layer()
    d.rectangle((x0, 420, x0 + w, 580), fill=col)
    d.text((x0 + w / 2, 372), label, font=F(56), fill=WHITE, anchor="mm", stroke_width=5, stroke_fill=NAVY)
    d.text((x0 + w / 2, 500), pct, font=F(90), fill=(10, 18, 40, 255), anchor="mm")
    return im


def bar_base():
    im, d = R.layer()
    d.rounded_rectangle((150, 120, 1770, 740), 30, fill=(8, 16, 36, 205))
    d.text((960, 190), "40代前半で会社を移った人の、移る前と後の給料", font=F(68), fill=WHITE, anchor="mm", stroke_width=5, stroke_fill=NAVY)
    d.rectangle((210, 420, 1710, 580), fill=(70, 84, 112, 255))
    d.text((210 + 1500 * .572, 500), "変わらない ほか", font=F(44), fill=GREY, anchor="mm")
    d.text((960, 690), "厚生労働省「令和7年 雇用動向調査」40〜44歳", font=F(46), fill=GREY, anchor="mm", stroke_width=4, stroke_fill=NAVY)
    return im


def money_axis():
    im, d = R.layer()
    d.rounded_rectangle((180, 90, 1740, 830), 30, fill=(8, 16, 36, 215))
    d.text((960, 160), "2人の年収（物語の数字。退職金は入れていない）", font=F(50), fill=GREY, anchor="mm")
    for x, s in ((420, "移った年"), (1250, "50歳")):
        d.line((x, 240, x, 700), fill=(80, 96, 130, 255), width=4)
        d.text((x, 750), s, font=F(48), fill=GREY, anchor="mm")
    return im


DV = [750, 750, 755, 760, 765, 770, 780, 790, 795, 800]
RV = [650, 660, 670, 690, 705, 720, 735, 750, 760, 770]


def money_line(vals, col, label, dy=0):
    im, d = R.layer()
    pts = [(420 + 830 * i / 9, 690 - (v - 620) * 2.3) for i, v in enumerate(vals)]
    d.line(pts, fill=col, width=14, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - 15, p[1] - 15, p[0] + 15, p[1] + 15), fill=col)
    d.text((pts[0][0] - 30, pts[0][1]), f"{vals[0]}万", font=F(48), fill=col, anchor="rm")
    d.text((pts[-1][0] + 36, pts[-1][1] + dy), label, font=F(54), fill=col, anchor="lm")
    return im


FULL = (0.5, 0.5, 1.0)
RESEARCH = "Groysberg, Lee & Nanda（2008）アメリカの証券アナリスト"
COIN = "Levitt（2021）アメリカの経済学者の実験"

SCENES = {
    "S01a": dict(shots=[dict(src="B", z=(.42, .5, 1.12, .41, .5, 1.16)), dict(src="B", at="100万円", ss=2.2, z=(.33, .45, 1.9, .33, .43, 2.1)), dict(src="B", at="なのに", ss=0, z=(.66, .38, 1.5, .62, .42, 1.3)), dict(src="B", at="40歳の男", ss=0, z=(.38, .52, 1.35, .37, .52, 1.45)), dict(src="B", at="辞めた会社", ss=1.5, z=(.64, .40, 1.5, .67, .36, 2.3))],
                 ov=[dict(png=T((90, 90, "転職して、年収", 72, WHITE, "lm"), (90, 200, "+100万円", 128, AMBER, "lm")), at=0, until="なのに"),
                     dict(png=T((960, 130, "なのに、半年後", 92, WHITE)), at="なのに", until="辞めた会社"),
                     dict(png=T((90, 140, "辞めた会社を、見上げる男", 84, WHITE, "lm")), at="辞めた会社")]),
    "S01b": dict(shots=[dict(src="C", ss=.5, z=(.58, .5, 1.05, .62, .5, 1.3)), dict(src="C", at="転職サイト", ss=4, z=(.62, .48, 1.6, .62, .48, 1.8))],
                 ov=[dict(png=T((90, 130, "その窓の中", 84, WHITE, "lm")), at=0),
                     dict(png=T((90, 240, "同期も、転職サイトを見ていた", 70, CYAN, "lm")), at="転職サイト")]),
    "S01c": dict(shots=[dict(src="K", z=(.45, .5, 1.05, .45, .5, 1.12))],
                 ov=[dict(png=name(200, 270, "ダイチ", "移った", AMBER), at=0), dict(png=name(1760, 280, "レン", "残った", CYAN), at="残ったレン"),
                     dict(png=T((960, 110, "誘われたのは、同じ会社", 84, WHITE)), at="2人が誘われた")]),
    "S01d": dict(shots=[dict(src="T", sp=.6, z=(.5, .5, 1.0, .46, .5, 1.12))], ov=[dict(png=T((330, 160, "10年後", 130, AMBER)), at=0)]),

    "S02a": dict(shots=[dict(src="A", z=(.5, .5, 1.0, .5, .5, 1.12)), dict(src="A", at="ダイチと", z=(.39, .5, 1.8, .41, .5, 1.9)), dict(src="A", at="22歳から", z=(.64, .5, 1.8, .62, .5, 1.9)),
                        dict(src="A", at="図面を", z=(.45, .66, 2.2, .55, .66, 2.2)), dict(src="A", at="年収は", z=(.51, .5, 1.25, .51, .5, 1.35))],
                 ov=[dict(png=tag("前の年の秋｜工作機械の会社・設計部", WHITE), at=.2, until="ダイチと"),
                     dict(png=T((960, 130, "となりの席で、18年", 88, WHITE)), at="22歳から", until="図面を"),
                     dict(png=T((960, 130, "年収は、2人とも 650万円", 88, WHITE)), at="年収は")]),
    "S02b": dict(shots=[dict(src="A", z=(.5, .5, 1.0, .5, .5, 1.1), dark=.18), dict(src="A", at="仕事は", z=(.5, .52, 1.35, .5, .52, 1.45), dark=.1)],
                 ov=[dict(png=T((960, 130, "ロボットの会社から、同じ誘い", 72, WHITE)), at=0, until="仕事は"),
                     dict(png=T((610, 270, "650万円", 100, WHITE), (900, 270, "→", 100, WHITE)), at="年収750", until="仕事は"),
                     dict(png=T((1230, 270, "750万円", 130, AMBER)), at="年収750", until="仕事は"),
                     dict(png=T((960, 150, "仕事は、同じ設計", 90, WHITE)), at="仕事は")]),
    "S02c": dict(shots=[dict(src="D", ss=0, z=(.5, .5, 1.0, .46, .5, 1.12), dark=.35)],
                 ov=[dict(png=bar_base(), at=0), dict(png=bar(210, 1500 * .449, AMBER, "増えた", "44.9%"), at="給料が増えた"),
                     dict(png=bar(210 + 1500 * .726, 1500 * .274, CYAN, "減った", "27.4%"), at="減った人")]),
    "S02d": dict(shots=[dict(src="A", z=(.5, .5, 1.0, .5, .5, 1.12), dark=.45)],
                 ov=[dict(png=T((960, 170, "あなたなら、どうする？", 104, WHITE)), at=0), dict(png=choice(520), at="移るなら"),
                     dict(png=T((960, 300, "数字だけ、コメントへ", 76, AMBER)), at="いまの気持ちを")]),

    "S03a": dict(shots=[dict(src="M", z=(.5, .5, 1.0, .5, .5, 1.12)), dict(src="M", at="税金", z=(.45, .5, 1.45, .5, .5, 1.6))],
                 ov=[dict(png=tag("ダイチ｜移るほうを選んだ"), at=0),
                     dict(png=T((960, 235, "手元に残るのは、月+5万円ほど", 80, AMBER), box=(330, 165, 1590, 305)), at="月に5万円")]),
    "S03b": dict(shots=[dict(src="A", z=(.40, .5, 1.35, .39, .48, 1.6)), dict(src="A", at="確かめたい", z=(.41, .50, 1.75, .41, .49, 1.85)), dict(src="A", at="18年、", z=(.40, .50, 2.2, .38, .50, 2.1)), dict(src="A", at="自分の腕", z=(.42, .46, 1.9, .42, .45, 2.1))],
                 ov=[dict(png=tag("ダイチ｜移るほうを選んだ"), at=0, until="自分の腕"),
                     dict(png=think(1340, 250, ["自分の腕は、", "外でも通じるのか"], (1080, 480), AMBER, 70), at="自分の腕")]),
    "S03c": dict(shots=[dict(src="D", z=(.45, .5, 1.0, .42, .52, 1.2))],
                 ov=[dict(png=tag("11月の、最後の日"), at=0), dict(png=T((1420, 170, "18年が、ひと箱", 104, AMBER)), at="18年が")]),

    "S04a": dict(shots=[dict(src="A", z=(.62, .5, 1.3, .63, .5, 1.45)), dict(src="N", at="母の通院", z=(.5, .5, 1.0, .53, .5, 1.25))],
                 ov=[dict(png=tag("レン｜残るほうを選んだ", CYAN), at=0), dict(png=T((960, 235, "家のローン、あと20年", 80, WHITE)), at="家のローン", until="母の通院"),
                     dict(png=T((960, 235, "母の通院", 80, WHITE)), at="母の通院", until="いま、")]),
    "S04b": dict(shots=[dict(src="A", z=(.64, .5, 1.6, .64, .52, 1.9))],
                 ov=[dict(png=tag("レン｜残るほうを選んだ", CYAN), at=0),
                     dict(png=think(660, 270, ["最後まで、", "自分の手で"], (930, 480), CYAN, 70), at="最後まで")]),
    "S04c": dict(shots=[dict(src="K", z=(.45, .5, 1.0, .47, .5, 1.12)), dict(src="C", at="けれど", still=True, z=(.3, .55, 1.3, .3, .55, 1.4), dark=.45)],
                 ov=[dict(png=say(1000, 170, "いつでも、電話しろよ", (1230, 330), 66), at="いつでも", until="ダイチは"),
                     dict(png=T((960, 420, "電話は、鳴らなかった", 110, WHITE)), at="その電話")]),

    "S05a": dict(shots=[dict(src="E", z=(.5, .5, 1.0, .5, .5, 1.05))],
                 ov=[dict(png=tag("半年後｜ダイチの、新しい会社"), at=0), dict(png=T((960, 235, "仕事が、進まない", 92, WHITE)), at="なのに")]),
    "S05b": dict(shots=[dict(src="E", still=True, z=(.5, .45, 1.5, .5, .42, 1.7)), dict(src="R", at="この部品", z=(.42, .5, 1.0, .36, .5, 1.15)),
                        dict(src="R", at="前なら", z=(.30, .52, 1.7, .29, .52, 2.0))],
                 ov=[dict(png=T((1130, 250, "この部品は、", 78, WHITE), (1130, 350, "誰に聞けば早い？", 78, WHITE)), at="この部品", until="どの工場"),
                     dict(png=T((1130, 250, "どの工場が、", 78, WHITE), (1130, 350, "無理を聞いてくれる？", 78, WHITE)), at="どの工場", until="前なら"),
                     dict(png=T((1330, 170, "1分  →  半日", 120, AMBER)), at="前なら")]),
    "S05c": dict(shots=[dict(src="A", z=(.40, .5, 1.3, .40, .5, 1.45)), dict(src="E", at="ここでは", ss=3, z=(.5, .42, 1.3, .5, .4, 1.5), dark=.25)],
                 ov=[dict(png=tag("前の会社では"), at=0, until="ここでは"),
                     dict(png=say(1240, 260, ["それ、ダイチさんに", "聞けば早いよ"], None, 66), at="それ、", until="ここでは"),
                     dict(png=T((960, 200, "聞く相手の、名前も分からない", 84, WHITE)), at="聞く相手")]),
    "S05d": dict(shots=[dict(src="O", z=(.5, .5, 1.0, .5, .5, 1.08)), dict(src="O", at="目立ったのは", z=(.27, .5, 1.5, .27, .5, 1.65)),
                        dict(src="O", at="仲間と", z=(.74, .5, 1.5, .74, .5, 1.65))],
                 ov=[dict(png=T((960, 130, "トップの人が会社を移ると、成績は？", 80, WHITE)), at=0, until="会社を移ると"),
                     dict(png=T((960, 130, "トップの人でも、移ると成績が下がった", 80, WHITE)), at="会社を移ると", until="目立ったのは"),
                     dict(png=T((960, 250, "影響は、少なくとも5年", 80, AMBER)), at="影響は", until="目立ったのは"),
                     dict(png=T((960, 130, "ひとりで移った人", 84, WHITE), (960, 245, "落ち込みが、大きかった", 72, CYAN)), at="目立ったのは", until="仲間と"),
                     dict(png=T((960, 130, "仲間と移った人", 84, WHITE), (960, 245, "はっきりした落ち込みなし", 72, AMBER)), at="仲間と"),
                     dict(png=T((960, 42, RESEARCH, 46, WHITE)), at=0)]),
    "S05e": dict(shots=[dict(src="O", z=(.26, .52, 1.8, .26, .52, 2.0)), dict(src="E", at="ひとりで", ss=2.5, z=(.5, .42, 1.2, .5, .42, 1.35)), dict(src="P", at="段ボールに", z=(.6, .55, 1.15, .64, .57, 1.6))],
                 ov=[dict(png=T((960, 130, "設計者を調べた研究ではない。でも", 72, WHITE)), at=0, until="ひとりで"),
                     dict(png=T((90, 170, "箱に、入らなかったもの", 84, WHITE, "lm")), at="段ボールに"),
                     dict(png=T((90, 330, "聞ける相手", 150, AMBER, "lm")), at="聞ける相手")]),

    "S06a": dict(shots=[dict(src="B", z=(.36, .55, 1.5, .34, .55, 1.6)), dict(src="B", at="気がつくと", ss=1.5, z=(.45, .5, 1.05, .47, .47, 1.15))],
                 ov=[dict(png=tag("6月｜雨の夜、9時"), at=0)]),
    "S06b": dict(shots=[dict(src="B", ss=1, z=(.66, .38, 2.0, .67, .36, 2.5)), dict(src="B", at="スマホを", ss=2, z=(.42, .5, 1.25, .40, .5, 1.45)), dict(src="B", at="レンの名前", ss=3, z=(.40, .5, 1.6, .40, .5, 1.8), dark=.6, blur=True), dict(src="B", at="でも、", ss=4.5, z=(.36, .5, 1.4, .35, .5, 1.6))],
                 ov=[dict(png=T((90, 140, "2階に、ひとつだけ", 84, WHITE, "lm")), at=0, until="スマホを"),
                     dict(png=phone(960, 480, "レン", "押せば、つながる").resize((2400, 1350)).crop((240, 185, 2160, 1265)), at="レンの名前", until="でも、"),
                     dict(png=think(1330, 170, "半年で、弱音は吐けない", (1000, 370), AMBER, 66), at="でも、")]),
    "S06c": dict(shots=[dict(src="B", ss=5.6, sp=.6, z=(.34, .55, 1.5, .34, .56, 1.75))], ov=[dict(png=T((1500, 330, "かけられなかった", 96, WHITE)), at="かけられ")]),

    "S07a": dict(shots=[dict(src="C", ss=0, z=(.64, .48, 1.7, .64, .48, 1.55))], ov=[dict(png=tag("同じ夜｜2階のレン", CYAN), at=0)]),
    "S07b": dict(shots=[dict(src="C", still=True, z=(.30, .58, 1.6, .33, .57, 1.45)), dict(src="C", at="ダイチの仕事", ss=1, z=(.6, .5, 1.15, .62, .5, 1.3))],
                 ov=[dict(png=T((960, 150, "となりは、半年、空のまま", 84, WHITE)), at=0, until="ダイチの仕事"),
                     dict(png=T((960, 150, "ダイチの仕事の、半分", 84, CYAN)), at="ダイチの仕事")]),
    "S07c": dict(shots=[dict(src="C", ss=2, z=(.55, .5, 1.3, .57, .5, 1.45)), dict(src="C", at="レンは思った", ss=5, z=(.60, .48, 1.7, .60, .48, 1.95))],
                 ov=[dict(png=T((400, 200, "いまの年収", 58, GREY), (400, 320, "650", 130, WHITE), (590, 340, "万円", 56, GREY), box=(130, 130, 700, 420)), at="いまの年収", until="レンは思った"),
                     dict(png=think(620, 240, ["ダイチは、うまく", "やっているんだろうな"], (930, 470), CYAN, 64), at="ダイチは、いまごろ")]),
    "S07d": dict(shots=[dict(src="C", still=True, z=(.62, .47, 2.0, .62, .46, 2.3), dark=.15)],
                 ov=[dict(png=think(600, 230, ["ここでしか、", "通用しないんじゃないか"], (900, 450), CYAN, 64), at=0, until="レンが失い"),
                     dict(png=T((520, 210, "失いかけていたのは", 72, WHITE), (520, 360, "自信", 170, CYAN)), at="レンが失い")]),
    "S07e": dict(shots=[dict(src=("B", "C"), z=((.31, .52, 1.0, .31, .52, 1.1), (.66, .5, 1.0, .66, .5, 1.1)), ss=(4, 5))]),

    "S08a": dict(shots=[dict(src="L", z=(.5, .5, 1.0, .5, .5, 1.12)), dict(src="L", at="コインを", z=(.66, .45, 1.35, .72, .45, 1.6)), dict(src="L", at="「変える」", z=(.35, .55, 1.4, .3, .6, 1.55))],
                 ov=[dict(png=T((90, 170, "人生の決断に、迷ったら", 90, WHITE, "lm")), at=0, until="コインを"),
                     dict(png=T((90, 170, "コインで、決めてみる", 90, AMBER, "lm")), at="コインを", until="「変える」"),
                     dict(png=T((960, 170, "「変える」が出た人のほうが", 80, WHITE)), at="「変える」"),
                     dict(png=T((960, 280, "半年後、幸せだと答えた", 80, AMBER)), at="はんとしご"),
                     dict(png=T((90, 60, COIN, 46, WHITE, "lm")), at=.1)]),
    "S08b": dict(shots=[dict(src="L", z=(.6, .5, 1.1, .6, .5, 1.0), dark=.35), dict(src=("B", "C"), at="では、", z=((.31, .52, 1.0, .31, .52, 1.1), (.66, .5, 1.0, .66, .5, 1.1)), ss=(4, 5), dark=.2)],
                 ov=[dict(png=T((960, 170, "分かるのは、半年後まで", 100, WHITE)), at=0, until="では、"),
                     dict(png=T((960, 150, "10年後は？", 150, AMBER)), at="10年後")]),

    "S09a": dict(shots=[dict(src="E", still=True, z=(.5, .5, 1.1, .5, .47, 1.3)), dict(src="S", at="ダイチは", z=(.5, .5, 1.0, .46, .48, 1.2)), dict(src="S", at="これ、誰に", z=(.44, .48, 1.4, .43, .47, 1.55))],
                 ov=[dict(png=tag("次の朝｜ダイチ"), at=0),
                     dict(png=T((960, 235, "弱音は吐けなくても、聞くことはできる", 72, AMBER), box=(260, 170, 1660, 300)), at="弱音は", until="ダイチは"),
                     dict(png=say(1330, 170, "これ、誰に聞けばいいですか", (1090, 320), 66), at="これ、誰に")]),
    "S09b": dict(shots=[dict(src="F", z=(.5, .5, 1.0, .5, .5, 1.05)), dict(src="F", at="18年かけて", ss=3.6, z=(.5, .42, 1.15, .5, .42, 1.3))],
                 ov=[dict(png=T((960, 150, "名前を覚えて、覚えてもらう", 80, WHITE)), at="名前を覚えて", until="18年かけて"),
                     dict(png=T((960, 150, "18年分を、もう一度", 96, AMBER)), at="18年かけて")]),
    "S09c": dict(shots=[dict(src="Q", z=(.5, .5, 1.0, .5, .48, 1.12))],
                 ov=[dict(png=tag("3年後｜43歳のダイチ"), at=0),
                     dict(png=say(1330, 170, ["それ、ダイチさんに", "聞けば早いですよ"], (1330, 400), 64), at="それ、")]),
    "S09d": dict(shots=[dict(src="Q", ss=2.6, z=(.5, .42, 1.5, .5, .40, 1.8))],
                 ov=[dict(png=T((960, 110, "その言葉が、戻ってきた", 92, AMBER)), at="その言葉が")]),

    "S10a": dict(shots=[dict(src="C", ss=4, z=(.62, .5, 1.3, .63, .48, 1.5)), dict(src="U", at="そのかわり", z=(.55, .5, 1.0, .62, .55, 1.25))],
                 ov=[dict(png=tag("あの夜の、レン", CYAN), at=0, until="会社の名前"),
                     dict(png=T((960, 130, "会社の名前がなくても", 84, WHITE), (960, 250, "通じるものを、毎年ひとつ", 84, CYAN)), at="会社の名前")]),
    "S10b": dict(shots=[dict(src="H", z=(.5, .5, 1.0, .5, .5, 1.1)), dict(src="H", at="最初の年", z=(.34, .5, 1.5, .42, .5, 1.5)), dict(src="H", at="それでも", z=(.68, .48, 1.6, .69, .47, 1.8)),
                        dict(src="U", at="頭の中の", z=(.65, .62, 1.9, .66, .64, 2.2)), dict(src="I", at="若手に", z=(.25, .52, 1.9, .27, .52, 2.05))],
                 ov=[dict(png=tag("社外の勉強会", CYAN), at=0, until="頭の中の"), dict(png=T((960, 235, "最初の年は、8人", 84, WHITE)), at="最初の年", until="それでも"),
                     dict(png=T((960, 235, "次の年も、話した", 84, CYAN)), at="それでも", until="頭の中の"),
                     dict(png=tag("やり方を紙にして、若手へ", CYAN), at="頭の中の")]),
    "S10c": dict(shots=[dict(src="I", z=(.62, .5, 1.05, .66, .5, 1.2)), dict(src="I", at="勉強会で", z=(.70, .48, 1.5, .71, .47, 1.7))],
                 ov=[dict(png=tag("3年後｜43歳のレン", CYAN), at=0),
                     dict(png=say(470, 290, ["うちの機械も、", "見てもらえませんか"], (800, 480), 66), at="うちの機械")]),
    "S10d": dict(shots=[dict(src="I", z=(.62, .5, 1.25, .5, .5, 1.0))],
                 ov=[dict(png=T((960, 130, "同じ席のまま、外とつながる", 84, CYAN)), at="そとの世界")]),

    "S11a": dict(shots=[dict(src="E", still=True, z=(.5, .5, 1.1, .5, .47, 1.3), dark=.3), dict(src="B", at="あの雨の", ss=0, z=(.5, .45, 1.05, .5, .42, 1.15), dark=.4), dict(src="J", at="ダイチは、", still=True, z=(.20, .36, 2.3, .22, .36, 2.6), dark=.3)],
                 ov=[dict(png=think(1330, 190, "落ち着いたら、電話しよう", (1080, 370), AMBER, 68), at=0, until="あの雨の"),
                     dict(png=T((960, 380, "あの夜から、10年", 150, AMBER)), at="あの雨の", until="ダイチは、"),
                     dict(png=phone(1450, 450, "レン", "呼び出し中…", btn=(214, 70, 70, 255)), at="ダイチは、", until="飲まないか"),
                     dict(png=phone(1450, 450, "レン", "通話中 0:03", btn=(214, 70, 70, 255)), at="飲まないか"), dict(png=T((760, 250, "ダイチ", 60, AMBER)), at="飲まないか"), dict(png=say(760, 400, "飲まないか", None, 96), at="飲まないか")]),
    "S11b": dict(shots=[dict(src="J", ss=0, z=(.5, .5, 1.0, .5, .5, 1.05)), dict(src="J", at="ダイチの上の子", still=True, z=(.52, .52, 1.7, .56, .52, 1.8))],
                 ov=[dict(png=tag("50歳の2人｜レンの会社の前の屋台", WHITE), at=0, until="ダイチの上の子"),
                     dict(png=T((960, 100, "ダイチの子は、社会人に", 76, AMBER), box=(330, 40, 1590, 160)), at="ダイチの上の子"),
                     dict(png=T((960, 220, "レンは、10年、母に付き添えた", 76, CYAN), box=(330, 160, 1590, 280)), at="残ったレン")]),
    "S11c": dict(shots=[dict(src="J", still=True, z=(.5, .5, 1.1, .5, .5, 1.3), dark=.45, blur=True)],
                 ov=[dict(png=money_axis(), at=0), dict(png=money_line(DV, AMBER, "ダイチ 800万", -14), at="ダイチが800"), dict(png=money_line(RV, CYAN, "レン 770万", 22), at="レンが770"),
                     dict(png=T((1500, 500, "差は", 60, WHITE), (1500, 600, "30万円に", 96, WHITE)), at="差は、30", until="それでも"),
                     dict(png=T((1500, 480, "10年の合計は", 58, WHITE), (1500, 560, "ダイチが", 58, AMBER), (1500, 660, "+600万円", 92, AMBER)), at="10年の合計")]),
    "S11d": dict(shots=[dict(src="J", still=True, z=(.31, .33, 2.0, .31, .32, 2.7)), dict(src="T", at="移って半年", ss=0, sp=.45, z=(.36, .45, 1.05, .36, .42, 1.15)), dict(src="B", at="ここに", ss=.5, z=(.42, .5, 1.05, .45, .47, 1.2)),
                        dict(src="B", at="2階に、ひとつ", ss=1, z=(.66, .38, 1.8, .67, .36, 2.3))],
                 ov=[dict(png=say(1130, 330, "ここに、立ってたんだ", (760, 470), 70), at="ここに", until="2階に、ひとつ"),
                     dict(png=tag("10年前の、あの夜"), at="ここに")]),
    "S11e": dict(shots=[dict(src="T", ss=0, sp=.5, z=(.62, .47, 1.7, .63, .47, 1.85)), dict(src="T", at="それ、俺だよ", ss=2.5, sp=.6, z=(.58, .5, 1.25, .60, .49, 1.4)), dict(src="C", at="あの夜", ss=1, z=(.6, .5, 1.1, .64, .5, 1.3))],
                 ov=[dict(png=say(1500, 150, "それ、俺だよ", (1240, 380), 84), at="それ、俺だよ", until="あの夜"),
                     dict(png=T((960, 150, "転職サイトを、見てた", 92, CYAN)), at="転職サイト")]),
    "S11f": dict(shots=[dict(src="T", ss=3.4, sp=.6, z=(.5, .5, 1.1, .52, .5, 1.2)), dict(src="J", at="それから", ss=3.6, sp=.75, z=(.5, .5, 1.1, .53, .5, 1.3))],
                 ov=[dict(png=say(520, 200, "電話、すればよかったな", (850, 390), 68), at="電話、")]),

    "S12a": dict(shots=[dict(src=("B", "C"), z=((.31, .52, 1.0, .31, .52, 1.12), (.66, .5, 1.0, .66, .5, 1.12)), ss=(0, 0)),
                        dict(src=("B", "C"), at="うまくやって", z=((.31, .45, 1.3, .31, .42, 1.45), (.66, .46, 1.35, .66, .46, 1.5)), ss=(4, 4))],
                 ov=[dict(png=T((478, 130, "戻りたかった", 92, AMBER)), at=0), dict(png=T((1442, 130, "出たかった", 92, CYAN)), at="残った男")]),
    "S12b": dict(shots=[dict(src="S", z=(.45, .48, 1.2, .44, .48, 1.4), dark=.38), dict(src="H", at="レンが手に", z=(.62, .48, 1.2, .66, .48, 1.4), dark=.12), dict(src="K", at="移るか、", still=True, z=(.45, .5, 1.1, .45, .5, 1.25), dark=.25), dict(src="J", at="これは", ss=5, z=(.52, .5, 1.05, .52, .5, 1.15), dark=.3)],
                 ov=[dict(png=T((960, 90, "ダイチが手に入れたのは", 60, WHITE), (960, 200, "「分からない」と言える相手", 100, AMBER)), at=0, until="レンが手に"),
                     dict(png=T((960, 90, "レンが手に入れたのは", 60, WHITE), (960, 200, "会社の名前に頼らず、必要とされる力", 88, CYAN)), at="レンが手に", until="移るか、"),
                     dict(png=T((960, 100, "移るか、残るか", 72, WHITE)), at="移るか、", until="これは"),
                     dict(png=T((960, 220, "答えは、選んだ後にも作れる", 104, AMBER)), at="その答えは", until="これは"),
                     dict(png=T((960, 160, "2人の物語から見えた答えです", 66, WHITE)), at="これは")]),
    "S13a": dict(shots=[dict(src="D", ss=0, z=(.42, .52, 1.05, .42, .52, 1.2), dark=.3), dict(src="P", at="ただし", z=(.6, .55, 1.1, .64, .57, 1.4), dark=.2),
                        dict(src="K", at="移るなら", still=True, z=(.5, .5, 1.05, .5, .5, 1.3), dark=.5, blur=True)],
                 ov=[dict(png=T((960, 160, "40歳。同じ誘いが来た", 88, WHITE)), at=0, until="年収は"), dict(png=T((960, 150, "年収 +100万円", 130, AMBER)), at="年収は", until="ただし"),
                     dict(png=T((90, 170, "持っていけるのは", 80, WHITE, "lm"), (90, 300, "ひと箱だけ", 130, AMBER, "lm")), at="ただし", until="移るなら"),
                     dict(png=T((960, 170, "あなたなら？", 120, WHITE)), at="移るなら", until="答えは、"), dict(png=choice(440), at="移るなら"),
                     dict(png=T((960, 170, "答えは、変わった？", 104, WHITE)), at="答えは、"),
                     dict(png=T((960, 780, "コメント例：「1→2」「2→2」＋理由", 60, AMBER)), at="変わった人も")]),
    "S13b": dict(shots=[dict(src="J", ss=2, z=(.5, .47, 1.2, .5, .5, 1.0), dark=.2)],
                 ov=[dict(png=T((960, 150, "人生の断面図", 150, WHITE), (960, 290, "次の図面をかいて、お待ちしています", 60, GREY)), at=0)]),
}


# ---------- 音 ----------
def rain_wav(path, seconds=60, sr=48000):
    """雨の音（合成）：高めの砂音＋ときどきのしずく"""
    import wave
    rng = np.random.default_rng(3)
    n = seconds * sr
    out = []
    for ch in range(2):
        x = rng.standard_normal(n)
        S = np.fft.rfft(x)
        f = np.fft.rfftfreq(n, 1 / sr)
        S *= (1 / (1 + (300 / np.maximum(f, 1)) ** 2)) * (1 / (1 + (f / 5200) ** 2)) * (1 / np.sqrt(np.maximum(f, 100) / 1000))
        y = np.fft.irfft(S, n)
        y = y / y.std() * .055
        for _ in range(seconds * 5):
            p, fr = rng.integers(0, n - 4000), rng.uniform(900, 2600)
            t = np.arange(3000) / sr
            y[p:p + 3000] += rng.uniform(.01, .05) * np.sin(2 * np.pi * fr * t * (1 + t * 4)) * np.exp(-t * 130)
        out.append(y)
    a = (np.clip(np.stack(out, 1), -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(sr), w.writeframes(a.tobytes())


def rain_for(tl):
    """雨の場面（B・C が映る所）だけ、前後をなめらかにして雨の音を作る"""
    import subprocess
    se = FOLDER / "parts" / "rain.wav"
    if not se.exists():
        rain_wav(se)
    at = {k: (f / R.FPS, n / R.FPS) for k, _, f, n in tl}
    out = []
    for i, (a, b, v) in enumerate([("S01a", "S01a", .65), ("S01b", "S01b", .25), ("S06a", "S06c", .65), ("S07a", "S07d", .25), ("S07e", "S07e", .45), ("S12a", "S12a", .4)]):
        t0, t1 = at[a][0], sum(at[b])
        p, fo = FOLDER / "parts" / f"rain_{i}.wav", 2.5 if a == "S07e" else 1
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(se), "-t", f"{t1 - t0:.2f}", "-af",
                        f"afade=t=in:d=0.4,afade=t=out:st={t1 - t0 - fo:.2f}:d={fo}", str(p)], check=True)
        out.append((p, t0, v))
    return out


def sections():
    r = parse_script((FOLDER / "script.md").read_text(encoding="utf-8-sig"))
    if r.errors:
        raise SystemExit("\n".join(r.errors))
    return [(s.key, s.text) for sc in r.scenes for s in sc.sections]


if __name__ == "__main__":
    args = sys.argv[1:]
    secs = sections()
    only = [a for a in args if a.startswith("S")]
    lack = [k for k, _ in secs if k not in SCENES]
    if lack:
        raise SystemExit(f"絵がない場面: {lack}")
    if "--sheet" in args:
        tl, res = R.render(FOLDER, secs, SCENES, only, preview=(.12, .38, .64, .93))
        import cv2
        rows = []
        for k, fr in res:
            row = np.concatenate(fr, 1)
            cv2.putText(row, k, (12, 345), 0, 1, (0, 0, 255), 2)
            rows.append(row)
        for i in range(0, len(rows), 8):
            cv2.imwrite(f"/tmp/sheet_{i // 8}.jpg", np.concatenate(rows[i:i + 8]), [1, 82])
        print("ok", len(rows))
    else:
        tl, _ = R.render(FOLDER, secs, SCENES, only)
        out = FOLDER / "完成.mp4"
        print("ok:", out, R.mix(FOLDER, tl, out, rain_for(tl)), "秒")
        for k, tx, f, n in tl:
            if k.endswith("a"):
                print(f"{int(f / 30 // 60)}:{int(f / 30 % 60):02d} {k} {tx[:20]}")
