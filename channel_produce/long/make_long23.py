"""長尺第23弾「変動金利で借りた男と、固定金利で借りた男」（第10弾＝家の回の続編）。部品は long_parts.py と make_long17.py。

    python channel_produce/long/make_long23.py            → 全部書き出して 完成.mp4
    python channel_produce/long/make_long23.py S01a S04c  → その場面だけ
    python channel_produce/long/make_long23.py --sheet    → 確認用の一覧（/tmp/sheet23_*.jpg）
"""
from long_parts import *  # noqa: F401,F403

FOLDER = next(HERE.glob("23_*"))
LIME = (190, 235, 160, 255)


def tag(s, col=AMBER):
    """左上の札。時期と場所が変わるところなので、部品のものより大きく"""
    im, d = R.layer()
    w = F(68).getlength(s)
    d.rounded_rectangle((60, 50, 60 + w + 84, 166), 14, fill=(8, 16, 36, 225))
    d.rectangle((60, 50, 78, 166), fill=col)
    d.text((112, 108), s, font=F(68), fill=WHITE, anchor="lm")
    return im


def people(n, title, label, col, y=430):
    """10人のうち n 人に色をつける"""
    im = T((960, y - 230, title, 72, WHITE), (960, y + 250, label, 92, col), box=(250, y - 300, 1670, y + 330))
    d = ImageDraw.Draw(im)
    for i in range(10):
        x, c = 960 + (i - 4.5) * 128, col if i < n else (92, 104, 130, 255)
        d.ellipse((x - 30, y - 130, x + 30, y - 70), fill=c)
        d.rounded_rectangle((x - 42, y - 58, x + 42, y + 100), 30, fill=c)
        if i < n < i + 1:      # 半端な人数（4人に1人＝10人のうち2.5人）は、右側だけ灰色に戻す
            cut = x - 42 + 84 * (n - i)
            im.paste((92, 104, 130, 255), (int(cut), int(y - 130)), im.crop((int(cut), int(y - 130), int(x + 44), int(y + 102))).convert("RGB").point(lambda v: v).convert("L").point(lambda v: 255 if v > 90 else 0))
    return im


def two(lab1, v1, lab2, v2, size=104, y=690):
    """左＝変動のダイチ（だいだい）、右＝固定のレン（水色）"""
    return merge(money(480, y, lab1, v1, AMBER, size), money(1440, y, lab2, v2, CYAN, size))


def plate(x, y, *rows):
    """まとめて1枚の板に置く。rows: (文字, 大きさ, 色)"""
    w = max(F(s).getlength(t) for t, s, _ in rows) / 2 + 48
    h = sum(s * 1.3 for _, s, _ in rows)
    items, yy = [], y - h / 2
    for t, s, c in rows:
        items.append((x, yy + s * .65, t, s, c))
        yy += s * 1.3
    return T(*items, box=(x - w, y - h / 2 - 26, x + w, y + h / 2 + 26))


def answer(small, *big, col, size=76, x=960, y=690):
    return plate(x, y, (small, 60, WHITE), *((b, size, col) for b in big))


def rate(now):
    """月の返済が増えていく棒（3通の封筒の上に置く）。now=出す本数"""
    im, d = R.layer()
    d.rounded_rectangle((90, 40, 1830, 800), 26, fill=(8, 16, 36, 225))
    vals = [("はじめ", 118813, "11万9千円"), ("1通目", 121175, "12万1千円"), ("2通目", 125106, "12万5千円"), ("3通目", 128972, "12万9千円"), ("次の金利", 132838, "13万3千円")]
    base, yy = 690, lambda v: 690 - (v - 110000) / 25000 * 480
    for i, (a, v, s) in enumerate(vals[:now]):
        x = 250 + i * 292
        c = (255, 96, 72, 255) if i == 4 else AMBER
        d.rounded_rectangle((x - 136, yy(v), x + 136, base), 10, fill=c)
        d.text((x, base - 50), s, font=F(50), fill=NAVY, anchor="mm")
        d.text((x, base + 52), a, font=F(56), fill=WHITE, anchor="mm")
    y = yy(129561)
    for x in range(110, 1590, 44):
        d.line((x, y, x + 26, y), fill=CYAN, width=7)
    d.text((1800, y - 50), "固定", font=F(56), fill=CYAN, anchor="rm", stroke_width=5, stroke_fill=NAVY)
    d.text((1800, y + 44), "13万円", font=F(56), fill=CYAN, anchor="rm", stroke_width=5, stroke_fill=NAVY)
    d.text((130, 84), "月の返済（金利が変わるたびに見直す契約で試算。棒は11万円から上だけ）", font=F(48), fill=GREY, anchor="lm")
    return im


