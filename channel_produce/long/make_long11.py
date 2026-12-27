"""長尺第11弾「同じ早期退職の募集。辞めたダイチと、残ったレン」。部品は long_parts.py"""
from long_parts import *  # noqa: F401,F403

FOLDER = next(HERE.glob("11_*"))


def card(company, who):
    """名刺（工場の名前と自分の名前だけ）"""
    im, d = R.layer()
    d.rounded_rectangle((620, 90, 1300, 470), 12, fill=(252, 250, 244, 255), outline=(170, 160, 140, 255), width=5)
    d.text((960, 190), company, font=F(56), fill=(60, 60, 60, 255), anchor="mm")
    d.text((960, 330), who, font=F(120), fill=(20, 24, 40, 255), anchor="mm")
    return im


SCENES = {
    "S01a": dict(shots=[dict(src="A", z=(.54, .40, 1.4, .54, .40, 1.55)), dict(src="A", at="1500万円", z=(.39, .44, 1.7, .39, .45, 1.9)), dict(src="A", at="同じ紙を", z=(.54, .45, 1.45, .54, .44, 1.2))],
                 ov=[dict(png=head("50歳。いま辞めれば", 88, y=130), at=0, until="1500万円"), dict(png=money(1500, 220, "退職金に、上乗せ", "1500万円", AMBER, 150), at="1500万円", until="同じ紙を"),
                     dict(png=head("同じ紙を、2人が受け取った", 84, y=130), at="同じ紙を")]),
    "S01b": dict(shots=[dict(src=("A", "A"), z=((.39, .42, 1.6, .39, .42, 1.7), (.69, .42, 1.6, .69, .42, 1.7))), dict(src=("F", "F"), at="10年後", still=True, z=((.27, .27, 1.8, .27, .27, 1.88), (.74, .27, 1.8, .74, .27, 1.88)))],
                 ov=[dict(png=T((480, 130, "辞めた", 110, AMBER), box=(270, 55, 690, 210)), at=0, until="10年後"), dict(png=T((1440, 130, "残った", 110, CYAN), box=(1230, 55, 1650, 210)), at="レンは", until="10年後"),
                     dict(png=head("10年後、得をしたのは？", 96, AMBER, y=130), at="10年後")]),
    "S01c": dict(shots=[dict(src="B", ss=0, sp=.8, z=(.5, .45, 1.1, .48, .44, 1.3)), dict(src="F", at="10年ちがい", still=True, z=(.77, .34, 2.0, .78, .34, 2.15)), dict(src="B", at="俺は", still=True, z=(.47, .40, 1.9, .47, .39, 2.2))],
                 ov=[dict(png=think(1530, 250, ["俺は、何の人", "なんだろう"], (1200, 420), AMBER, 76), at="俺は")]),

    "S02a": dict(shots=[dict(src="E", z=(.62, .12, 1.9, .66, .12, 2.0)), dict(src="A", at="会社は", z=(.69, .43, 1.6, .69, .43, 1.75)), dict(src="A", at="それでも", z=(.39, .43, 1.6, .39, .44, 1.8))],
                 ov=[dict(png=head("年収は、2人とも 800万円", 88, y=130), at="年収は", until="会社は"), dict(png=head("会社は、黒字だった", 92, AMBER, y=130), at="会社は", until="それでも"),
                     dict(png=head("50歳以上に、募集", 92, y=130), at="50歳以上")]),
    "S02b": dict(shots=[dict(src="E", z=(.60, .1, 1.9, .68, .1, 1.9), dark=.25), dict(src="E", at="人数は", z=(.80, .20, 2.2, .86, .20, 2.4), dark=.25), dict(src="E", at="その、およそ", z=(.86, .20, 2.4, .80, .20, 2.0), dark=.35)],
                 ov=[dict(png=source("東京商工リサーチ 2025年度 上場企業の早期・希望退職募集"), at=0), dict(png=money(420, 300, "募集した会社", "46社", WHITE, 130), at="46社"),
                     dict(png=money(940, 300, "人数", "2万人超", WHITE, 130), at="2万人"), dict(png=money(1530, 300, "46社のうち、黒字", "約7割", AMBER, 130), at="その、およそ")]),
    "S02c": dict(shots=[dict(src="A", z=(.41, .42, 1.6, .41, .42, 1.75)), dict(src="A", at="レンは", z=(.66, .42, 1.6, .66, .42, 1.75))],
                 ov=[dict(png=think(1400, 230, ["いまなら、まだ、", "やり直せる"], (1080, 420), AMBER, 72), at="いまなら", until="レンは"),
                     dict(png=think(540, 230, ["いま辞めたら、", "何も残らない"], (860, 420), CYAN, 72), at="いま辞めたら")]),

    "S03a": dict(shots=[dict(src="A", z=(.39, .40, 1.5, .39, .41, 1.65), dark=.15), dict(src="C", at="名刺の箱", still=True, z=(.88, .76, 2.4, .87, .75, 2.9)), dict(src="A", at="28年", z=(.39, .33, 1.8, .39, .32, 2.0), dark=.15)],
                 ov=[dict(png=tag("ダイチ｜辞めるほうを選んだ"), at=0), dict(png=head("最後の日", 92, y=230), at=0, until="名刺の箱"), dict(png=head("名刺の箱を、残していった", 80, y=240), at="名刺の箱", until="28年"),
                     dict(png=head("名前の横に、いつも、会社の名前", 76, y=240), at="名前の横")]),
    "S03b": dict(shots=[dict(src="E", z=(.14, .30, 2.6, .17, .30, 2.4)), dict(src="E", at="ふた月目", z=(.14, .30, 2.4, .10, .26, 2.7), dark=.45), dict(src="B", at="はんとし", still=True, z=(.62, .45, 1.15, .6, .45, 1.3), dark=.15)],
                 ov=[dict(png=tag("1か月目"), at=0, until="ふた月目"), dict(png=merge(tag("2か月目"), head("電話が、鳴らない", 92, y=240)), at="ふた月目", until="はんとし"),
                     dict(png=merge(tag("半年"), money(1400, 260, "断られた会社", "30社超", AMBER, 150)), at="はんとし")]),
    "S03c": dict(shots=[dict(src="B", ss=0, sp=.9, z=(.52, .45, 1.0, .5, .45, 1.15)), dict(src="B", at="紙に", still=True, z=(.42, .52, 2.4, .42, .53, 2.8)), dict(src="B", at="ダイチの", ss=2.2, sp=.7, z=(.48, .42, 1.3, .47, .42, 1.45))],
                 ov=[dict(png=tag("病院の受付"), at=0), dict(png=head("職業", 120, AMBER, y=240), at="職業を", until="ダイチの")]),
    "S03d": dict(shots=[dict(src="B", still=True, z=(.47, .40, 1.9, .47, .39, 2.3))], ov=[dict(png=think(1530, 250, ["俺は、何の人", "なんだろう"], (1200, 420), AMBER, 80), at=0)]),

    "S04a": dict(shots=[dict(src="C", ss=0, sp=.7, z=(.5, .5, 1.0, .5, .5, 1.1)), dict(src="C", at="募集で", still=True, z=(.38, .52, 1.6, .38, .53, 1.75)), dict(src="C", at="そのあと", still=True, z=(.70, .45, 1.6, .70, .45, 1.8))],
                 ov=[dict(png=tag("レン｜残るほうを選んだ", CYAN), at=0), dict(png=T((960, 270, "8人", 130, WHITE), box=(780, 180, 1140, 365)), at="8人いた", until="4人に"),
                     dict(png=T((820, 270, "8人 → 4人", 130, CYAN), box=(420, 180, 1220, 365)), at="4人に")]),
    "S04b": dict(shots=[dict(src="C", still=True, z=(.40, .4, 1.1, .40, .4, 1.25), dark=.3), dict(src="C", at="そのあと", still=True, z=(.62, .36, 1.35, .64, .36, 1.5), dark=.3)],
                 ov=[dict(png=source("Trevor & Nyberg（2008）Academy of Management Journal／アメリカの会社の研究"), at=0), dict(png=T((960, 170, "人を減らした会社では、", 80, WHITE), (960, 285, "自分から辞める人が、増えやすい", 80, AMBER), box=(300, 100, 1620, 355)), at="人を減らした")]),
    "S04c": dict(shots=[dict(src="C", still=True, z=(.30, .45, 1.6, .32, .45, 1.8)), dict(src="C", at="夜9時", ss=0, sp=.7, z=(.5, .5, 1.0, .5, .5, 1.1)), dict(src="C", at="ひとり", still=True, z=(.70, .42, 1.8, .70, .42, 2.0))],
                 ov=[dict(png=tag("夜 9時", CYAN), at="夜9時"), dict(png=head("仕事の量は、減らない", 88, y=140), at=0, until="夜9時")]),
    "S04d": dict(shots=[dict(src="C", ss=2.6, sp=.6, z=(.62, .47, 1.25, .62, .46, 1.4)), dict(src="C", at="となりの", still=True, z=(.86, .74, 2.2, .87, .75, 3.0))],
                 ov=[dict(png=think(560, 250, ["あのとき、", "辞めていれば"], (1000, 430), CYAN, 76), at=0, until="となりの"), dict(png=head("ダイチの、名刺の箱", 84, AMBER, y=150), at="ダイチの")]),
    "S05a": dict(shots=[dict(src=("B", "C"), still=True, z=((.5, .42, 1.5, .5, .42, 1.65), (.70, .45, 1.5, .70, .45, 1.65))), dict(src=("B", "C"), at="残った男", still=True, z=((.48, .38, 1.9, .48, .38, 2.0), (.70, .42, 1.9, .70, .42, 2.05)))],
                 ov=[dict(png=T((480, 140, "行く場所がない朝", 84, AMBER), box=(90, 70, 870, 215)), at=0), dict(png=T((1440, 140, "帰れない夜", 84, CYAN), box=(1170, 70, 1710, 215)), at="残った男")]),

    "S06a": dict(shots=[dict(src="D", z=(.24, .36, 1.9, .40, .36, 1.9)), dict(src="D", at="年収は", z=(.49, .36, 1.5, .49, .36, 1.65))],
                 ov=[dict(png=tag("8か月目｜町の小さな工場"), at=0), dict(png=money(1510, 260, "ダイチの年収", "480万円", AMBER, 130), at="年収は")]),
    "S06b": dict(shots=[dict(src="D", z=(.49, .34, 1.7, .49, .34, 1.85)), dict(src="D", at="若い", z=(.24, .36, 2.0, .24, .36, 2.2)), dict(src="D", at="黙った", z=(.68, .36, 2.0, .68, .36, 2.2)), dict(src="D", at="会社の名前", z=(.46, .4, 1.15, .46, .4, 1.3), dark=.1)],
                 ov=[dict(png=say(500, 210, "前の会社では、俺が…", (820, 400), 74), at=0, until="若い"), dict(png=head("会社の名前は、役に立たない", 84, y=130), at="会社の名前")]),
    "S06c": dict(shots=[dict(src="D", z=(.60, .72, 1.8, .55, .72, 1.6)), dict(src="D", at="ダイチは", z=(.49, .5, 1.7, .49, .52, 1.95)), dict(src="D", at="3時間後", z=(.45, .5, 1.3, .48, .5, 1.05))],
                 ov=[dict(png=head("機械が、止まった", 92, y=130), at=0, until="ダイチは"), dict(png=head("3時間後、動いた", 100, AMBER, y=130), at="3時間後")]),
    "S06d": dict(shots=[dict(src="D", z=(.60, .36, 1.6, .60, .36, 1.75)), dict(src="D", at="会社の名前", z=(.49, .35, 1.8, .49, .34, 2.1))],
                 ov=[dict(png=say(600, 190, ["ダイチさん、これ、", "教えてください"], (1080, 400), 76), at="ダイチさん", until="会社の名前"), dict(png=head("初めて、自分の名前で", 92, AMBER, y=130), at="自分の名前")]),

    "S07a": dict(shots=[dict(src="H", z=(.26, .50, 2.0, .27, .50, 2.2), dark=.3), dict(src="H", at="きのう", z=(.28, .48, 2.2, .25, .48, 2.0), dark=.3)],
                 ov=[dict(png=tag("レン 55歳｜役職が外れた", CYAN), at=0), dict(png=money(480, 290, "レンの年収", "600万円", CYAN, 130), at="600万円", until="きのう"), dict(png=head("部下が、上司になった", 88, y=240), at="きのう")]),
    "S07b": dict(shots=[dict(src="H", z=(.5, .5, 1.0, .55, .5, 1.15)), dict(src="H", at="新人の", z=(.66, .5, 1.8, .66, .5, 2.0)), dict(src="H", at="誰に", z=(.62, .4, 1.5, .62, .4, 1.7))],
                 ov=[dict(png=tag("毎朝、いちばん先に", CYAN), at=0, until="新人の"), dict(png=head("誰にも、頼まれていない仕事", 84, y=130), at="誰に")]),

    "S08a": dict(shots=[dict(src="E", z=(.45, .5, 1.0, .47, .52, 1.12)), dict(src="E", at="会社の前で", z=(.47, .62, 1.7, .48, .62, 1.95))], ov=[dict(png=tag("10年後｜60歳、レンの定年の日", WHITE), at=0)]),
    "S08b": dict(shots=[dict(src=("F", "F"), still=True, z=((.27, .27, 1.8, .27, .27, 1.88), (.74, .27, 1.8, .74, .27, 1.88))), dict(src="F", at="ダイチは", still=True, z=(.36, .27, 1.85, .36, .27, 1.95)), dict(src="F", at="レンは", still=True, z=(.66, .27, 1.85, .66, .27, 1.95)), dict(src=("F", "F"), at="残ったレン", still=True, z=((.27, .27, 1.8, .27, .27, 1.88), (.74, .27, 1.8, .74, .27, 1.88)))],
                 ov=[dict(png=head("10年分の、給料＋上乗せ", 84, y=130), at="10年分", until="ダイチは"), dict(png=money(1420, 210, "ダイチ（上乗せも入れて）", "約6000万円", AMBER, 124), at="ダイチは", until="残ったレン"),
                     dict(png=money(480, 210, "レン", "7000万円", CYAN, 124), at="レンは", until="残ったレン"), dict(png=head("残ったレンが、約1000万円多い", 100, CYAN, y=140), at="残ったレン")]),
    "S08c": dict(shots=[dict(src="F", still=True, z=(.34, .27, 1.85, .34, .27, 1.95)), dict(src="F", at="レンは", still=True, z=(.66, .27, 1.85, .66, .27, 1.95)), dict(src="F", at="あしたから", still=True, z=(.68, .27, 1.95, .69, .27, 2.1))],
                 ov=[dict(png=say(1380, 260, "お前の勝ちだな", (960, 500), 80), at=0, until="ダイチが"), dict(png=say(480, 230, ["今日、名刺を、", "返してきたんだ"], (1080, 500), 74), at="今日、", until="あしたから"),
                     dict(png=say(480, 220, ["あしたから、俺、", "何の人なんだろうな"], (1050, 500), 72), at="あしたから")]),
    "S08d": dict(shots=[dict(src="F", still=True, z=(.28, .27, 1.9, .28, .27, 2.05)), dict(src="B", at="10年前", still=True, z=(.5, .42, 1.2, .48, .41, 1.45), dark=.1)], ov=[dict(png=tag("10年前｜病院の受付"), at="10年前")]),
    "S08e": dict(shots=[dict(src="F", ss=0, sp=.6, z=(.5, .5, 1.0, .5, .52, 1.12)), dict(src="F", at="大きな", still=True, z=(.49, .60, 2.2, .49, .61, 2.6))],
                 ov=[dict(png=card("町の製作所", "ダイチ"), at="大きな")]),
    "S08f": dict(shots=[dict(src="F", still=True, z=(.30, .36, 1.5, .30, .36, 1.6)), dict(src="F", at="名刺は", still=True, z=(.5, .42, 1.25, .5, .42, 1.35)), dict(src="F", at="お前の名前", ss=2.0, sp=.7, z=(.52, .42, 1.1, .54, .42, 1.25))],
                 ov=[dict(png=say(1330, 220, ["うちで、若い連中に、", "図面を教えてくれないか"], (980, 420), 72), at=0, until="名刺は"), dict(png=say(960, 170, "名刺は、いらない", (620, 340), 80), at="名刺は", until="お前の名前"),
                     dict(png=say(960, 180, ["お前の名前だけ、", "持ってきてくれ"], (650, 350), 76), at="お前の名前")]),

    "S09a": dict(shots=[dict(src=("B", "E"), still=True, z=((.49, .40, 1.6, .49, .40, 1.75), (.61, .55, 1.7, .61, .55, 1.85))), dict(src="E", at="早いか", z=(.5, .52, 1.2, .48, .5, 1.0))],
                 ov=[dict(png=T((480, 150, "50歳", 120, AMBER), box=(290, 65, 670, 235)), at="ダイチは", until="早いか"), dict(png=T((1440, 150, "60歳", 120, CYAN), box=(1250, 65, 1630, 235)), at="レンは", until="早いか"),
                     dict(png=head("早いか、遅いかの違い", 92, y=130), at="早いか")]),
    "S09b": dict(shots=[dict(src="G", z=(.55, .5, 1.0, .54, .5, 1.12)), dict(src="G", at="誰かに", z=(.54, .42, 1.6, .54, .42, 1.75)), dict(src="G", at="これは", z=(.72, .42, 1.4, .74, .42, 1.55))],
                 ov=[dict(png=head("残ったのは、誰かに教えられること", 76, y=120), at="誰かに", until="これは"), dict(png=T((960, 120, "研究の結論ではなく、2人の10年から見えた答え", 60, GREY), box=(230, 60, 1690, 180)), at="これは")]),
    "S10a": dict(shots=[dict(src="A", z=(.54, .45, 1.0, .54, .45, 1.12), dark=.45), dict(src="G", at="番号だけ", z=(.55, .5, 1.1, .55, .48, 1.25), dark=.3)],
                 ov=[dict(png=head("50歳のあなたに、同じ紙が来たら？", 80, y=150), at=0, until="番号だけ"), dict(png=choice("辞める", "残る", y=460), at="辞めるなら", until="番号だけ"),
                     dict(png=head("番号だけでも、コメントで", 80, y=120, x=760), at="番号だけ")]),
    "S10b": dict(shots=[dict(src="F", ss=2.0, sp=.45, z=(.52, .34, 1.1, .54, .34, 1.18), dark=.3)], ov=[dict(png=ending(), at=0)]),
}

if __name__ == "__main__":
    main(FOLDER, SCENES, amb=[("room", "S04c", "S04d", .5)])
