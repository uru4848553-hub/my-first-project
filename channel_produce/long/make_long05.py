"""長尺第5弾「同じ会議、4つの席から見えている世界」の場面の絵（1920×1080）。

python channel_produce/long/make_long05.py → channel_produce/long/05_同じ会議/media/S01a_絵.png …
同じ設計部の4人（長尺第2弾の2年前）。会議室は上から見た図で、ホワイトボード側が部長、入口側が平社員。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from parts_1211 import (AMBER, LINE, LINE_DIM, WHITE, arrow, bars, big_number, bubble, canvas, card,  # noqa: E402
                        count_people, ending, half_half, heading, person, quiz, reason, research, room_say,
                        save_all, set_cast, strength, text, tower)

ROLES = ["平社員", "係長", "課長", "部長"]
NAMES = ["ミナト", "アオイ", "タクヤ", "ジュン"]
YEN = ["約1,900円", "約2,500円", "約3,300円", "約4,000円"]
set_cast(ROLES, NAMES)
OUT = HERE / "05_同じ会議" / "media"

# 会議室（上から見た図）：席の位置と、名前を書く向き（1＝右、-1＝左）
SEATS = {3: (960, 250, 1), 2: (1340, 430, 1), 1: (580, 550, -1), 0: (1340, 690, 1)}


def meeting(highlight=None, say=None, caption=None, silent=False, yen=False):
    def make():
        im, d = canvas()
        d.rectangle([600, 120, 1320, 150], fill=LINE_DIM)            # ホワイトボード
        text(d, (960, 95), "ホワイトボード", 30, fill=LINE_DIM)
        d.rounded_rectangle([720, 330, 1200, 780], radius=30, outline=WHITE, width=5)   # テーブル
        text(d, (960, 555), "図面チェック", 34, fill=LINE_DIM)
        text(d, (960, 605), "2回 → 1回", 34, fill=LINE_DIM)
        d.rectangle([1600, 820, 1820, 840], fill=LINE_DIM)
        text(d, (1710, 790), "入口", 30, fill=LINE_DIM)
        for i, (x, y, side) in SEATS.items():
            on = highlight is not None and i in highlight
            col = AMBER if on else LINE
            d.ellipse([x - 62, y - 62, x + 62, y + 62], outline=col, width=6)
            text(d, (x, y), ROLES[i], 34, fill=col)
            tx = x + side * 90
            anchor = "lm" if side > 0 else "rm"
            text(d, (tx, y - (24 if yen else 0)), NAMES[i], 40, fill=col, anchor=anchor)
            if yen:
                text(d, (tx, y + 28), f"{YEN[i]}／時", 36, fill=col, anchor=anchor)
        if silent:
            text(d, (960, 880), "……（10秒の沈黙）", 50, fill=AMBER)
        if say:
            i, s = say
            x, y, side = SEATS[i]
            if i == 3:
                bubble(d, (1180, 170, 1800, 300), s, 44, tail=(1040, 230))
            else:
                bubble(d, (x - 300, y - 250, x + 300, y - 120), s, 40, tail=(x, y - 70))
        if caption:
            text(d, (960, 960), caption, 44, fill=WHITE)
        return im
    return make


def r_milliken(d):
    count_people(40, 34, "言えなかった 34人", "6人")(d)


def r_reasons(d):
    bars([("立場や経験が\n足りない", 0.325, "33%", AMBER), ("面倒な人と\n思われたくない", 0.30, "30%", LINE),
          ("関係を\n壊したくない", 0.275, "28%", LINE), ("言っても\n変わらない", 0.25, "25%", LINE)],
         label_size=38, top=200, base=760)(d)
    text(d, (960, 940), "言えなかった理由（いくつでも）", 36, fill=LINE_DIM)


def r_topics(d):
    bars([("上司・同僚の\n仕事のやり方", 0.375, "38%", LINE), ("仕事の進め方の\n問題と直し方", 0.35, "35%", AMBER),
          ("給料", 0.275, "28%", LINE)], label_size=40, top=200, base=760)(d)
    text(d, (960, 940), "言えなかった中身", 36, fill=LINE_DIM)


def r_rogelberg(d):
    bars([("自分が開いた会議", 0.79, "79%", AMBER), ("人が開いた会議", 0.56, "56%", LINE)], top=220)(d)
    text(d, (960, 940), "「とても役に立った」と答えた人（1,300人以上）", 36, fill=LINE_DIM)


def r_hospital(d, flipped=False):
    text(d, (960, 230), "上司との関係が いい病棟 ／ よくない病棟", 46, fill=WHITE)
    for k, (lab, h_exp, h_act) in enumerate([("関係がいい", 0.25, 0.75), ("よくない", 0.6, 0.3)]):
        x = 700 + k * 520
        h = (h_act if flipped else h_exp) * 420
        d.rectangle([x - 120, 820 - h, x + 120, 820], fill=AMBER if (flipped and k == 0) else LINE)
        text(d, (x, 880), lab, 44, fill=WHITE)
    d.line([(450, 820), (1470, 820)], fill=WHITE, width=4)
    text(d, (960, 960), "報告されたミス（研究結果）" if flipped else "報告されるミス（予想）", 40,
         fill=AMBER if flipped else LINE_DIM)


def r_teams(d):
    text(d, (960, 300), "51のチーム", 60, fill=WHITE)
    arrow(d, (560, 520), (1360, 520), color=AMBER, width=8)
    text(d, (560, 600), "言っても大丈夫と感じない", 40, fill=LINE_DIM)
    text(d, (1360, 600), "言っても大丈夫と感じる", 40, fill=AMBER)
    text(d, (1360, 700), "質問・相談が多い／成果が高い", 44, fill=WHITE)


def r_google(d):
    text(d, (960, 330), "180を超えるチーム", 64, fill=WHITE)
    text(d, (960, 520), "いいチームに一番大事なのは", 50, fill=LINE)
    text(d, (960, 650), "言っても大丈夫だと感じられること", 64, fill=AMBER)


def s01d():
    return card("", ["会議の沈黙は、", "賛成ではない。"], amber=(1,), size=110)()


def s02f():
    im, d = canvas()
    for i, s in enumerate(["言う資格がない", "言っても変わらない", "もめたくない", "みんな賛成だ"]):
        y = 820 - i * 170
        text(d, (520, y), f"{i + 1}F {ROLES[i]}", 50, fill=LINE, anchor="lm")
        text(d, (1020, y), "……", 50, fill=WHITE, anchor="lm")
        arrow(d, (1140, y), (1240, y), color=AMBER, width=5)
        text(d, (1280, y), "?", 56, fill=AMBER, anchor="lm")
    heading(d, "同じ10秒の沈黙、4つの意味", y=130, color=WHITE)
    return im


def drawing_shift(d, x=1150, y=560):
    d.rectangle([x, y, x + 420, y + 260], outline=WHITE, width=4)
    d.ellipse([x + 170, y + 90, x + 250, y + 170], outline=LINE, width=3)
    d.ellipse([x + 188, y + 90, x + 268, y + 170], outline=AMBER, width=3)
    text(d, (x + 210, y + 220), "穴の位置 2mm ずれ", 34, fill=AMBER)


def s03c():
    im, d = canvas()
    box = (180, 200, 1740, 860)
    d.rectangle(box, outline=AMBER, width=8)
    text(d, (box[0], 150), "1F｜平社員｜ミナト｜先月の図面", 44, fill=AMBER, anchor="lm")
    person(d, 520, 852, h=420, color=AMBER, pose="sit", width=6)
    drawing_shift(d)
    text(d, (1360, 360), "2回目のチェックで", 44, fill=WHITE)
    text(d, (1360, 440), "アオイが見つけた", 50, fill=LINE)
    return im


def s10a():
    im, d = canvas()
    d.line([(260, 560), (1660, 560)], fill=WHITE, width=5)
    for k, (x, lab) in enumerate([(300, "あの月曜"), (960, "1年後"), (1600, "2年後")]):
        d.ellipse([x - 16, 544, x + 16, 576], fill=AMBER if k == 2 else WHITE)
        text(d, (x, 640), lab, 44, fill=AMBER if k == 2 else WHITE)
    text(d, (960, 300), "図面チェックは、1回のまま", 60, fill=WHITE)
    return im


def s10b():
    im, d = canvas()
    for k in range(4):
        x = 360 + k * 220
        d.rectangle([x, 500, x + 160, 640], outline=AMBER, width=4)
        text(d, (x + 80, 570), "×", 60, fill=AMBER)
    text(d, (760, 400), "工場から戻ってきた部品", 44, fill=WHITE)
    person(d, 1500, 860, h=360, color=LINE, pose="sit", width=6)
    text(d, (1500, 940), "直すのは、アオイ", 40, fill=LINE)
    return im


def s10c():
    im, d = canvas()
    person(d, 760, 820, h=420, color=AMBER, width=6)
    person(d, 1200, 820, h=380, pose="sit", color=LINE, width=6)
    bubble(d, (520, 220, 1180, 380), "来年の3月で、辞めます", 46, tail=(760, 430))
    text(d, (760, 900), "アオイ（係長）", 40, fill=AMBER)
    text(d, (1200, 900), "タクヤ（課長）", 40, fill=LINE)
    text(d, (1560, 200), "金曜 17:00", 40, fill=LINE_DIM)
    return im


def s10d():
    im, d = canvas()
    text(d, (560, 420), "10秒の沈黙", 80, fill=LINE)
    arrow(d, (860, 420), (1060, 420), color=AMBER, width=8)
    text(d, (960, 520), "2年", 44, fill=LINE_DIM)
    text(d, (1400, 420), "辞めます", 96, fill=AMBER)
    return im


def s10e():
    im, d = canvas()
    text(d, (960, 300), "この2年後の話", 50, fill=LINE_DIM)
    text(d, (960, 460), "頼りにされていた人が辞めた職場は、", 60, fill=WHITE)
    text(d, (960, 560), "10年後どうなるのか", 76, fill=AMBER)
    text(d, (960, 760), "動画の最後に置いておきます", 40, fill=LINE)
    return im


def s11b():
    return tower(None, "4つの席から見えていた会議", [(0, "言う資格がない"), (1, "言っても変わらない"),
                                               (2, "ここでもめたくない"), (3, "みんな賛成だ")])()


SCENES = {
    "S01a": research("言えなかったこと", "2003年", r_milliken),
    "S01b": big_number("40人中", "34人", "85パーセントが、言えなかった"),
    "S01c": meeting(silent=True),
    "S01d": s01d,
    "S02a": tower(None, "ある機械メーカーの設計部"),
    "S02b": tower([0, 1, 2, 3], None, [(0, "平社員 ミナト（入社2年目）"), (1, "係長 アオイ"), (2, "課長 タクヤ"),
                                       (3, "部長 ジュン")]),
    "S02c": card("月曜 10:00｜第2会議室", ["図面のチェックを", "2回 → 1回に"], amber=(1,)),
    "S02d": meeting([3], say=(3, "何か、意見ある人？")),
    "S02e": meeting(silent=True),
    "S02f": s02f,
    "S02g": card("", ["この沈黙は、", "誰か1人のせいではない"], amber=(1,)),
    "S02h": tower(None, "理由を4つ、図面にしていく", [(0, "1つめ"), (1, "2つめ"), (2, "3つめ"), (3, "4つめ")]),
    "S03a": meeting([0]),
    "S03b": room_say(0, "1時間の値段", None, [YEN[0], "/ 1時間", "図面1枚ぶん"]),
    "S03c": s03c,
    "S03d": room_say(0, "会議室", "2年目が、部長に意見なんて", pose="sit"),
    "S03e": meeting([0], caption="ミナトは、黙った"),
    "S03f": quiz(["言えなかった34人。", "一番多かった理由は？"], ["面倒な人だと思われたくない", "言っても、何も変わらない",
                                                       "自分の立場では、言えない"]),
    "S03g": quiz(["言えなかった34人。", "一番多かった理由は？"], ["面倒な人だと思われたくない", "言っても、何も変わらない",
                                                       "自分の立場では、言えない"]),
    "S04a": research("言えなかった理由", "2003年", r_reasons),
    "S04b": research("言えなかった理由", "2003年", r_reasons),
    "S04c": research("言えなかった中身", "2003年", r_topics),
    "S04d": research("言えなかった中身", "2003年", r_topics),
    "S04e": strength(0, "まだ意見のない若手？", "小さなずれに気づく力"),
    "S04f": reason(1, "下の席ほど、", "言う資格がないと感じる"),
    "S05a": meeting([1]),
    "S05b": room_say(1, "1時間の値段", None, [YEN[1], "/ 1時間"]),
    "S05c": room_say(1, "去年の会議", "チェックの人を、もう1人増やしてください"),
    "S05d": room_say(1, "ノートの端", "また、か。", pose="sit"),
    "S05e": research("言えなかった理由", "2003年", r_reasons),
    "S05f": card("", ["一度言って、変わらなかった経験が、", "次の沈黙を作る"], amber=(1,), size=72),
    "S05g": strength(1, "やる気をなくした？", "一度は声にする力"),
    "S05h": reason(2, "届かなかった声は、", "次の会議の沈黙になる"),
    "S06a": meeting([2]),
    "S06b": room_say(2, "1時間の値段", None, [YEN[2], "/ 1時間"]),
    "S06c": room_say(2, "会議室", "チェックを減らすのは危ない…", pose="sit"),
    "S06d": room_say(2, "板挟み", "この案は本社から。部長の顔もある", pose="sit"),
    "S06e": meeting([2], say=(2, "（会議のあとで話そう）")),
    "S06f": research("言えなかった理由", "2003年", r_reasons),
    "S06g": strength(2, "部下を守らない？", "場を壊さずにまとめる力"),
    "S06h": reason(3, "真ん中の席ほど、", "会議の外で話そうとする"),
    "S07a": meeting([3]),
    "S07b": meeting([0, 1, 2, 3], yen=True, caption="4人の1時間＝ 約1万2千円"),
    "S07c": room_say(3, "会議のあと", "反対もなし。いい会議だった"),
    "S07d": meeting([3], caption="見えるのは「手が挙がらなかった」ことだけ"),
    "S07e": research("会議の調査（アメリカの通信会社）", "2019年", r_rogelberg),
    "S07f": research("会議の調査（アメリカの通信会社）", "2019年", r_rogelberg),
    "S07g": card("", ["開いた人の席からは、", "少しだけ、いい景色が見える"], amber=(1,), size=76),
    "S07h": strength(3, "現場の声を聞かない？", "決めて、背負う力"),
    "S07i": reason(4, "一番上の席ほど、", "沈黙を賛成と聞きやすい"),
    "S08a": card("", ["言っても大丈夫な職場では", "何が起きる？"], amber=(1,), size=84),
    "S08b": research("2つの病院、8つの病棟", "1996年", lambda d: r_hospital(d, False)),
    "S08c": research("2つの病院、8つの病棟", "1996年", lambda d: r_hospital(d, False)),
    "S08d": research("2つの病院、8つの病棟", "1996年", lambda d: r_hospital(d, True)),
    "S08e": card("", ["ミスが多いのではない。", "隠さずに言えていた"], amber=(1,)),
    "S08f": half_half("言える職場では、悪い知らせが増えて見える", "正しい", "違う"),
    "S08g": research("51のチーム", "1999年", r_teams),
    "S08h": research("グーグル「プロジェクト・アリストテレス」", "2015年", r_google),
    "S09a": tower([0, 1, 2, 3], "4つの席に、ひとつずつできること"),
    "S09b": room_say(0, "できること", "2回目のチェックで、2mmのずれが見つかりました", ["意見ではなく、事実"]),
    "S09c": room_say(1, "できること", "去年の、人を増やす話は、どうなりましたか", ["その後を聞く"]),
    "S09d": room_say(2, "できること", "心配な点を、ひとつずつ挙げてもいいですか", ["会議の中で聞く"]),
    "S09e": room_say(3, "できること", "この案の、一番弱いところは？", ["反対を頼む"]),
    "S09f": card("", ["反対を、許すのではない。", "仕事として頼む"], amber=(1,)),
    "S09g": card("次の会議で、確かめてみてほしい", ["最初に口を開いたのは、", "何階の人？"], amber=(1,)),
    "S10a": s10a,
    "S10b": s10b,
    "S10c": s10c,
    "S10d": s10d,
    "S10e": s10e,
    "S11a": tower(None, "今夜の図面"),
    "S11b": s11b,
    "S11c": meeting(silent=True),
    "S11d": card("", ["会議の沈黙は、賛成ではない。", "まだ言葉になっていない、4つの理由"], amber=(1,), size=70),
    "S11e": card("", ["あなたは、", "何階の席に座っていましたか？"], amber=(1,), size=90),
    "S11f": ending,
}

if __name__ == "__main__":
    save_all(SCENES, OUT)