SCENES = {
    # ---- 冒頭：夜の2軒。得をしている男が眠れず、固定の男は眠っている ----
    "S01a": dict(shots=[dict(src="A", ss=0, sp=.36, z=(.40, .50, 1.0, .40, .50, 1.12)), dict(src="L", at="10年で", z=(.5, .5, 1.05, .5, .48, 1.2)), dict(src="A", at="なのに", ss=2.6, sp=.45, z=(.46, .50, 1.15, .48, .46, 1.4))],
                 ov=[dict(png=plate(1430, 300, ("4500万円の家", 92, WHITE), ("変動金利で買った", 84, AMBER)), at=0, until="10年で"), dict(png=plate(960, 200, ("10年で、となりより", 72, WHITE), ("得をした", 150, AMBER)), at="10年で", until="なのに"), dict(png=plate(1500, 300, ("なのに、", 84, WHITE), ("眠れない", 130, AMBER)), at="眠れずに")]),
    "S01b": dict(shots=[dict(src="B", z=(.45, .5, 1.0, .44, .46, 1.18)), dict(src="B", at="でも、家族に", z=(.30, .55, 1.5, .28, .55, 1.75))],
                 ov=[dict(png=plate(1420, 190, ("同じ4500万円", 76, WHITE), ("固定金利で借りた", 84, CYAN)), at="同じ4500", until="でも、家族に"), dict(png=plate(1400, 200, ("家族に", 72, WHITE), ("言えないことがある", 88, CYAN)), at="でも、家族に")]),
    "S01c": dict(shots=[dict(src=("A", "B"), z=((.40, .46, 1.25, .40, .45, 1.35), (.43, .46, 1.25, .43, .45, 1.35)))], ov=[dict(png=subscribe("どっちが得か、毎週 図面にしています"), at="気になる")]),

    # ---- 10年前 ----
    "S02a": dict(shots=[dict(src="C", z=(.5, .5, 1.0, .5, .55, 1.12)), dict(src=("C", "C"), at="買ったのは", z=((.27, .72, 2.2, .27, .72, 2.35), (.73, .72, 2.2, .73, .72, 2.35)))],
                 ov=[dict(png=tag("10年前の冬", WHITE), at=0, until="買ったのは"), dict(png=merge(name(480, 130, "ダイチ 35歳", "年収600万円・娘5歳", AMBER), name(1440, 130, "レン 35歳", "年収600万円・娘5歳", CYAN)), at="35歳の")]),
    "S02b": dict(shots=[dict(src="D", z=(.5, .45, 1.0, .52, .42, 1.18)), dict(src="T1", at="金利は、", z=(.30, .5, 1.3, .30, .5, 1.4))],
                 ov=[dict(png=plate(470, 190, ("ダイチ", 72, WHITE), ("変動金利", 104, AMBER)), at="変動金利を", until="金利は、"), dict(png=plate(1570, 420, ("変動金利", 72, WHITE), ("0.6%", 130, AMBER), ("月 11万9千円", 96, AMBER)), at="0.6パーセント")]),
    "S02c": dict(shots=[dict(src="E", z=(.52, .5, 1.0, .58, .42, 1.18)), dict(src="T2", at="1.12", z=(.70, .5, 1.3, .70, .5, 1.4))],
                 ov=[dict(png=plate(400, 180, ("レン", 72, WHITE), ("固定金利", 104, CYAN)), at="固定金利を", until="1.12"), dict(png=plate(360, 420, ("固定金利", 72, WHITE), ("1.12%", 130, CYAN), ("月 13万円", 96, CYAN)), at="1.12", until="35年"), dict(png=plate(360, 420, ("月 13万円", 104, CYAN), ("35年、", 80, WHITE), ("変わらない", 80, WHITE)), at="35年")]),
    "S02d": dict(shots=[dict(src="F", z=(.5, .55, 1.0, .5, .56, 1.15)), dict(src="F", at="実がなるまで", z=(.5, .56, 1.15, .5, .52, 1.25))],
                 ov=[dict(png=plate(960, 150, ("差は、毎月 1万1千円", 96, WHITE)), at=0, until="ふたりは"), dict(png=plate(960, 90, ("柿の実がなるまで、8年", 92, LIME)), at="実がなるまで")]),

    # ---- 差の中身：海とプール ----
    "S03a": dict(shots=[dict(src="G", z=(.5, .5, 1.0, .5, .46, 1.14)), dict(src="G", at="ちょうど", z=(.46, .5, 1.3, .48, .44, 1.5))],
                 ov=[dict(png=tag("変動のダイチ"), at=0, until="浮いたお金"), dict(png=plate(400, 190, ("浮いたお金", 64, WHITE), ("1年で 13万円", 92, AMBER)), at="浮いたお金")]),
    "S03b": dict(shots=[dict(src="H", z=(.5, .5, 1.0, .5, .48, 1.1)), dict(src="H", at="となりは", z=(.42, .46, 1.35, .41, .44, 1.5))],
                 ov=[dict(png=tag("固定のレン", CYAN), at=0, until="となりは"), dict(png=say(440, 170, ["となりは、", "今年も 海なんだって"], (700, 420), 66), at="となりは", until="うちは、どうして"), dict(png=say(440, 170, ["うちは、どうして", "行かないの？"], (700, 420), 72), at="うちは、どうして")]),
    "S03c": dict(shots=[dict(src="H", z=(.66, .42, 1.5, .66, .40, 1.75))], ov=[dict(png=think(330, 200, ["安心のために、", "多く払っている"], (700, 340), CYAN, 68), at="安心のために")]),

    # ---- 変動の勝ち、に見えた8年 ----
    "S04a": dict(shots=[dict(src="J", z=(.5, .52, 1.5, .5, .50, 1.68))], ov=[dict(png=plate(960, 150, ("金利は、ほとんど動かない", 88, WHITE)), at="金利は")]),
    "S04b": dict(shots=[dict(src="I", z=(.5, .5, 1.0, .49, .47, 1.25))], ov=[dict(png=plate(1500, 260, ("8年で、となりより", 64, WHITE), ("100万円", 130, CYAN), ("多く払った", 72, WHITE)), at="8年で")]),
    "S04c": dict(shots=[dict(src=("G", "I"), z=((.56, .36, 1.35, .56, .35, 1.45), (.49, .48, 1.3, .49, .47, 1.4)))], ov=[dict(png=plate(960, 775, ("ここまでは、変動が得", 92, AMBER)), at="ここまで")]),

    # ---- 3通の封筒 ----
    "S05a": dict(shots=[dict(src="K", z=(.5, .5, 1.0, .55, .46, 1.18)), dict(src="K", at="返すお金が", z=(.50, .44, 1.7, .50, .43, 1.9))],
                 ov=[dict(png=tag("8年後"), at=0, until="返すお金が"), dict(png=plate(440, 300, ("返すお金が、月に", 64, WHITE), ("+2千円あまり", 92, AMBER)), at="返すお金が")]),
    "S05b": dict(shots=[dict(src="L", z=(.45, .5, 1.05, .5, .5, 1.25))], ov=[dict(png=rate(2), at=0, until="2通目"), dict(png=rate(3), at="2通目", until="その次の夏"), dict(png=rate(4), at="その次の夏")]),
    "S05c": dict(shots=[dict(src="A", ss=1.5, sp=.45, z=(.40, .50, 1.1, .40, .47, 1.3)), dict(src="L", at="13万3千円", z=(.5, .5, 1.1, .5, .5, 1.25)), dict(src="A", at="はじめて", still=True, z=(.47, .46, 1.5, .48, .44, 1.7))],
                 ov=[dict(png=tag("10年後。今夜"), at=0, until="13万3千円"), dict(png=rate(5), at="13万3千円", until="はじめて"), dict(png=plate(1490, 300, ("はじめて、", 72, WHITE), ("固定を 追いこした", 88, (255, 120, 92, 255))), at="はじめて")]),

    # ---- 眠れない理由と、調査・研究 ----
    "S06a": dict(shots=[dict(src="A", ss=2.8, sp=.3, z=(.40, .47, 1.5, .39, .44, 1.75)), dict(src="L", at="10年も", z=(.86, .6, 1.6, .84, .58, 1.85))],
                 ov=[dict(png=think(1500, 210, ["あと、いくら", "上がるんだ？"], (1130, 360), AMBER, 84), at="あと、いくら", until="10年も"), dict(png=plate(560, 200, ("いちども、", 76, WHITE), ("調べたことがない", 92, AMBER)), at="いちども")]),
    "S06b": dict(shots=[dict(src="S", z=(.5, .5, 1.0, .5, .5, 1.25), dark=.35)],
                 ov=[dict(png=source("住宅金融支援機構「住宅ローン利用者の実態調査」2026年6月調査"), at=0), dict(png=people(0, "新しく、家のお金を借りた人", "変動？ 固定？", WHITE), at="の、2026", until="新しく"), dict(png=people(6.6, "新しく、家のお金を借りた人", "3人に2人が、変動金利", AMBER), at="新しく", until="そして"), dict(png=people(0, "金利が変わる借り方をした人", "上がったら、いくら増える？", WHITE), at="そして", until="およそ半分"), dict(png=people(5, "金利が変わる借り方をした人", "およそ半分が「自信がない」", AMBER), at="およそ半分")]),

    # ---- 日曜の朝：10年分を足す ----
    "S07a": dict(shots=[dict(src="M", z=(.5, .5, 1.0, .5, .5, 1.08)), dict(src="M", at="レンが、となり", z=(.80, .46, 1.8, .80, .45, 1.95)), dict(src="M", at="お前は", z=(.55, .48, 1.15, .55, .47, 1.25))],
                 ov=[dict(png=tag("日曜日の朝"), at=0, until="レンが、となり"), dict(png=say(800, 150, ["お前は、いいよな。", "ずっと、同じで"], (470, 330), 72), at="お前は")]),
    "S07b": dict(shots=[dict(src="M", z=(.78, .46, 1.7, .78, .45, 1.9)), dict(src="N", at="ふたりは", z=(.5, .5, 1.0, .52, .52, 1.15))],
                 ov=[dict(png=say(520, 190, ["俺は、海の写真が", "うらやましかった"], (860, 420), 76), at="俺は", until="ふたりは"), dict(png=plate(960, 92, ("10年分を、足してみた", 84, WHITE)), at="10年分を")]),
    "S07c": dict(shots=[dict(src="N", z=(.52, .66, 1.7, .54, .68, 1.9), dark=.3), dict(src="N", at="合わせて", z=(.32, .42, 1.3, .32, .40, 1.5))],
                 ov=[dict(png=two("ダイチが払ったお金", "1,441万円", "レンが払ったお金", "1,555万円", 104, 250), at=0, until="残りのローン"), dict(png=plate(960, 560, ("変動が 114万円 少ない", 84, AMBER)), at="114万円", until="残りのローン"),
                     dict(png=two("ダイチの残りのローン", "3,321万円", "レンの残りのローン", "3,389万円", 104, 250), at="残りのローン", until="合わせて"), dict(png=plate(960, 560, ("変動が 68万円 少ない", 84, AMBER)), at="68万円", until="合わせて"),
                     dict(png=plate(1230, 290, ("114万円 ＋ 68万円", 68, WHITE), ("182万円", 150, AMBER)), at="合わせて", until="10年の勝負"), dict(png=plate(1430, 290, ("10年の勝負は", 72, WHITE), ("変動の勝ち", 124, AMBER)), at="10年の勝負")]),

    # ---- ひっくり返る：あと25年 ----
    "S08a": dict(shots=[dict(src="N", z=(.5, .5, 1.0, .5, .5, 1.06)), dict(src="N", at="レンが、", z=(.58, .56, 1.5, .58, .58, 1.75))], ov=[dict(png=plate(960, 110, ("でも、ローンは、あと 25年", 92, WHITE)), at="あと、25年", until="レンが、")]),
    "S08b": dict(shots=[dict(src="N", z=(.50, .74, 2.2, .50, .74, 2.6), dark=.35)], ov=[dict(png=plate(960, 140, ("次の金利 1.5% のまま、最後まで行くと", 72, WHITE)), at=0), dict(png=plate(960, 440, ("35年で払うお金は", 76, WHITE), ("変動が 16万円 少ないだけ", 116, AMBER)), at="たったの")]),
    "S08c": dict(shots=[dict(src="T", z=(.5, .5, 1.0, .5, .5, 1.1)), dict(src="O", at="ふたりは", ss=0, sp=.5, z=(.5, .48, 1.0, .5, .45, 1.1))],
                 ov=[dict(png=plate(960, 130, ("もう0.5% 上がって 2% なら", 84, WHITE)), at=0, until="ふたりは"), dict(png=plate(960, 730, ("固定が 220万円 得", 116, CYAN)), at="220万円", until="ふたりは"), dict(png=say(960, 100, "なんだ。まだ、決まってないのか", (610, 300), 64), at="なんだ")]),

    # ---- 答え（条件つき） ----
    "S09a": dict(shots=[dict(src=("G", "H"), z=((.56, .36, 1.3, .56, .36, 1.4), (.66, .40, 1.3, .66, .40, 1.42))), dict(src="A", at="変動で得を", still=True, z=(.44, .5, 1.2, .46, .48, 1.35)), dict(src="L", at="金利が1", z=(.5, .5, 1.15, .5, .5, 1.0), dark=.2)],
                 ov=[dict(png=plate(960, 110, ("研究の結論ではなく、ふたりから見えた答え", 60, WHITE)), at="研究の", until="変動で得を"), dict(png=answer("変動で、得をしやすい人", "浮いたお金を、", "残しておける", col=AMBER, x=1480, y=300), at="変動で得を", until="金利が1"), dict(png=plate(960, 300, ("金利が 1% 上がると", 64, WHITE), ("月 +1万6千円", 96, AMBER), ("それでも、暮らしが回る", 64, WHITE)), at="金利が1")]),
    "S09b": dict(shots=[dict(src="E", z=(.55, .46, 1.15, .57, .43, 1.3)), dict(src="B", at="そして", z=(.5, .48, 1.2, .46, .45, 1.4))],
                 ov=[dict(png=answer("固定で、得をしやすい人", "毎月の額が変わると、困る", col=CYAN, size=68, x=500, y=180), at=0, until="そして"), dict(png=answer("固定で、得をしやすい人", "金利のニュースで、眠れなくなる", col=CYAN, x=1200, y=170), at="そして")]),
    "S09c": dict(shots=[dict(src="K", z=(.50, .44, 1.6, .50, .43, 1.8)), dict(src="L", at="次に見直", z=(.5, .5, 1.0, .5, .5, 1.15), dark=.3)],
                 ov=[dict(png=plate(480, 220, ("いま、変動の人は", 68, WHITE), ("銀行の紙を見る", 88, AMBER)), at="いま", until="次に見直"), dict(png=plate(960, 250, ("1  次に見直される月", 92, WHITE)), at="次に見直"), dict(png=plate(960, 500, ("2  1%上がったら、月にいくら増えるか", 78, AMBER)), at="1パーセント")]),

    # ---- 結び ----
    "S10a": dict(shots=[dict(src="P", z=(.45, .5, 1.0, .50, .52, 1.2)), dict(src="Q", at="レンは", z=(.55, .5, 1.0, .57, .5, 1.08))],
                 ov=[dict(png=tag("その秋"), at=0, until="レンは"), dict(png=plate(1430, 150, ("旅行1回分を、ローンの口座へ", 60, AMBER)), at="旅行を", until="レンは"), dict(png=say(900, 125, ["うちはな、安心を、", "買ってたんだ"], (1290, 330), 66), at="うちはな")]),
    "S10b": dict(shots=[dict(src="Q", z=(.50, .46, 1.5, .49, .44, 1.75))], ov=[dict(png=say(440, 190, ["じゃあ、来年は、", "海も買って"], (800, 430), 80), at="じゃあ")]),
    "S10c": dict(shots=[dict(src="R", ss=0, sp=.6, z=(.5, .55, 1.15, .5, .56, 1.45))]),

    "S11a": dict(shots=[dict(src="O", ss=1.0, sp=.6, z=(.5, .47, 1.1, .5, .45, 1.2))], ov=[dict(png=subscribe("この動画が、良かったと思ったら"), at=0)]),
    "S11b": dict(shots=[dict(src="S", z=(.5, .5, 1.25, .5, .5, 1.0), dark=.45)], ov=[dict(png=plate(960, 130, ("あなたなら、どっち？", 100, WHITE)), at=0), dict(png=choice("変動", "固定", "買わない", y=420), at="変動なら")]),
    "S11c": dict(shots=[dict(src="R", still=True, z=(.5, .5, 1.1, .5, .5, 1.25), dark=.45)], ov=[dict(png=ending(), at=0)]),
}

if __name__ == "__main__":
    main(FOLDER, SCENES, amb=[("room", "S01a", "S01b", .5), ("room", "S05c", "S06a", .5), ("wave", "S03a", "S03a", .6)], bgm_volume=0.10)
