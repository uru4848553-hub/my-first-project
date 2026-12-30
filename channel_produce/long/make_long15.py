"""長尺第15弾「45歳で元の会社に戻った男と、残った男」。部品は long_parts.py

紙・図面の文字は、動く写真に付いて動くように、make_props() で写真そのものに書きこむ（C1・C2・K1・K2・K3）。
    python channel_produce/long/make_long15.py --props   → 文字入りの写真を作り直す
"""
from long_parts import *  # noqa: F401,F403

FOLDER = next(HERE.glob("15_*"))
SRC = FOLDER / "seedance_src"
INK = (34, 38, 52, 255)
PEN = (20, 40, 120, 255)
# かなで読ませる言葉を、字幕だけ元の表記に戻す
R.SHOW.update({"にせんにじゅうごねん": "2025年", "6月の、よる": "6月の夜", "そのよる": "その夜", "止まったよる": "止まった夜", "そと": "外"})


# ---------- 写真に書きこむ紙と図面 ----------
def on_paper(base, sheet, quad, out, tone=None):
    """sheet（白地の RGBA）を quad（左上・右上・右下・左下、0〜1）に合わせて変形し、紙の陰影を残して重ねる"""
    import cv2
    im = cv2.imread(str(SRC / f"{base}.jpg")).astype(np.float32)
    h, w = im.shape[:2]
    if tone is not None:
        im = np.clip(im * np.float32(tone), 0, 255)
    s = np.asarray(sheet).astype(np.float32)
    sh, sw = s.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), np.float32([[x * w, y * h] for x, y in quad]))
    s = cv2.warpPerspective(s, M, (w, h), flags=cv2.INTER_AREA)
    a = s[..., 3:4] / 255
    cv2.imwrite(str(SRC / f"{out}.jpg"), np.clip(im * (1 - a) + im * (s[..., 2::-1] / 255) * a, 0, 255).astype(np.uint8), [1, 94])


