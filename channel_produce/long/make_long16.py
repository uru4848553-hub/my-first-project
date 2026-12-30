"""長尺第16弾「上司が年下になった48歳。残った男と、動いた男」。部品は long_parts.py

    python channel_produce/long/make_long16.py --props   → 赤い字を書きこんだ古い図面（M1・M2）を作り直す
"""
from long_parts import *  # noqa: F401,F403

FOLDER = next(HERE.glob("16_*"))
SRC = FOLDER / "seedance_src"
RED = (205, 22, 18, 255)
DAI, KLEE, YOMOGI, ZEN = (str(HERE.parents[1] / f"assets/fonts/{n}.ttf") for n in ("YujiBoku-Regular", "KleeOne-SemiBold", "Yomogi-Regular", "ZenKurenaido-Regular"))


# ---------- 古い図面に書きこむ赤い字 ----------
def old_drawing(bottom):
    """ダイチの字（左、角ばった筆の字）とレンの字（右、丸い字）。紙は 1588×1196 で描いて写真に合わせる"""
    from PIL import ImageFont
    im = Image.new("RGBA", (1588, 1196), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)

    def w(font, x, y, s, size, line=None):
        f = ImageFont.truetype(font, size)
        d.text((x, y), s, font=f, fill=RED, anchor="lm", stroke_width=1, stroke_fill=RED)
        if line:
            d.line(line, fill=RED, width=6)
    w(DAI, 90, 120, "寸法が ぬけている", 74, (420, 165, 640, 400))
    w(DAI, 90, 230, "もっと 太く", 74)
    w(DAI, 90, 340, "角を 丸く", 74, (370, 350, 590, 480))
    w(DAI, 120, 850, "向きが 逆", 74, (400, 830, 640, 700))
    w(YOMOGI, 970, 120, "歯の数を 確かめる", 66, (1130, 165, 950, 380))
    w(YOMOGI, 1080, 260, "ここ、いい線！", 66)
    w(YOMOGI, 1130, 480, "すき間 0.2", 66, (1115, 490, 1040, 540))
    w(YOMOGI, 1110, 700, "材料も 書く", 66, (1095, 700, 1010, 660))
    w(YOMOGI, 1060, 850, "あと一歩", 66)
    d.ellipse((560, 520, 760, 720), outline=RED, width=6)
    d.ellipse((880, 380, 1010, 500), outline=RED, width=6)
    if bottom:
        w(DAI, 330, 1030, "分からないときは、その場で聞け", 74)
        d.line((330, 1085, 1440, 1085), fill=RED, width=7)
    return im


def new_drawing():
    """3年後、ソウタの新しい図面：レンと若手2人の、ちがう字"""
    from PIL import ImageFont
    im = Image.new("RGBA", (1588, 1196), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    for font, x, y, s, size, line in ((YOMOGI, 110, 130, "ねじは M8 に", 84, (430, 185, 640, 400)), (YOMOGI, 110, 760, "これで いこう", 80, None),
                                      (KLEE, 960, 130, "角に 丸みを", 82, (1120, 185, 960, 390)), (KLEE, 1070, 420, "寸法 もれ", 78, (1060, 430, 1010, 500)),
                                      (ZEN, 1080, 660, "穴が 近い", 78, (1065, 665, 1000, 640))):
        d.text((x, y), s, font=ImageFont.truetype(font, size), fill=RED, anchor="lm", stroke_width=2, stroke_fill=RED)
        if line:
            d.line(line, fill=RED, width=6)
    d.ellipse((600, 380, 740, 520), outline=RED, width=6)
    return im


def make_props():
    import cv2
    for out, b in (("M1", False), ("M2", True), ("M3", None)):
        im = cv2.imread(str(SRC / "M.jpg")).astype(np.float32)
        if b is None:      # 黄ばんだ紙と電灯の色を、昼の白い紙に
            g = im.mean(2, keepdims=True)
            im = np.clip((im * .25 + g * .75) * np.float32([1.22, 1.2, 1.16]) + 14, 0, 246)
        h, w = im.shape[:2]
        s = np.asarray(new_drawing() if b is None else old_drawing(b)).astype(np.float32)
        q = np.float32([[243, 64], [1037, 64], [1043, 662], [243, 662]]) * w / 1280
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [1588, 0], [1588, 1196], [0, 1196]]), q)
        s = cv2.warpPerspective(s, M, (w, h), flags=cv2.INTER_AREA)
        a = s[..., 3:4] / 255
        cv2.imwrite(str(SRC / f"{out}.jpg"), np.clip(im * (1 - a) + (im * .35 + 150) * (s[..., 2::-1] / 255) * a, 0, 255).astype(np.uint8), [1, 94])


