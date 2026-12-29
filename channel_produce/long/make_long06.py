"""長尺第6弾「年収1000万でも、給料日前に苦しい理由」の場面の絵（1920×1080）。

python channel_produce/long/make_long06.py → channel_produce/long/06_給料日前/media/S01a_絵.png …
同期4人（45歳）：1階 ケンタ300万／2階 ユイ500万／3階 ショウ700万／4階 リク1000万。金額は物語のための例。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from parts_1211 import (AMBER, bldg, LINE, LINE_DIM, WHITE, arrow, bars, big_number, bubble, canvas, card,  # noqa: E402
                        ending, half_half, heading, person, quiz, reason, research, room_say, save_all,
                        set_cast, strength, text, tower)

INCOMES = ["年収300万", "年収500万", "年収700万", "年収1000万"]
NAMES = ["ケンタ", "ユイ", "ショウ", "リク"]
LEFT = ["2,000円", "3万円", "1万円", "5,000円"]
set_cast(INCOMES, NAMES)
OUT = HERE / "06_給料日前" / "media"


def passbook(highlight=None, head="給料日の前日、口座の残り"):
    """4人の通帳を並べる"""
    def make():
        im, d = canvas()
        heading(d, head, y=120, color=WHITE)
        for i in range(4):
            x = 240 + i * 380
            on = highlight is None or i in highlight
            col = AMBER if (highlight is not None and i in highlight) else (LINE if on else LINE_DIM)
            d.rounded_rectangle([x, 300, x + 300, 700], radius=18, outline=col, width=6)
            text(d, (x + 150, 350), f"{i + 1}F {NAMES[i]}", 40, fill=col)
            text(d, (x + 150, 410), INCOMES[i], 34, fill=LINE_DIM)
            d.line([(x + 30, 460), (x + 270, 460)], fill=LINE_DIM, width=2)
            text(d, (x + 150, 520), "残り", 34, fill=WHITE if on else LINE_DIM)
            text(d, (x + 150, 600), LEFT[i] if on else "？", 56, fill=col)
        return im
    return make


def wallets(d, items, y=420):
    """財布（口座）を横に並べる。items: [(名前, 金額, 色, 鍵)]"""
    n = len(items)
    for k, (lab, amt, col, lock) in enumerate(items):
        x = 960 + (k - (n - 1) / 2) * 420
        d.rounded_rectangle([x - 170, y, x + 170, y + 260], radius=20, outline=col, width=6)
        text(d, (x, y + 70), lab, 42, fill=col)
        text(d, (x, y + 160), amt, 52, fill=WHITE)
        if lock:
            d.rectangle([x + 110, y - 40, x + 170, y + 10], outline=AMBER, width=5)
            d.arc([x + 118, y - 80, x + 162, y - 20], 180, 360, fill=AMBER, width=5)


def r_htm(d, step=1):
    text(d, (960, 230), "給料日までお金がもたない家", 50, fill=WHITE)
    for k in range(10):
        x = 510 + k * 100
        hit = k < 4
        col = (AMBER if (step >= 2 and k < 3) else LINE) if hit else LINE_DIM
        d.rectangle([x - 35, 380, x + 35, 520], outline=col, width=5)
        d.polygon([(x - 45, 380), (x, 330), (x + 45, 380)], outline=col)
    text(d, (710, 590), "3割〜4割", 56, fill=LINE)
    if step >= 2:
        text(d, (960, 720), "そのうち 3分の2 は、家や年金の積み立てを持つ", 48, fill=AMBER)


def r_unayama(d):
    bars([("1か月ほどで\n使われた", 0.1, "約1割", AMBER), ("残った", 0.9, "約9割", LINE)], top=200, base=760)(d)
    text(d, (960, 960), "2020年 10万円の給付", 38, fill=LINE_DIM)


def r_kubota(d):
    text(d, (960, 230), "280万の銀行口座", 56, fill=WHITE)
    wallets(d, [("普通預金 少ない", "すぐ使った", AMBER, False), ("普通預金 多い", "あまり使わない", LINE, False)], y=380)
    text(d, (960, 800), "株や定期預金を持っていても、普通預金が少ない人はすぐ使った", 40, fill=WHITE)


def r_fed(d):
    bars([("2.5万ドル\n未満", 0.21, "21%", LINE), ("2.5〜5万", 0.39, "39%", LINE), ("5〜10万", 0.55, "55%", LINE),
          ("10万ドル\n以上", 0.75, "75%", AMBER)], top=200, base=740)(d)
    text(d, (960, 960), "3か月分の生活費を貯えている人（世帯の年収別）", 38, fill=LINE_DIM)


def r_fed2(d):
    r_fed(d)
    text(d, (760, 300), "10万ドル以上でも 4人に1人は", 48, fill=AMBER)
    text(d, (760, 370), "3か月分の貯えがない", 48, fill=AMBER)


def s02b():
    im, d = canvas()
    for k in range(4):
        person(d, 600 + k * 240, 760, h=300, color=LINE, width=5)
    d.ellipse([890, 820, 1030, 880], outline=AMBER, width=5)
    text(d, (960, 940), "カップ麺1つを4人で", 40, fill=AMBER)
    text(d, (960, 200), "23年前｜同じ寮・同じ380円の定食", 50, fill=WHITE)
    return im


def s03b():
    return room_say(0, "給料日の前日", None, ["家賃 6万5千円", "残り 2,000円"])()


def s05b_split():
    im, d = canvas()
    text(d, (960, 200), "ユイの財布", 50, fill=WHITE)
    wallets(d, [("生活の口座", "3万円", LINE, False), ("学費の口座", "300万円", AMBER, True)])
    return im


def s05d():
    im, d = canvas()
    text(d, (960, 200), "洗濯機が壊れた", 56, fill=WHITE)
    wallets(d, [("学費の口座", "手をつけない", AMBER, True), ("カード", "分割払い", LINE, False)])
    return im


def s06c():
    im, d = canvas()
    text(d, (960, 200), "心の会計（セイラー）", 50, fill=LINE)
    wallets(d, [("生活の財布", "給料", LINE, False), ("ごほうびの財布", "ボーナス", LINE, False),
                ("未来の財布", "学費", AMBER, True)])
    text(d, (960, 820), "同じ1万円でも、どの財布かで使い方が変わる", 44, fill=WHITE)
    return im


def s07c():
    im, d = canvas()
    heading(d, "3F ショウ｜給料が入ると、先に出ていく", y=120, color=AMBER)
    rows = [("住宅ローン", "11万円"), ("積み立て投資", "3万円"), ("車のローン", "2万円"), ("保険", "2万円")]
    for k, (a, b) in enumerate(rows):
        y = 300 + k * 130
        text(d, (700, y), a, 52, fill=WHITE, anchor="lm")
        text(d, (1250, y), b, 56, fill=AMBER, anchor="rm")
        arrow(d, (1320, y), (1480, y), color=LINE, width=5)
    text(d, (960, 900), "残り 1万円", 60, fill=LINE)
    return im


def s07d():
    im, d = canvas()
    text(d, (960, 200), "ショウの財布", 50, fill=WHITE)
    wallets(d, [("家・投資", "増えている", LINE, True), ("すぐ使えるお金", "1万円", AMBER, False)])
    return im


def s08d():
    im, d = canvas()
    heading(d, "4F リク｜上がっていく暮らし", y=120, color=AMBER)
    for k, s in enumerate(["広い家", "私立の学校", "車", "付き合い"]):
        x, y = 420 + k * 360, 700 - k * 110
        d.rectangle([x - 130, y, x + 130, y + 90], outline=AMBER if k == 3 else LINE, width=5)
        text(d, (x, y + 45), s, 44, fill=WHITE)
    text(d, (960, 900), "一度上げた暮らしは、下げにくい", 50, fill=LINE)
    return im


def s09d():
    im, d = canvas()
    heading(d, "苦しさの中身", y=120, color=WHITE)
    for i, s in enumerate(["暮らしそのものが重い", "使っていい財布が薄い", "お金が資産の形で固まる", "暮らしの大きさが重い"]):
        y = 820 - i * 170
        text(d, (520, y), f"{i + 1}F {NAMES[i]}", 50, fill=LINE, anchor="lm")
        text(d, (900, y), s, 54, fill=WHITE, anchor="lm")
    return im


def s10c():
    im, d = canvas()
    text(d, (960, 200), "あなたも計算してみてほしい", 50, fill=LINE)
    text(d, (960, 420), "普通預金の残り", 70, fill=WHITE)
    d.line([(560, 500), (1360, 500)], fill=WHITE, width=6)
    text(d, (960, 580), "1か月の生活費", 70, fill=WHITE)
    text(d, (960, 800), "1より小さければ、給料日暮らしの形", 52, fill=AMBER)
    return im


def s10f():
    im, d = canvas()
    text(d, (960, 200), "すぐ使えるお金を、少しだけ厚く", 56, fill=WHITE)
    for k, (lab, h) in enumerate([("0か月", 20), ("0.5か月", 90), ("1か月", 170)]):
        x = 600 + k * 360
        d.rectangle([x - 120, 760 - h, x + 120, 760], fill=AMBER if k else LINE_DIM)
        text(d, (x, 820), lab, 44, fill=WHITE)
    d.line([(400, 760), (1520, 760)], fill=WHITE, width=4)
    text(d, (960, 930), "急な出費を、分割ではなく、そのまま払える", 44, fill=LINE)
    return im


def s10g():
    im, d = canvas()
    bldg(d, x=700, w=520)
    d.rectangle([600, 870, 1320, 900], fill=AMBER)
    text(d, (960, 960), "どの階にも、足元にクッションを", 46, fill=AMBER)
    return im


def s11c():
    return tower([0, 1, 2, 3], "それぞれが守っているもの", [(0, "今日の暮らし"), (1, "子どもの未来"), (2, "20年後の家"),
                                                     (3, "家族の今")])()


SCENES = {
    "S01a": research("給料日までもたない家（アメリカ）", "2014年", lambda d: r_htm(d, 1)),
    "S01b": research("給料日までもたない家（アメリカ）", "2014年", lambda d: r_htm(d, 2)),
    "S01c": card("", ["お金がないのと、", "すぐ使えるお金がないのは、違う"], amber=(1,), size=80),
    "S02a": tower(None, "同じ年に、同じ会社に入った同期の4人"),
    "S02b": s02b,
    "S02c": tower([0, 1, 2, 3], "23年後、45歳", [(0, "年収300万 ケンタ"), (1, "年収500万 ユイ"), (2, "年収700万 ショウ"),
                                             (3, "年収1000万 リク")]),
    "S02d": card("", ["年収が3倍違えば、", "苦しさも3倍違う？"], amber=(1,), size=96),
    "S02e": card("", ["苦しさの差は、", "年収の差ほど大きくない"], amber=(1,), size=90),
    "S02f": passbook(set(), "給料日の前日、4人の口座をのぞく"),
    "S03a": room_say(0, "手取り 月20万円", None, ["年収300万", "手取り 月20万円"]),
    "S03b": s03b,
    "S03c": room_say(0, "夜7時のスーパー", "値段を見てから、かごに入れる"),
    "S03d": room_say(0, "急な出費", "カードの分割で払おう"),
    "S03e": card("", ["ケンタに10万円が入ったら、", "どうなる？"], amber=(1,), size=84),
    "S04a": card("2020年", ["すべての人に、", "10万円"], amber=(1,), size=110),
    "S04b": card("研究｜10万円の給付と消費（2021年）", ["届いた日が、市町村ごとに", "ばらばらだった"], amber=(1,), size=76),
    "S04c": research("10万円の給付と消費", "2021年", r_unayama),
    "S04d": research("280万口座の研究", "2021年", r_kubota),
    "S04e": research("280万口座の研究", "2021年", r_kubota),
    "S04f": room_say(0, "10万円", "たまっていた電気代と、歯医者に", ["ぜいたくではない"]),
    "S04g": strength(0, "お金の管理が下手？", "1円単位で組み立てる力"),
    "S04h": reason(1, "苦しさを決めるのは、", "すぐ使えるお金の厚さ"),
    "S05a": room_say(1, "夫と子ども2人", None, ["年収500万", "子ども 2人"]),
    "S05b": room_say(1, "給料日の前日", None, ["残り 3万円", "習い事の引き落とし後"]),
    "S05c": s05b_split,
    "S05d": s05d,
    "S05e": quiz(["300万円の貯金があるのに、", "分割の手数料を払う。"], ["損", "得", "どちらとも言えない"]),
    "S06a": card("", ["計算だけなら、", "損だ"], amber=(1,), size=110),
    "S06b": card("行動経済学者 セイラー", ["人はお金を、", "1つの財布では考えない"], amber=(1,), size=84),
    "S06c": s06c,
    "S06d": half_half("財布を分けると、少し損をする", "正しい", "違う"),
    "S06e": s05b_split,
    "S06f": strength(1, "ちぐはぐな人？", "守るお金に鍵をかける力"),
    "S06g": reason(2, "使っていい財布が空なら、", "お金があっても苦しい"),
    "S07a": room_say(2, "郊外の家", None, ["年収700万", "家 3,500万円"]),
    "S07b": room_say(2, "給料日の前日", None, ["残り 1万円"]),
    "S07c": s07c,
    "S07d": s07d,
    "S07e": card("研究｜2014年", ["資産のある", "給料日暮らし"], amber=(1,), size=110),
    "S07f": s07d,
    "S07g": strength(2, "見栄で家を買った？", "未来に先に払う力"),
    "S07h": reason(3, "資産が増えるほど、", "すぐ使えるお金は減ることも"),
    "S08a": room_say(3, "都心のマンション", None, ["年収1000万", "子どもは私立中学"]),
    "S08b": room_say(3, "給料日の前日", None, ["残り 5,000円"]),
    "S08c": passbook({0, 2, 3}),
    "S08d": s08d,
    "S08e": card("", ["思い込みを、", "数字でひっくり返す"], amber=(1,), size=96),
    "S08f": research("アメリカの中央銀行の調査", "2026年", r_fed),
    "S08g": research("アメリカの中央銀行の調査", "2026年", r_fed2),
    "S08h": strength(3, "お金の心配がない？", "大きな荷物を運び続ける力"),
    "S08i": reason(4, "年収と一緒に、", "暮らしの重さも上がる"),
    "S09a": passbook(set()),
    "S09b": passbook(None),
    "S09c": card("", ["年収は3倍以上。", "残りは、ほとんど同じ"], amber=(1,), size=96),
    "S09d": s09d,
    "S09e": card("", ["ケンタは今日を守り、", "リクは家族の明日を運ぶ"], amber=(1,), size=84),
    "S10a": card("", ["どの階でも、", "給料日前を楽にする方法は？"], amber=(1,), size=84),
    "S10b": card("", ["年収を上げることではなく、", "すぐ使えるお金を少し厚く"], amber=(1,), size=80),
    "S10c": s10c,
    "S10d": s10c,
    "S10e": research("給料日までもたない家（アメリカ）", "2014年", lambda d: r_htm(d, 1)),
    "S10f": s10f,
    "S10g": s10g,
    "S11a": s02b,
    "S11b": passbook(None, "今も、給料日の前日は少しだけあの頃に似ている"),
    "S11c": s11c,
    "S11d": card("", ["苦しさの差は、年収ではなく", "何を守っているかの差"], amber=(1,), size=80),
    "S11e": card("", ["あなたは、", "何階でした？"], amber=(1,), size=110),
    "S11f": ending,
}

if __name__ == "__main__":
    save_all(SCENES, OUT)