def offer(signed):
    im = Image.new("RGBA", (1000, 1240), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    d.text((500, 130), "入社の条件", font=F(92), fill=INK, anchor="mm")
    d.line((90, 215, 910, 215), fill=INK, width=6)
    d.text((90, 330), "年収", font=F(70), fill=INK, anchor="lm")
    d.text((910, 340), "720万円", font=F(150), fill=INK, anchor="rm")
    d.text((90, 520), "退職金の年数", font=F(58), fill=INK, anchor="lm")
    d.text((90, 610), "ゼロから 数え直し", font=F(74), fill=INK, anchor="lm")
    d.text((90, 860), "名前", font=F(62), fill=INK, anchor="lm")
    d.line((90, 1010, 640, 1010), fill=INK, width=6)
    if signed:
        d.text((250, 935), "ダイチ", font=F(110), fill=PEN, anchor="lm")
    return im


FIX = [("26.11", "カバー 形変更"), ("26.08", "部品 生産終了"), ("26.03", "油もれ 対策"), ("25.10", "軸受 変更"), ("25.05", "夜間停止 対策"), ("24.12", "配線 見直し"),
       ("24.07", "部品 生産終了"), ("24.02", "ボルト 太く"), ("23.09", "音 対策"), ("23.04", "軸受 変更"), ("22.10", "ギヤ 材質変更"), ("22.05", "止め具 追加")]


def drawing(rows, names):
    """図面の右下：上に直した記録、下に設計した人のわく"""
    im = Image.new("RGBA", (1000, 1300), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    if rows:
        d.rectangle((0, 0, 996, 65 * 13), outline=INK, width=4)
        for x, s in ((130, "直した日"), (500, "直した所"), (858, "直した人")):
            d.text((x, 33), s, font=F(38), fill=INK, anchor="mm")
        for i, (a, b) in enumerate(FIX):
            y = 65 * (i + 1)
            d.line((0, y, 996, y), fill=INK, width=3)
            d.text((130, y + 33), a, font=F(42), fill=INK, anchor="mm")
            d.text((290, y + 33), b, font=F(42), fill=INK, anchor="lm")
            d.text((858, y + 33), "レン", font=F(50), fill=PEN, anchor="mm")
        for x in (260, 720):
            d.line((x, 0, x, 65 * 13), fill=INK, width=3)
    top = 65 * 13 + 40
    hh = (1296 - top) / len(names)
    d.rectangle((0, top, 996, 1296), outline=INK, width=8)
    d.line((300, top, 300, 1296), fill=INK, width=5)
    for i, n in enumerate(names):
        y = top + hh * i
        if i:
            d.line((0, y, 996, y), fill=INK, width=5)
        d.text((150, y + hh / 2), "設計", font=F(100), fill=INK, anchor="mm")
        d.text((648, y + hh / 2), n, font=F(150), fill=PEN, anchor="mm")
    return im


def retouch():
    """昼休みの机の緑のびんを、すき通った水のびんに。レンの家の明かりを消した写真（H2）も作る"""
    import cv2
    g0 = SRC / "G0.jpg"
    if not g0.exists():
        g0.write_bytes((SRC / "G.jpg").read_bytes())
    im = cv2.imread(str(g0))
    h, w = im.shape[:2]
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = np.zeros((h, w), np.float32)
    for x0, x1, y0, y1 in ((.315, .37, .46, .66), (.64, .69, .50, .66)):
        a, b, c, d = int(y0 * h), int(y1 * h), int(x0 * w), int(x1 * w)
        q = hsv[a:b, c:d]
        m[a:b, c:d] = ((q[..., 0] > 32) & (q[..., 0] < 95) & (q[..., 1] > 70)).astype(np.float32)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9))), (0, 0), 3)[..., None]
    v = im.max(2, keepdims=True).astype(np.float32)
    water = np.clip(v * .75 + 70, 0, 235) * np.float32([1.04, 1.0, .93])
    cv2.imwrite(str(SRC / "G.jpg"), np.clip(im * (1 - m) + water * m, 0, 255).astype(np.uint8), [1, 94])
    im = cv2.imread(str(SRC / "H.jpg")).astype(np.float32)
    h, w = im.shape[:2]
    grey = im.mean(2, keepdims=True)
    dark = (im * .35 + grey * .65) * np.float32([.36, .25, .19])
    dark = np.minimum(dark, 46 + dark * .12)                                             # 電灯の光を消す
    yy, xx = np.mgrid[0:h, 0:w]
    glow = np.exp(-(((xx / w - .66) / .13) ** 2 + ((yy / h - .52) / .25) ** 2))[..., None]        # 画面の青い光だけ残す
    cv2.imwrite(str(SRC / "H2.jpg"), np.clip(dark + grey * glow * np.float32([.34, .24, .15]), 0, 255).astype(np.uint8), [1, 94])


def make_props():
    retouch()
    q = [(.243, .318), (.503, .100), (.735, .625), (.482, .870)]
    on_paper("C", offer(False), q, "C1")
    on_paper("C", offer(True), q, "C2")
    k = [(.430, .105), (.755, .105), (.755, .815), (.430, .815)]
    on_paper("K", drawing(False, ["ダイチ"]), k, "K1")
    on_paper("K", drawing(True, ["ダイチ"]), k, "K2")
    on_paper("K", drawing(False, ["ダイチ", "レン"]), k, "K3", tone=(1.38, 1.14, 1.0))      # 新しい白い図面・昼の光


# ---------- 画面に重ねる札 ----------
def badge(x, y, who, no, col, sub):
    """社員証"""
    im, d = R.layer()
    d.rounded_rectangle((x - 250, y - 150, x + 250, y + 150), 26, fill=(246, 248, 252, 255), outline=col, width=9)
    d.rounded_rectangle((x - 60, y - 132, x + 60, y - 112), 10, fill=(150, 160, 178, 255))
    d.text((x, y - 62), who, font=F(62), fill=(12, 22, 48, 255), anchor="mm")
    d.text((x, y + 32), no, font=F(92), fill=(12, 22, 48, 255), anchor="mm")
    d.text((x, y + 110), sub, font=F(44), fill=(90, 100, 120, 255), anchor="mm")
    return im