def two(lab1, v1, c1, lab2, v2, c2, size=104, y=240, x1=480, x2=1440):
    return merge(money(x1, y, lab1, v1, c1, size), money(x2, y, lab2, v2, c2, size))


def pick():
    """1 残る（水色）・2 動く（だいだい）。本編の2人の色にそろえる"""
    im, d = R.layer()
    for x, no, s, col in ((330, "1", "残る", CYAN), (1590, "2", "動く", AMBER)):
        d.ellipse((x - 115, 355, x + 115, 585), fill=(8, 16, 36, 225), outline=col, width=11)
        d.text((x, 466), no, font=F(140), fill=col, anchor="mm")
        d.text((x, 660), s, font=F(78), fill=WHITE, anchor="mm", stroke_width=7, stroke_fill=NAVY)
    return im


def answer(small, big, col, size=76):
    """最後の答え。顔を隠さないように下に置く"""
    w = F(size).getlength(big) / 2 + 50
    return T((960, 680, small, 60, WHITE), (960, 785, big, size, col), box=(960 - w, 625, 960 + w, 850))


SCENES = {
    # ---- 冒頭約38秒：面談室の1つの場面だけ。ダイチが、残るか、動くか ----
    "S01a": dict(shots=[dict(src="A", ss=0, sp=.6, z=(.50, .42, 1.0, .52, .42, 1.12)), dict(src="C", at="10歳、年下", z=(.52, .40, 1.05, .52, .38, 1.2)), dict(src="B", at="48歳の", z=(.48, .44, 1.0, .48, .42, 1.15))],
                 ov=[dict(png=T((960, 140, "評価するのは、10歳下", 104, AMBER), box=(380, 55, 1540, 225)), at=0, until="10歳、年下"), dict(png=T((1530, 300, "上司", 76, WHITE), (1530, 420, "38歳", 130, AMBER), box=(1330, 230, 1730, 510)), at="10歳、年下", until="48歳の"),
                     dict(png=T((330, 300, "部下", 76, WHITE), (330, 420, "48歳", 130, CYAN), box=(130, 230, 530, 510)), at="48歳の"), dict(png=T((1560, 170, "上司は、15年前の", 62, WHITE), (1560, 275, "教え子", 100, AMBER), box=(1240, 100, 1880, 355)), at="15年前、")]),
    "S01b": dict(shots=[dict(src="C", z=(.52, .38, 1.15, .52, .36, 1.3)), dict(src="A", at="ダイチさん、", ss=2.4, sp=.6, z=(.52, .42, 1.05, .52, .42, 1.15))],
                 ov=[dict(png=say(1510, 190, ["工場の、品質を見る部署が、", "人を、さがしています"], (1160, 390), 54), at="工場の", until="ダイチさん、"), dict(png=say(930, 150, "ダイチさん、どうしますか", (1360, 360), 72), at="ダイチさん、")]),
    "S01c": dict(shots=[dict(src="B", z=(.48, .42, 1.1, .48, .41, 1.25)), dict(src="A", at="残れば", ss=3.4, sp=.35, z=(.50, .42, 1.0, .50, .42, 1.1)), dict(src="B", at="返事は", z=(.48, .38, 1.4, .48, .37, 1.55))],
                 ov=[dict(png=T((330, 170, "動く", 92, AMBER), (330, 320, "上司は 同い年", 62, WHITE), box=(60, 90, 600, 390)), at=0, until="残れば"), dict(png=T((330, 510, "年収 −40万円", 72, AMBER), box=(60, 430, 600, 590)), at="年収は", until="残れば"),
                     dict(png=T((960, 140, "残る  →  教え子に、評価される", 80, CYAN), box=(310, 60, 1610, 220)), at="残れば", until="返事は"), dict(png=T((330, 200, "返事は、1週間以内", 60, WHITE), box=(40, 130, 620, 270)), at="返事は")]),

    "S02a": dict(shots=[dict(src="A", still=True, z=(.30, .42, 1.5, .30, .42, 1.65), dark=.1), dict(src="R", at="となりの席", z=(.20, .46, 1.7, .22, .46, 1.9)), dict(src=("I", "S"), at="残った男と", z=((.29, .42, 1.15, .29, .42, 1.25), (.5, .45, 1.15, .5, .45, 1.25)))],
                 ov=[dict(png=head("年下の上司がいやで動くのは、負け？", 80, y=80), at=0, until="となりの席"), dict(png=name(1500, 300, "レン", "残ると決めた、同期", CYAN), at="残ると決めた", until="残った男と"),
                     dict(png=merge(T((480, 130, "残った男", 88, CYAN), box=(250, 50, 710, 210)), T((1440, 130, "動いた男", 88, AMBER), box=(1210, 50, 1670, 210))), at="残った男と"), dict(png=head("得をするのは、どっち？", 92, y=740), at="得をする")]),
    "S02b": dict(shots=[dict(src="D", z=(.74, .40, 1.35, .74, .40, 1.5), dark=.35), dict(src="A", at="48歳は", still=True, z=(.5, .42, 1.0, .5, .42, 1.12), dark=.2)],
                 ov=[dict(png=source("厚生労働省「令和7年 賃金構造基本統計調査」課長級の平均年齢（男女計）"), at=0), dict(png=money(620, 330, "課長の平均年齢", "49.5歳", AMBER, 190), at="49.5歳", until="48歳は"),
                     dict(png=two("ダイチ", "48歳", CYAN, "世の中の課長の平均", "49.5歳", WHITE, 110, 220, 430, 960), at="48歳は")]),
    "S02c": dict(shots=[dict(src="B", z=(.48, .5, 1.0, .48, .48, 1.08), dark=.2)], ov=[dict(png=pick(), at=0), dict(png=head("あなたなら、どうする？", 84, y=80), at=0, until="いまの答え"), dict(png=head("いまの答えを、覚えておく", 84, y=80), at="いまの答え")]),

    "S03a": dict(shots=[dict(src="A", ss=3.6, sp=.3, z=(.30, .42, 1.45, .30, .42, 1.6), dark=.1), dict(src="D", at="面談の", z=(.5, .5, 1.0, .53, .48, 1.12)), dict(src="D", at="図面の確かめ方", z=(.80, .36, 1.8, .80, .35, 2.0))],
                 ov=[dict(png=head("つらかったのは、年の差ではない", 80, y=80), at=0, until="面談の"), dict(png=tag("面談の、ひと月前｜最初の会議"), at="面談の", until="図面の確かめ方"),
                     dict(png=say(560, 220, ["図面の確かめ方を、", "全部、新しくします"], (1020, 400), 78), at="図面の確かめ方")]),
    "S03b": dict(shots=[dict(src="E", z=(.45, .48, 1.0, .45, .46, 1.12)), dict(src="E", at="ひとつずつ", z=(.34, .52, 1.7, .36, .50, 1.85)), dict(src="D", at="自分まで", z=(.17, .46, 1.9, .16, .45, 2.1), dark=.1)],
                 ov=[dict(png=tag("15年前"), at=0, until="自分まで"), dict(png=think(350, 230, ["俺まで、もう", "いらないのか"], (690, 400), AMBER, 80), at="自分まで")]),
    "S03c": dict(shots=[dict(src="F", z=(.52, .42, 1.25, .52, .42, 1.35)), dict(src="F", at="古い赤ペン", z=(.50, .50, 2.2, .50, .50, 2.5)), dict(src="F", at="それを", z=(.51, .38, 1.7, .51, .38, 1.55))],
                 ov=[dict(png=T((400, 200, "ダイチは、動く", 84, AMBER), box=(80, 120, 720, 280)), at=0, until="古い赤ペン"), dict(png=T((420, 200, "古い、赤ペン", 88, WHITE), box=(110, 110, 730, 290)), at="古い赤ペン", until="それを")]),

    "S04a": dict(shots=[dict(src="G", z=(.52, .45, 1.0, .53, .45, 1.12)), dict(src="H", at="夜の7時", z=(.42, .5, 1.0, .44, .5, 1.12))],
                 ov=[dict(png=tag("7月｜工場の、品質の部署"), at=0, until="夜の7時"), dict(png=T((1700, 190, "上司は", 72, WHITE), (1700, 305, "同い年", 100, AMBER), box=(1510, 120, 1890, 385)), at="同い年", until="夜の7時"), dict(png=tag("夜 7時、帰宅"), at="夜の7時")]),
    "S04b": dict(shots=[dict(src="G", z=(.36, .40, 1.5, .36, .40, 1.62), dark=.1), dict(src="S", at="でも、月曜", z=(.5, .42, 1.0, .5, .40, 1.15))],
                 ov=[dict(png=money(440, 280, "ダイチの年収", "720 → 680万円", AMBER, 96), at=0, until="でも、月曜"), dict(png=T((420, 220, "月曜の朝が、", 80, WHITE), (420, 340, "いやではない", 92, AMBER), box=(90, 140, 750, 430)), at="いやでは")]),
    "S04c": dict(shots=[dict(src="H", z=(.32, .42, 1.5, .32, .42, 1.62))], ov=[dict(png=T((1450, 200, "ここまでは", 66, WHITE), (1450, 310, "動いたほうが、得？", 80, AMBER), box=(1060, 125, 1840, 390)), at="動いた")]),

    "S05a": dict(shots=[dict(src="I", z=(.5, .5, 1.0, .48, .48, 1.12)), dict(src="I", at="課長、と呼ぶと", z=(.37, .36, 1.7, .37, .36, 1.8)), dict(src="I", at="だから", z=(.5, .46, 1.0, .5, .46, 1.05))],
                 ov=[dict(png=tag("残ったレン｜朝のあいさつ", CYAN), at=0, until="課長、と呼ぶと"), dict(png=think(1400, 180, "課長……は、よそよそしい", (880, 320), CYAN, 72), at="課長、と呼ぶと", until="だから"), dict(png=think(1420, 370, "ソウタ……は、もう無理", (900, 470), CYAN, 72), at="ソウタ、とは", until="だから"),
                     dict(png=say(1290, 190, "あの……", (950, 340), 96), at="あの、")]),
    "S05b": dict(shots=[dict(src="A", still=True, z=(.52, .42, 1.0, .52, .42, 1.14), dark=.3)],
                 ov=[dict(png=source("Kunze・Menges（2017）ドイツの会社を調べた研究"), at=0), dict(png=T((1400, 190, "年下の上司", 80, AMBER), box=(1150, 110, 1650, 270)), at="年下の上司", until="怒りや"), dict(png=T((600, 190, "年上の部下", 80, CYAN), box=(350, 110, 850, 270)), at="年上の部下", until="怒りや"),
                     dict(png=head("年の差が、大きいと", 72, y=160, sub="怒り・不安を、感じやすくなることが ある", subsize=80), at="怒りや")]),
    "S05c": dict(shots=[dict(src="A", still=True, z=(.52, .42, 1.14, .52, .42, 1.18), dark=.4), dict(src="I", at="でも、残った", z=(.35, .34, 1.9, .35, .34, 2.1))],
                 ov=[dict(png=head("日本の会社を、調べたものではない", 76, y=160), at=0, until="でも、残った"), dict(png=think(1390, 230, ["言いたいことを、", "飲みこむ"], (900, 380), CYAN, 88), at="言いたいことを")]),

    "S06a": dict(shots=[dict(src="J", z=(.55, .48, 1.0, .56, .5, 1.12)), dict(src="J", at="部品を止める", z=(.52, .80, 2.0, .53, .80, 2.25)), dict(src="J", at="このままだと", z=(.66, .32, 1.6, .66, .32, 1.75))],
                 ov=[dict(png=tag("秋｜残ったレン", CYAN), at=0, until="部品を止める"), dict(png=T((1480, 200, "ねじが、細い", 100, AMBER), box=(1130, 100, 1830, 300)), at="部品を止める", until="このままだと"), dict(png=think(320, 220, ["ゆるむかも", "しれない"], (870, 380), CYAN, 88), at="ゆるむかも")]),
    "S06b": dict(shots=[dict(src="J", z=(.66, .32, 1.75, .66, .32, 1.85)), dict(src="D", at="でも、前に", z=(.76, .42, 1.75, .76, .42, 1.9), dark=.15), dict(src="J", at="そう見える", z=(.66, .32, 1.9, .66, .32, 2.05), dark=.1)],
                 ov=[dict(png=think(330, 200, "言うべきか", (870, 380), CYAN, 92), at=0, until="でも、前に"), dict(png=tag("前の会議", WHITE), at="でも、前に", until="そう見える"), dict(png=T((540, 260, "若い課長に、恥を", 76, WHITE), (540, 370, "かかせた、と見える", 76, AMBER), box=(130, 190, 950, 450)), at="若い課長に", until="そう見える")]),
    "S06c": dict(shots=[dict(src="J", z=(.55, .42, 1.3, .53, .48, 1.0), dark=.15)], ov=[dict(png=T((430, 200, "何も、言わない", 92, CYAN), box=(60, 105, 800, 295)), at="何も言わずに")]),

    "S07a": dict(shots=[dict(src="K", z=(.45, .5, 1.0, .46, .5, 1.12)), dict(src="K", at="ねじが、", z=(.49, .90, 2.6, .49, .92, 3.0)), dict(src="K", at="けがを", z=(.60, .38, 1.6, .60, .38, 1.75))],
                 ov=[dict(png=tag("12月｜試しに作った機械", WHITE), at=0, until="ねじが、"), dict(png=T((960, 180, "ねじが、ゆるんでいた", 96, AMBER), box=(420, 80, 1500, 280)), at="ねじが、", until="けがを"), dict(png=money(460, 300, "作り直し", "300万円", AMBER, 150), at="300万円")]),
    "S07b": dict(shots=[dict(src="L", ss=0, sp=.5, z=(.5, .46, 1.0, .5, .45, 1.1)), dict(src="L", at="ソウタが、", ss=2.5, sp=.5, z=(.40, .46, 1.3, .38, .46, 1.42))],
                 ov=[dict(png=say(940, 170, "細いと、思っていた", (1340, 330), 80), at="細いと", until="ソウタが、"), dict(png=say(1000, 170, ["なんで、言って", "くれなかったんですか"], (780, 400), 74), at="なんで")]),
    "S07c": dict(shots=[dict(src="L", still=True, z=(.76, .30, 1.6, .76, .30, 1.75)), dict(src="L", at="課長になって", ss=3.0, sp=.25, z=(.40, .46, 1.2, .40, .46, 1.3))],
                 ov=[dict(png=say(560, 210, ["お前に、恥を、", "かかせたくなかった"], (1010, 380), 80), at=0, until="課長になって"), dict(png=say(940, 180, ["誰も、赤を、", "入れてくれないんです"], (690, 430), 70), at="誰も")]),
    "S07d": dict(shots=[dict(src=("I", "H"), z=((.29, .42, 1.15, .29, .42, 1.22), (.30, .42, 1.3, .30, .42, 1.38)), dark=.1), dict(src="J", at="でも、この", z=(.61, .32, 1.6, .61, .32, 1.8), dark=.1)],
                 ov=[dict(png=two("残ったレン", "720万円", CYAN, "動いたダイチ", "680万円", AMBER, 100, 140), at=0, until="でも、この"), dict(png=T((430, 200, "このとき苦しいのは", 66, WHITE), (430, 320, "残ったレン", 104, CYAN), box=(70, 120, 790, 420)), at="まちがいなく")]),

    "S08a": dict(shots=[dict(src="L2", z=(.52, .48, 1.0, .53, .48, 1.12)), dict(src="M1", at="15年前、", z=(.5, .5, 1.0, .5, .46, 1.12)), dict(src="M1", at="赤い字で", z=(.50, .32, 1.45, .50, .34, 1.55))], ov=[dict(png=tag("15年前、初めての図面"), at="15年前、", until="赤い字で")]),
    "S08b": dict(shots=[dict(src="M1", z=(.345, .27, 2.5, .345, .29, 2.6)), dict(src="M1", at="半分は、レン", z=(.69, .30, 2.5, .69, .33, 2.6)), dict(src="M2", at="いちばん下に", z=(.51, .76, 1.45, .51, .80, 1.6))],
                 ov=[dict(png=T((1560, 640, "ダイチの字", 84, AMBER), box=(1270, 550, 1850, 730)), at=0, until="半分は、レン"), dict(png=T((360, 640, "レンの字", 84, CYAN), box=(100, 550, 620, 730)), at="半分は、レン", until="いちばん下に")]),
    "S08c": dict(shots=[dict(src="L2", z=(.52, .34, 1.7, .52, .34, 1.85))], ov=[dict(png=say(400, 200, ["ずっと、", "持ってました"], (780, 360), 80), at=0, until="でも、課長が"), dict(png=say(370, 180, ["課長が聞いたら、", "だめだと、思って"], (770, 360), 68), at="でも、課長が")]),
    "S08d": dict(shots=[dict(src="L", still=True, z=(.52, .46, 1.1, .52, .46, 1.0)), dict(src="L2", at="ふたりは", z=(.62, .40, 1.15, .62, .40, 1.3))],
                 ov=[dict(png=T((1130, 105, "年上：恥を、かかせるのが こわい", 68, CYAN), box=(570, 40, 1690, 170)), at=0, until="ふたりは"), dict(png=T((600, 280, "年下：恥を、かくのが こわい", 68, AMBER), box=(110, 215, 1090, 345)), at="年下は", until="ふたりは"), dict(png=T((290, 170, "よく似た、こわさ", 58, WHITE), box=(20, 105, 560, 235)), at="よく似た")]),

    "S09a": dict(shots=[dict(src="N", ss=0, sp=.35, z=(.5, .5, 1.0, .5, .5, 1.05)), dict(src="N", at="赤ペンを", ss=.55, sp=.4, z=(.50, .84, 2.5, .50, .84, 2.7)), dict(src="N", at="会議の前に", ss=2.8, sp=.5, z=(.5, .48, 1.0, .5, .48, 1.08)), dict(src="N", at="俺が、", ss=3.6, sp=.25, z=(.60, .40, 1.25, .62, .38, 1.4))],
                 ov=[dict(png=tag("次の朝", WHITE), at=0, until="会議の前に"), dict(png=say(1040, 150, ["会議の前に、", "ふたりで見よう"], (1350, 290), 56), at="会議の前に", until="俺が、"), dict(png=say(800, 190, ["俺が、赤を入れる。", "決めるのは、", "ソウタさんだ"], (1220, 350), 62), at="俺が、")]),
    "S09b": dict(shots=[dict(src="N", still=True, z=(.5, .42, 1.15, .5, .42, 1.05)), dict(src="Q", at="年上も", z=(.52, .45, 1.0, .5, .45, 1.12))],
                 ov=[dict(png=head("呼び方も、決まった", 78, y=110, x=520), at=0, until="年上も"), dict(png=head("年上も、年下も、「さん」で呼ぶ", 80, CYAN, y=110), at="年上も")]),

    "S10a": dict(shots=[dict(src="G", z=(.62, .42, 1.2, .64, .40, 1.35)), dict(src="P", at="新しい上司は", z=(.68, .28, 2.2, .68, .28, 2.35))],
                 ov=[dict(png=tag("次の春｜工場のダイチ"), at=0, until="同い年の"), dict(png=T((1700, 190, "上司が", 72, WHITE), (1700, 305, "転勤", 100, AMBER), box=(1510, 120, 1890, 385)), at="同い年の", until="新しい上司は"), dict(png=money(480, 300, "新しい上司", "36歳", AMBER, 180), at="36歳")]),
    "S10b": dict(shots=[dict(src=("P", "P"), z=((.28, .28, 2.0, .28, .28, 2.1), (.72, .28, 2.0, .72, .28, 2.1)))], ov=[dict(png=head("動いた先にも、年下の上司", 84, AMBER, y=80), at=0)]),
    "S10c": dict(shots=[dict(src="S", z=(.5, .30, 1.8, .5, .30, 1.95)), dict(src="O", at="工場では", z=(.5, .48, 1.0, .5, .47, 1.12)), dict(src="O", at="年下に教わる", z=(.76, .42, 1.6, .76, .42, 1.75))],
                 ov=[dict(png=T((400, 200, "でも、去年とは違う", 72, WHITE), box=(50, 120, 750, 280)), at="でも、去年", until="工場では"), dict(png=name(960, 190, "先生は、25歳", "機械の音の、聞き分け方", CYAN), at="25歳", until="年下に教わる"), dict(png=T((430, 200, "年下に教わる", 84, WHITE), (430, 320, "もう、慣れた", 92, AMBER), box=(90, 120, 770, 410)), at="慣れて")]),
    "S10d": dict(shots=[dict(src="P", z=(.5, .5, 1.05, .5, .5, 1.15)), dict(src="P", at="胸の", z=(.50, .55, 2.0, .50, .55, 2.25)), dict(src="P", at="俺がまちがえたら", z=(.42, .44, 1.2, .42, .44, 1.32))],
                 ov=[dict(png=say(1120, 190, ["俺がまちがえたら、", "これで、", "直してください"], (805, 350), 58), at="俺がまちがえたら", until="俺も"), dict(png=say(1120, 190, ["俺も、", "気づいたら、", "言いますから"], (805, 350), 58), at="俺も")]),

    "S11a": dict(shots=[dict(src=("Q", "T"), z=((.20, .5, 1.1, .20, .5, 1.18), (.52, .55, 1.35, .52, .55, 1.45))), dict(src=("Q", "T"), at="3年の合計", z=((.20, .5, 1.18, .20, .5, 1.24), (.52, .55, 1.45, .52, .55, 1.52)), dark=.15)],
                 ov=[dict(png=money(480, 640, "3年後｜残ったレン", "740万円", CYAN, 104), at="残ったレン", until="3年の合計"), dict(png=money(1440, 640, "3年後｜動いたダイチ", "690万円", AMBER, 104), at="動いた", until="3年の合計"),
                     dict(png=two("レン 720＋725＋740", "2,185万円", CYAN, "ダイチ 680＋685＋690", "2,055万円", AMBER, 100, 610), at="3年の合計"), dict(png=T((960, 815, "レンが 130万円 多い", 88, CYAN), box=(440, 745, 1480, 885)), at="130万円")]),
    "S11b": dict(shots=[dict(src="S", z=(.5, .42, 1.12, .5, .42, 1.0)), dict(src="Q", at="残ったレンの机", z=(.5, .5, 1.0, .5, .5, 1.12)), dict(src="M3", at="赤い字は", z=(.5, .46, 1.08, .5, .46, 1.2))],
                 ov=[dict(png=T((400, 200, "ダイチの3年", 72, WHITE), (400, 320, "月曜が、いやじゃない", 72, AMBER), box=(20, 120, 780, 400)), at="それでも", until="残ったレンの机"), dict(png=T((640, 480, "レンの字", 64, CYAN), box=(470, 415, 810, 545)), at="赤い字は"), dict(png=T((1340, 790, "若手の字", 64, AMBER), box=(1170, 725, 1510, 855)), at="若手の字も")]),

    "S12a": dict(shots=[dict(src=("I", "P"), z=((.29, .42, 1.15, .29, .42, 1.25), (.27, .44, 1.2, .27, .44, 1.3)), dark=.1), dict(src="N", at="残って得を", ss=3.2, sp=.3, z=(.5, .40, 1.0, .5, .40, 1.05)), dict(src="J", at="言えないまま", z=(.61, .32, 1.5, .61, .32, 1.7), dark=.1)],
                 ov=[dict(png=T((960, 110, "研究の結論ではなく、ふたりから見えた答え", 60, WHITE), box=(310, 50, 1610, 170)), at="研究の結論", until="残って得を"),
                     dict(png=answer("残って、得をしやすいのは", "年下の上司に、まちがいを 言える人", CYAN), at="残って得を", until="言えないまま"), dict(png=T((430, 190, "言えないまま残ると", 64, WHITE), (430, 310, "苦しくなる", 104, CYAN), box=(70, 120, 790, 410)), at="言えないまま")]),
    "S12b": dict(shots=[dict(src="G", z=(.40, .44, 1.1, .40, .44, 1.2), dark=.1), dict(src="P", at="上司の年だけ", z=(.5, .46, 1.0, .5, .46, 1.1), dark=.1)],
                 ov=[dict(png=answer("動いて、得をしやすいのは", "行った先に、ほしい仕事か 暮らしがある人", AMBER, 72), at=0, until="上司の年だけ"), dict(png=head("次の上司も、年下かもしれない", 80, y=78), at="次の上司")]),
    "S13a": dict(shots=[dict(src="A", still=True, z=(.52, .42, 1.0, .52, .42, 1.1)), dict(src="B", at="残るなら", z=(.48, .5, 1.0, .48, .48, 1.08), dark=.15)],
                 ov=[dict(png=T((960, 140, "48歳。上司が、10歳 年下になった", 80, WHITE), box=(270, 60, 1650, 220)), at=0, until="残るなら"), dict(png=pick(), at="残るなら"), dict(png=head("答えは、変わった？", 84, y=80), at="答えは")]),
    "S13b": dict(shots=[dict(src="A", still=True, z=(.52, .40, 1.0, .52, .42, 1.12), dark=.4)], ov=[dict(png=ending(), at=0)]),
}

if __name__ == "__main__":
    if "--props" in sys.argv:
        make_props()
    else:
        main(FOLDER, SCENES, amb=[("room", "S07b", "S08d", .5)], bgm_volume=0.10)