def job(x, y):
    """会社の求人のページ"""
    im, d = R.layer()
    d.rounded_rectangle((x - 400, y - 220, x + 400, y + 200), 22, fill=(248, 250, 253, 255))
    d.rounded_rectangle((x - 400, y - 220, x + 400, y - 140), 22, fill=(40, 90, 150, 255))
    d.text((x, y - 180), "設計部｜社員をさがしています", font=F(46), fill=WHITE, anchor="mm")
    d.text((x, y - 70), "設計（経験者）", font=F(68), fill=(12, 22, 48, 255), anchor="mm")
    d.text((x, y + 70), "年収 720万円〜", font=F(100), fill=(200, 60, 30, 255), anchor="mm")
    return im


def count(n):
    im, d = R.layer()
    d.rounded_rectangle((90, 300, 560, 640), 30, fill=PLATE, outline=CYAN, width=6)
    d.text((325, 385), "直した回数", font=F(58), fill=WHITE, anchor="mm")
    d.text((325, 530), n, font=F(170), fill=CYAN, anchor="mm")
    return im


Dl, Rn = (.32, .36), (.72, .36)
SCENES = {
    # ---- 冒頭約30秒：会議室の1つの場面だけ。ダイチが、紙に名前を書くか、書かないか ----
    "S01a": dict(shots=[dict(src="A", ss=0, sp=.6, z=(.40, .40, 1.15, .40, .42, 1.3)), dict(src="B", at="45歳の", ss=0, sp=.5, z=(.5, .5, 1.0, .5, .46, 1.12))],
                 ov=[dict(png=T((960, 150, "年収 −60万円", 170, AMBER), box=(330, 30, 1590, 270)), at=0, until="45歳の"), dict(png=T((330, 160, "45歳", 110, WHITE), box=(130, 70, 530, 250)), at="45歳の"),
                     dict(png=T((1560, 160, "5年前に辞めた会社", 66, WHITE), box=(1230, 100, 1890, 220)), at="5年前に")]),
    "S01b": dict(shots=[dict(src="A", ss=1.2, sp=.7, z=(.62, .40, 1.45, .60, .40, 1.55)), dict(src="C1", at="出された年収", z=(.46, .36, 1.35, .47, .37, 1.5)), dict(src="B", at="いまの会社は", ss=1.0, sp=.6, z=(.5, .42, 1.25, .5, .42, 1.35))],
                 ov=[dict(png=say(660, 170, "うちに、戻らないか", (1300, 330), 80), at=0, until="出された年収"),
                     dict(png=merge(money(330, 240, "戻ったら", "720万円", AMBER, 110), money(1590, 240, "いまの会社", "780万円", WHITE, 110)), at="いまの会社は")]),
    "S01c": dict(shots=[dict(src="C1", z=(.50, .52, 1.3, .52, .54, 1.45)), dict(src="A", at="書かなければ", ss=2.2, sp=.7, z=(.45, .46, 1.3, .45, .47, 1.42)), dict(src="C1", at="ペンを", z=(.70, .50, 2.0, .68, .52, 2.25))],
                 ov=[dict(png=T((1560, 160, "書く  →  戻る", 84, AMBER), box=(1200, 80, 1900, 240)), at=0, until="書かなければ"), dict(png=T((960, 130, "書かない  →  いまのまま", 84, CYAN), box=(430, 50, 1490, 210)), at="書かなければ", until="ペンを")]),

    "S02a": dict(shots=[dict(src="B", ss=0, sp=.5, z=(.5, .30, 1.5, .5, .30, 1.6), dark=.15), dict(src="Q", at="その会社には", z=(.72, .42, 1.6, .72, .42, 1.75)), dict(src="Q", at="戻った男と", z=(.52, .46, 1.0, .52, .46, 1.12))],
                 ov=[dict(png=head("下がるのに戻るのは、損？", 88, y=130), at=0, until="その会社には"), dict(png=T((500, 200, "辞めずに残った同期", 76, WHITE), (500, 330, "レン", 110, CYAN), box=(110, 120, 890, 420)), at="その会社には", until="戻った男と"),
                     dict(png=merge(T((490, 260, "戻った男", 88, AMBER), box=(260, 180, 720, 340)), T((1400, 260, "残った男", 88, CYAN), box=(1170, 180, 1630, 340))), at="戻った男と"), dict(png=head("得をするのは、どっち？", 88, y=90), at="得をする")]),
    "S02b": dict(shots=[dict(src="P", z=(.5, .52, 1.0, .5, .52, 1.12))],
                 ov=[dict(png=source("厚生労働省「令和7年 雇用動向調査」45〜49歳で転職した人（戻った人だけの数字ではない）"), at=0),
                     dict(png=money(560, 260, "給料が増えた人", "41%", AMBER, 150), at="給料が増えた"), dict(png=money(1360, 260, "減った人", "30%", CYAN, 150), at="減った人も")]),
    "S02c": dict(shots=[dict(src="B", ss=0, sp=.5, z=(.5, .34, 1.15, .5, .33, 1.2), dark=.15), dict(src="B", at="いまの答え", still=True, z=(.5, .33, 1.2, .5, .32, 1.32), dark=.2)],
                 ov=[dict(png=head("あなたなら、どうする？", 92, y=120), at=0, until="いまの答え"), dict(png=choice("戻る", "戻らない", y=470), at=0), dict(png=head("いまの答えを、覚えておく", 84, y=120), at="いまの答え")]),

    "S03a": dict(shots=[dict(src="R1", z=(.5, .5, 1.0, .5, .48, 1.12)), dict(src="R1", at="5年前", z=(.50, .40, 1.6, .50, .40, 1.75))],
                 ov=[dict(png=tag("いまの会社｜ロボットの設計"), at=0), dict(png=money(1500, 260, "5年前  650万円", "いま 780万円", AMBER, 92), at="5年前")]),
    "S03b": dict(shots=[dict(src="R1", z=(.30, .36, 1.7, .32, .36, 1.85)), dict(src="R2", at="辞める前", z=(.5, .5, 1.05, .5, .5, 1.18)), dict(src="N", at="20年使われる", z=(.22, .45, 2.3, .25, .45, 2.15))],
                 ov=[dict(png=head("2年で、新しいものに", 84, y=130), at="2年も", until="辞める前"), dict(png=tag("辞める前の18年"), at="辞める前"), dict(png=head("20年、使われる機械", 96, AMBER, y=240), at="20年使われる")]),
    "S03c": dict(shots=[dict(src="C1", z=(.47, .42, 1.7, .47, .46, 2.1)), dict(src="B", at="それでも", ss=2.0, sp=.5, z=(.5, .26, 1.5, .5, .27, 1.7)), dict(src="C2", at="ダイチは、紙", z=(.56, .60, 1.4, .56, .60, 1.65))],
                 ov=[dict(png=head("もう一度、長く残るものを", 84, AMBER, y=130), at="もう一度", until="ダイチは、紙")]),

    "S04a": dict(shots=[dict(src="E", z=(.40, .5, 1.05, .42, .5, 1.15)), dict(src="E", at="となりの席", z=(.70, .44, 1.6, .70, .44, 1.75))],
                 ov=[dict(png=tag("4月｜元の会社の、設計部"), at=0, until="となりの席"), dict(png=name(560, 250, "レン", "会社に残った、同期", CYAN), at="残った同期")]),
    "S04b": dict(shots=[dict(src="E", z=(.55, .42, 1.25, .56, .42, 1.4)), dict(src="E", at="でも", z=(.50, .42, 1.5, .49, .41, 1.6), dark=.1)],
                 ov=[dict(png=say(1010, 150, "おかえり", (1330, 380), 96), at=0, until="でも"), dict(png=badge(930, 235, "新入社員", "No. 3817", GREY, "この春に入社"), at="その春の"), dict(png=badge(1530, 235, "ダイチ", "No. 3818", AMBER, "この春に入社"), at="渡された")]),
    "S04c": dict(shots=[dict(src="E", z=(.42, .38, 1.8, .41, .37, 2.0))], ov=[dict(png=T((1330, 170, "18年いた会社で", 78, WHITE), (1330, 300, "いちばん新しい人", 100, AMBER), box=(830, 90, 1830, 380)), at="いちばん")]),

    "S05a": dict(shots=[dict(src="F", z=(.5, .46, 1.05, .5, .46, 1.18)), dict(src="F", at="それ、", z=(.60, .50, 1.7, .60, .50, 1.85))],
                 ov=[dict(png=say(1330, 160, "前は、こうだったけど", (860, 270), 76), at=0, until="ダイチが言うと"), dict(png=say(1450, 200, ["それ、5年前の、", "やり方なんです"], (1080, 400), 72), at="それ、")]),
    "S05b": dict(shots=[dict(src="G", z=(.62, .46, 1.35, .62, .46, 1.48)), dict(src="G", at="ダイチも", z=(.24, .42, 2.0, .23, .42, 2.25))],
                 ov=[dict(png=tag("昼休み"), at=0, until="ダイチも"), dict(png=think(1370, 230, "何の話だろう", (960, 330), AMBER, 80), at="分かった")]),
    "S05c": dict(shots=[dict(src="P", z=(.60, .60, 1.35, .56, .60, 1.45), dark=.25), dict(src="P", at="1年目", z=(.62, .62, 1.9, .66, .62, 2.1), dark=.3), dict(src="P", at="でも、そのあと", z=(.42, .62, 1.9, .5, .62, 2.1), dark=.3)],
                 ov=[dict(png=source("Arnold ほか（2021）アメリカの大きな小売の会社の、管理職を調べた研究"), at=0), dict(png=head("元の会社に、戻った人は？", 84, y=180), at=0, until="1年目"), dict(png=money(560, 270, "1年目の評価", "同じくらい", WHITE, 104), at="1年目"),
                     dict(png=T((1390, 215, "そのあと、より伸びたのは", 54, WHITE), (1390, 320, "社内で昇進した人・外から来た人", 60, CYAN), box=(890, 150, 1890, 390)), at="でも、そのあと")]),
    "S05d": dict(shots=[dict(src="F", z=(.37, .30, 1.6, .37, .30, 1.75), dark=.15), dict(src="Q", at="給料の額", z=(.42, .42, 1.6, .41, .42, 1.75), dark=.1), dict(src="Q", at="ここまでは", z=(.50, .46, 1.0, .50, .46, 1.12), dark=.1)],
                 ov=[dict(png=head("戻るだけでは、続きは始まらない", 78, y=130), at="戻っただけ", until="給料の額"), dict(png=T((1360, 170, "給料は、決まった", 84, WHITE), box=(960, 90, 1760, 250)), at="給料の額", until="ここまでは"), dict(png=T((1360, 350, "居場所は、まだ", 84, AMBER), box=(960, 270, 1760, 430)), at="居場所は", until="ここまでは"), dict(png=T((490, 230, "不利に見える", 84, AMBER), box=(200, 150, 780, 310)), at="ここまでは")]),

    "S06a": dict(shots=[dict(src="Q", z=(.72, .40, 1.6, .72, .40, 1.75)), dict(src="H", at="6月の", z=(.55, .5, 1.0, .57, .5, 1.12)), dict(src="H", at="家の食卓", z=(.68, .50, 1.5, .69, .50, 1.65))],
                 ov=[dict(png=T((480, 200, "会社に、残った男", 84, CYAN), box=(80, 110, 880, 290)), at=0, until="6月の"), dict(png=tag("6月の夜｜レンの家", CYAN), at="6月の")]),
    "S06b": dict(shots=[dict(src="H", z=(.60, .52, 1.25, .60, .52, 1.35)), dict(src="H", at="23年", z=(.71, .46, 1.9, .71, .46, 2.15))],
                 ov=[dict(png=job(520, 330), at=0, until="23年"), dict(png=money(1480, 220, "残ったレンの年収", "690万円", CYAN, 104), at="残ったレンの年収", until="23年"),
                     dict(png=T((430, 200, "23年 勤めた自分", 68, WHITE), (430, 310, "690万円", 104, CYAN), box=(80, 130, 780, 390)), at="23年"), dict(png=T((430, 500, "外から来る人", 68, WHITE), (430, 610, "720万円", 104, AMBER), box=(80, 430, 780, 690)), at="そとから")]),
    "S06c": dict(shots=[dict(src="H", z=(.72, .46, 2.1, .72, .46, 2.3)), dict(src="Q", at="いまの年収だけ", z=(.52, .46, 1.0, .52, .46, 1.1), dark=.15), dict(src="H2", at="残ったレンは、何も", z=(.62, .5, 1.3, .60, .5, 1.1))],
                 ov=[dict(png=think(520, 260, ["辞めた男が、", "残った俺より、高い"], (960, 420), CYAN, 76), at="辞めた男が", until="いまの年収だけ"), dict(png=merge(money(490, 240, "戻ったダイチ", "720万円", AMBER, 104), money(1400, 240, "残ったレン", "690万円", CYAN, 104)), at="いまの年収だけ", until="残ったレンは、何も")]),

    "S07a": dict(shots=[dict(src="N", z=(.20, .45, 2.35, .25, .45, 2.15)), dict(src="R2", at="ダイチが", z=(.46, .42, 1.3, .46, .42, 1.45))], ov=[dict(png=tag("7月｜古い機械の、作り直し", WHITE), at=0, until="ダイチが"), dict(png=head("設計したのは、ダイチ", 88, AMBER, y=130), at="ダイチが")]),
    "S07b": dict(shots=[dict(src="I", still=True, z=(.45, .45, 1.1, .42, .43, 1.2)), dict(src="I", at="それ、", still=True, z=(.28, .32, 1.9, .28, .32, 2.05))],
                 ov=[dict(png=say(1440, 170, ["俺の機械です。", "俺に、やらせてください"], (960, 420), 70), at="それ、")]),
    "S07c": dict(shots=[dict(src="I", ss=0, sp=.7, z=(.60, .42, 1.3, .62, .40, 1.45)), dict(src="I", at="お前の", still=True, z=(.72, .30, 2.0, .72, .30, 2.15)), dict(src="I", at="5年、いなかった", still=True, z=(.72, .28, 2.6, .72, .28, 2.8))],
                 ov=[dict(png=say(500, 200, "お前の機械じゃない", (900, 330), 80), at="お前の", until="5年、いなかった"), dict(png=say(480, 220, ["5年、", "いなかっただろ"], (860, 380), 92), at="5年、いなかった")]),
    "S07d": dict(shots=[dict(src="I", ss=2.0, sp=.6, z=(.5, .48, 1.0, .5, .46, 1.1)), dict(src="I", at="ダイチは", ss=4.0, sp=.3, z=(.29, .30, 1.9, .29, .31, 2.1), dark=.1)], ov=[]),

    "S08a": dict(shots=[dict(src="J", ss=0, sp=.7, z=(.5, .5, 1.0, .5, .5, 1.12)), dict(src="K1", at="右下の", z=(.59, .62, 1.5, .595, .69, 2.0))], ov=[dict(png=tag("その夜｜設計部"), at=0, until="右下の")]),
    "S08b": dict(shots=[dict(src="K2", z=(.595, .61, 1.7, .595, .555, 1.75)), dict(src="K2", at="直した人は", z=(.67, .46, 2.1, .67, .30, 2.1)), dict(src="J", at="数えると", ss=2.6, sp=.5, z=(.53, .32, 1.7, .53, .32, 1.9)), dict(src="K2", at="全部、", z=(.47, .36, 1.4, .49, .36, 1.5))],
                 ov=[dict(png=count("12回"), at="12回")]),
    "S08c": dict(shots=[dict(src="N", z=(.55, .5, 1.05, .57, .48, 1.2)), dict(src="N", at="部品が", z=(.60, .38, 1.7, .60, .37, 1.85)), dict(src="N", at="この機械を", z=(.5, .45, 1.3, .5, .45, 1.1))],
                 ov=[dict(png=T((960, 100, "ダイチのいない、5年", 80, WHITE), box=(500, 35, 1420, 165)), at="ダイチの"), dict(png=T((960, 235, "守っていたのは、レン", 80, CYAN), box=(500, 172, 1420, 300)), at="守っていた")]),
    "S08d": dict(shots=[dict(src="J", ss=3.4, sp=.35, z=(.53, .34, 1.35, .53, .32, 1.55), dark=.1)], ov=[]),

    "S09a": dict(shots=[dict(src="L", z=(.5, .5, 1.0, .52, .5, 1.12)), dict(src="L", at="12回", z=(.42, .36, 1.8, .42, .36, 1.95)), dict(src="L", at="ありがとう", z=(.55, .45, 1.4, .57, .45, 1.55))],
                 ov=[dict(png=tag("次の日、朝いちばん", WHITE), at=0, until="12回"), dict(png=say(1400, 180, ["12回、全部、", "お前だったんだな"], (1040, 340), 76), at="12回", until="俺だけの"), dict(png=say(1380, 180, ["俺だけの機械じゃ、", "なかった"], (1040, 340), 76), at="俺だけの", until="ありがとう")]),
    "S09b": dict(shots=[dict(src="K2", z=(.60, .40, 1.5, .60, .34, 1.6)), dict(src="L", at="それから", z=(.68, .50, 1.7, .68, .48, 1.85)), dict(src="L", at="求人、", z=(.69, .44, 2.3, .69, .44, 2.5))], ov=[dict(png=say(470, 200, ["お前も、720万円で、", "戻ったのか"], (850, 380), 76), at="お前も", until="俺より"), dict(png=say(470, 200, ["俺より、30万、", "高いんだな"], (850, 380), 80), at="俺より")]),
    "S09c": dict(shots=[dict(src="L", z=(.42, .33, 2.2, .42, .33, 2.35)), dict(src="L", at="なあ、", z=(.54, .44, 1.35, .54, .44, 1.48)), dict(src="R1", at="そとの会社では", z=(.5, .42, 1.3, .5, .42, 1.45)), dict(src="L", at="出さなければ", z=(.43, .36, 1.9, .43, .36, 2.05))],
                 ov=[dict(png=say(1430, 170, ["この12回、紙に書いて、", "部長に見せないか"], (930, 330), 70), at="この12回", until="そとの会社では"), dict(png=tag("転職先の会社で、覚えたこと"), at="そとの会社では", until="出さなければ"), dict(png=say(1370, 190, ["出さなければ、", "誰にも、見えない"], (1010, 360), 78), at="出さなければ")]),
    "S09d": dict(shots=[dict(src="L", z=(.55, .5, 1.25, .55, .5, 1.1)), dict(src="L", at="ダイチが", z=(.42, .36, 1.6, .42, .36, 1.45))],
                 ov=[dict(png=say(1000, 150, "作り直しは、ふたりでやろう", (830, 330), 78), at=0, until="ダイチが"), dict(png=T((1380, 200, "外で覚えた、伝え方", 84, AMBER), box=(920, 120, 1840, 280)), at="そとで")]),

    "S10a": dict(shots=[dict(src="M", z=(.45, .45, 1.05, .47, .45, 1.15)), dict(src="M", at="12回分", z=(.64, .48, 1.6, .65, .46, 1.75)), dict(src="M", at="部長は", z=(.72, .34, 2.0, .72, .34, 2.2))],
                 ov=[dict(png=tag("秋｜会議室", CYAN), at=0, until="12回分"), dict(png=T((420, 190, "日付", 78, WHITE), (420, 310, "直した理由", 78, WHITE), (420, 430, "止めずにすんだ時間", 78, CYAN), box=(20, 110, 820, 510)), at="12回分", until="部長は"),
                     dict(png=say(470, 210, ["ここまでとは、", "知らなかった"], (900, 380), 80), at="ここまで")]),
    "S10b": dict(shots=[dict(src="Q", z=(.72, .40, 1.5, .72, .40, 1.65)), dict(src="Q", at="ダイチも", z=(.52, .46, 1.0, .52, .46, 1.1))],
                 ov=[dict(png=tag("次の春", WHITE), at=0), dict(png=money(480, 330, "レンの年収", "690 → 720万円", CYAN, 92), at="レンの年収", until="ダイチも"), dict(png=merge(money(500, 240, "ダイチの年収", "720万円のまま", AMBER, 84), money(1420, 240, "レンの年収", "690 → 720万円", CYAN, 84)), at="ダイチも")]),
    "S10c": dict(shots=[dict(src="R1", z=(.5, .46, 1.15, .5, .46, 1.25), dark=.2), dict(src="Q", at="退職金", z=(.52, .46, 1.0, .52, .46, 1.1), dark=.25)],
                 ov=[dict(png=merge(money(500, 220, "ダイチ｜5年の給料の合計", "3,800万円", AMBER, 96), money(1420, 220, "レン｜5年の給料の合計", "3,340万円", CYAN, 96)), at="離れていた", until="合わせて"), dict(png=money(960, 240, "離れていた5年の給料", "ダイチが 460万円 多い", AMBER, 100), at="合わせて", until="退職金"),
                     dict(png=money(480, 240, "退職金の年数", "ダイチ 1年", AMBER, 104), at="ダイチは、まだ"), dict(png=money(1440, 240, "退職金の年数", "レン 24年", CYAN, 104), at="レンが24年")]),
    "S10d": dict(shots=[dict(src="O", z=(.5, .5, 1.0, .52, .5, 1.12)), dict(src="K3", at="右下の", z=(.59, .62, 1.4, .595, .69, 1.9))], ov=[dict(png=tag("2人とも、47歳の夏", WHITE), at=0, until="右下の")]),

    "S11a": dict(shots=[dict(src="G", z=(.24, .42, 2.0, .25, .42, 2.15)), dict(src="H", at="居場所のある", z=(.71, .46, 1.9, .71, .46, 2.05)), dict(src="Q", at="となりの席", z=(.52, .46, 1.12, .52, .46, 1.0))],
                 ov=[dict(png=T((1370, 170, "レンより、高い給料", 72, WHITE), (1370, 300, "居場所が、ない", 92, AMBER), box=(970, 90, 1770, 380)), at=0, until="居場所のある"),
                     dict(png=T((500, 170, "居場所は、ある", 80, WHITE), (500, 300, "値段が、ない", 92, CYAN), box=(100, 90, 900, 380)), at="居場所のある", until="となりの席"), dict(png=head("となりの席なのに、見えなかった", 80, y=130), at="となりの席")]),
    "S11b": dict(shots=[dict(src="O", z=(.54, .46, 1.15, .54, .46, 1.0)), dict(src="O", at="戻るなら", z=(.42, .36, 1.7, .42, .36, 1.8)), dict(src="O", at="残るなら", z=(.66, .36, 1.7, .66, .36, 1.8))],
                 ov=[dict(png=T((960, 110, "戻るなら", 60, WHITE), (960, 215, "外で覚えたことを、生かせる場所があるか", 68, AMBER), box=(230, 50, 1690, 280)), at="戻るなら", until="残るなら"), dict(png=T((960, 110, "残るなら", 60, WHITE), (960, 215, "守ってきた仕事を、見える形にできるか", 68, CYAN), box=(230, 50, 1690, 280)), at="残るなら"),
                     dict(png=T((960, 120, "研究の結論ではなく、2人から見えた答え", 60, GREY), box=(330, 60, 1590, 180)), at="研究の結論", until="戻るなら")]),
    "S12a": dict(shots=[dict(src="C1", z=(.46, .44, 1.0, .46, .44, 1.12)), dict(src="B", at="戻るなら", ss=0, sp=.4, z=(.5, .34, 1.15, .5, .32, 1.25), dark=.15)],
                 ov=[dict(png=T((1560, 170, "45歳のあなたなら？", 76, WHITE), box=(1190, 90, 1900, 250)), at=0, until="年収は、"), dict(png=T((1580, 150, "年収 −60万円", 76, AMBER), (1580, 260, "退職金 数え直し", 66, WHITE), box=(1250, 80, 1905, 330)), at="年収は、", until="戻るなら"),
                     dict(png=choice("戻る", "戻らない", y=470), at="戻るなら"), dict(png=head("答えは、変わった？", 88, y=120), at="答えは"), ]),
    "S12b": dict(shots=[dict(src="O", z=(.54, .20, 1.2, .54, .20, 1.35), dark=.4)], ov=[dict(png=ending(), at=0)]),
}

if __name__ == "__main__":
    if "--props" in sys.argv:
        make_props()
    else:
        main(FOLDER, SCENES, amb=[("room", "S08a", "S08b", .5)], bgm_volume=0.10)
