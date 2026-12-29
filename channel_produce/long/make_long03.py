"""長尺第3弾「なぜ会社は、仕事ができる人ほど仕事を増やすのか」の場面の絵（1920×1080）。

python channel_produce/long/make_long03.py → channel_produce/long/03_仕事が集まる/media/S01a_絵.png …
部品は make_long01.py・make_long02.py のものを使う（役職の4人：ミナト・アオイ・タクヤ・ジュン）。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_long01 as L  # noqa: E402
import make_long02 as M  # noqa: E402  （L.INCOMES/NAMES を役職に差し替える）
from make_long01 import (AMBER, LINE, LINE_DIM, WHITE, arrow, bubble, canvas, card, clock, desk,  # noqa: E402
                         floor_room, person, save_png, text)
from make_long02 import NAMES, ROLES, b, drawing, research, stairs_to, strength  # noqa: E402

OUT = HERE / "03_仕事が集まる" / "media"


def tasks(d, x, y, n, w=200, h=46, gap=54, color=WHITE):
    for k in range(n):
        d.rectangle([x, y - k * gap - h, x + w, y - k * gap], outline=color, width=4)


def s01b():
    im, d = canvas()
    floors = b(d, highlight=[1], x=300, w=460)
    a, top, bb, bot = floors[1]
    for i in (0, 2, 3):
        fa, ft, fb, fbt = floors[i]
        arrow(d, (fb + 140, (ft + fbt) / 2), (bb + 150, (top + bot) / 2), color=AMBER, width=5)
    text(d, (1420, 420), "4つの階に、それぞれ", 52, fill=WHITE)
    text(d, (1420, 520), "仕事を集める理由がある", 52, fill=AMBER)
    return im


def s02c():
    im, d = canvas()
    d.line([(300, 560), (1620, 560)], fill=WHITE, width=5)
    for k, (x, lab, col) in enumerate([(400, "今夜の話", AMBER), (1500, "3年後「辞めます」", LINE)]):
        d.ellipse([x - 18, 542, x + 18, 578], fill=col)
        text(d, (x, 650), lab, 48, fill=col)
    text(d, (960, 380), "アオイが「辞めます」と言う、3年前", 56, fill=WHITE)
    return im


def s02d():
    im, d = canvas()
    clock(d, 260, 330, 9, 0, r=110, label="4月の月曜 9:00")
    for k, (x, n, name) in enumerate([(700, 0, "ミナト"), (1100, 4, "アオイ"), (1500, 1, "タクヤ")]):
        desk(d, x, 820, w=300)
        person(d, x - 80, 820, h=240, pose="sit", color=AMBER if n == 4 else LINE, width=5)
        tasks(d, x - 20, 760, n, w=170)
        text(d, (x, 880), name, 44, fill=AMBER if n == 4 else WHITE)
    text(d, (1100, 200), "届いた仕事5つ → 夕方には4つがアオイの机に", 46, fill=WHITE)
    return im


def s03a(d, box):
    person(d, 420, box[3] - 6, h=340, color=AMBER)
    arrow(d, (520, 600), (1050, 600), color=AMBER, width=7)
    person(d, 1250, box[3] - 6, h=330, pose="sit", color=LINE)
    text(d, (1250, 330), "アオイ（係長）", 40, fill=LINE)
    bubble(d, (240, 280, 760, 420), "アオイさんに聞こう", 44, tail=(420, 500))


def s03b():
    im, d = canvas()
    text(d, (960, 160), "困ったとき、どっちに聞く？", 56, fill=WHITE)
    for x, who, pros, col in [(560, "課長に聞く", ["待たされる", "少し怖い"], LINE_DIM), (1360, "アオイに聞く", ["早い", "怒られない"], AMBER)]:
        d.rectangle([x - 320, 280, x + 320, 760], outline=col, width=6)
        text(d, (x, 360), who, 56, fill=col)
        for k, p in enumerate(pros):
            text(d, (x, 500 + k * 100), p, 48, fill=WHITE)
    return im


def s03c():
    im, d = canvas()
    text(d, (960, 160), "ミナトの質問が1つ増えるたびに", 52, fill=WHITE)
    for k, (h, m) in enumerate([(20, 0), (20, 10), (20, 20), (20, 30)]):
        clock(d, 420 + k * 360, 520, h % 12, m, r=120, color=AMBER if k == 3 else LINE, label=f"{h}:{m:02d}")
    text(d, (960, 820), "アオイの夜が、10分ずつ短くなる", 52, fill=AMBER)
    return im


def quiz():
    im, d = canvas()
    text(d, (960, 180), "1問", 60, fill=AMBER)
    text(d, (960, 300), "周りが「楽にできる」と思うのは、どっち？", 54, fill=WHITE)
    for x, lab in [(620, "しっかりした人"), (1300, "そうでない人")]:
        d.rectangle([x - 260, 420, x + 260, 760], outline=LINE, width=6)
        person(d, x, 720, h=230, color=WHITE, width=5)
        text(d, (x, 820), lab, 48, fill=WHITE)
    text(d, (960, 920), "画面を止めて、考えてみてほしい", 40, fill=LINE_DIM)
    return im


def r_kov1(d):
    text(d, (960, 220), "しっかりした人と、そうでない人の話を読んで、仕事を割り振る", 44, fill=WHITE)
    for x, n, lab, col in [(620, 6, "しっかりした人", AMBER), (1300, 3, "そうでない人", LINE)]:
        person(d, x - 120, 820, h=300, color=col, width=5)
        tasks(d, x + 20, 800, n, w=200, color=col)
        text(d, (x, 880), lab, 46, fill=WHITE)


def bars(d, items, title, note=None, unit_h=1.0, base=820):
    text(d, (960, 220), title, 48, fill=WHITE)
    for k, (lab, v, col) in enumerate(items):
        x = 700 + k * 520
        h = v * unit_h
        d.rectangle([x - 120, base - h, x + 120, base], fill=col)
        text(d, (x, base + 50), lab, 44, fill=WHITE)
    d.line([(480, base), (1440, base)], fill=WHITE, width=4)
    if note:
        text(d, (960, 940), note, 36, fill=LINE_DIM)


def r_kov2(d):
    bars(d, [("周りが思う苦労", 230, LINE), ("本人の苦労", 460, AMBER)], "しっかりした人の苦労", "高さはイメージ")
    text(d, (960, 330), "苦労は同じだった", 56, fill=AMBER)


def s05a(d, box):
    person(d, 400, box[3] - 6, h=340, pose="sit", color=AMBER)
    desk(d, 520, box[3] - 6, w=420)
    for k, lab in enumerate(["自分の図面", "部下の図面", "工場からの電話"]):
        bubble(d, (800 + k * 300 - 140, 320 + (k % 2) * 150, 800 + k * 300 + 140, 440 + (k % 2) * 150), lab, 38)


def s05b(d, box):
    person(d, 400, box[3] - 6, h=360, color=AMBER)
    bubble(d, (220, 260, 900, 410), "私がやったほうが早い", 48, tail=(400, 480))
    tasks(d, 1100, 820, 7, w=260)


def r_bol(d):
    text(d, (960, 220), "自分から仕事を引き受ける人ほど", 52, fill=WHITE)
    for k, lab in enumerate(["仕事が多すぎる", "ストレスが強い", "仕事と家庭がぶつかる"]):
        x = 440 + k * 520
        d.rectangle([x - 230, 420, x + 230, 640], outline=AMBER, width=6)
        text(d, (x, 530), lab, 46, fill=AMBER)
    text(d, (960, 780), "本人と、その家族に聞いた", 40, fill=LINE_DIM)


def s05e():
    im, d = canvas()
    text(d, (960, 140), "アオイの手帳", 52, fill=WHITE)
    d.rectangle([460, 230, 1460, 860], outline=WHITE, width=5)
    for k, day in enumerate(["月", "火", "水", "木", "金"]):
        x = 560 + k * 200
        text(d, (x, 290), day, 44, fill=LINE)
        d.rectangle([x - 80, 340, x + 80, 560], outline=LINE_DIM, width=3)
        d.rectangle([x - 80, 600, x + 80, 820], outline=AMBER, width=3)
    text(d, (360, 450), "昼", 44, fill=LINE, anchor="mm")
    text(d, (360, 710), "夜", 44, fill=AMBER, anchor="mm")
    text(d, (960, 940), "夜の予定が、もう3年書かれていない", 44, fill=AMBER)
    return im


def s06a(d, box):
    person(d, 400, box[3] - 6, h=360, color=AMBER)
    L.calendar(d, 1100, 300, mark=(1, 5, "金曜"), w=420, h=340)
    text(d, (1280, 720), "締め切りは金曜", 48, fill=WHITE)


def s06b(d, box):
    person(d, 400, box[3] - 6, h=360, color=AMBER)
    bubble(d, (220, 260, 900, 410), "一番確実な人に頼もう", 48, tail=(400, 480))
    arrow(d, (950, 600), (1400, 600), color=AMBER, width=7)
    text(d, (1550, 600), "アオイ", 56, fill=AMBER)


def r_bw1(d):
    text(d, (960, 220), "上司は、誰に追加の仕事を頼んだか", 50, fill=WHITE)
    for x, lab, col in [(620, "仕事が好きそうな人", AMBER), (1300, "そうでもなさそうな人", LINE)]:
        person(d, x, 760, h=300, color=col, width=5)
        text(d, (x, 840), lab, 44, fill=WHITE)
    tasks(d, 700, 700, 4, w=160, color=AMBER)


def r_bw2(d):
    text(d, (960, 220), "上司の思い込み", 52, fill=WHITE)
    for k, lab in enumerate(["好きでやっている", "→ 追加も楽しめる", "→ 燃え尽きにくい"]):
        text(d, (960, 400 + k * 130), lab, 56, fill=WHITE if k == 0 else AMBER)
    text(d, (960, 860), "実際は、同じように燃え尽きそうになっていた", 44, fill=LINE)


def r_bw3(d):
    bars(d, [("上司の見積もり", 70, LINE), ("本人", 350, AMBER)], "追加の仕事で、満足が下がる幅",
         "2026年の研究（上司の見積もりの約5倍、本人の満足が下がった）")


def s07a(d, box):
    person(d, 360, box[3] - 6, h=360, color=AMBER)
    d.rectangle([700, 300, 1600, 760], outline=LINE, width=4)
    for k, (t, v) in enumerate([("チームA（アオイ）", "締め切り落とし 0回"), ("チームB", "2回"), ("チームC", "1回")]):
        y = 380 + k * 130
        text(d, (740, y), t, 44, fill=AMBER if k == 0 else WHITE, anchor="lm")
        text(d, (1560, y), v, 44, fill=AMBER if k == 0 else WHITE, anchor="rm")


def s07b():
    im, d = canvas()
    d.rectangle([300, 300, 900, 760], outline=AMBER, width=6)
    text(d, (600, 400), "チームA", 56, fill=AMBER)
    text(d, (600, 520), "締め切り落とし 0回", 46, fill=WHITE)
    arrow(d, (1000, 530), (1300, 530), color=AMBER, width=8)
    d.rectangle([1340, 380, 1700, 680], outline=WHITE, width=6)
    text(d, (1520, 530), "大きな新案件", 46, fill=WHITE)
    text(d, (960, 880), "できるチームに、大事な仕事を任せよう", 48, fill=LINE)
    return im


def s07d():
    im, d = canvas()
    d.rectangle([300, 260, 900, 800], outline=AMBER, width=6)
    text(d, (600, 330), "「できるチーム」", 50, fill=AMBER)
    for k in range(4):
        person(d, 380 + k * 140, 700, h=200, color=LINE_DIM if k != 1 else AMBER, width=4)
    arrow(d, (950, 530), (1150, 530), color=AMBER, width=7)
    clock(d, 1450, 480, 11, 30, r=150, color=AMBER, label="アオイの夜 23:30")
    text(d, (960, 920), "中身は、たいてい1人の夜でできている", 48, fill=WHITE)
    return im


def s08a():
    im, d = canvas()
    floors = b(d, highlight=[1], x=300, w=460)
    a, top, bb, bot = floors[1]
    labs = {0: "早く答えてくれる人に聞く", 2: "確実な人に頼む", 3: "結果の出るチームに任せる"}
    for i, lab in labs.items():
        fa, ft, fb, fbt = floors[i]
        text(d, (fb + 200, (ft + fbt) / 2), lab, 44, fill=WHITE, anchor="lm")
    text(d, (1350, 140), "どれも、その階から見れば正しい", 48, fill=AMBER)
    return im


def s08c():
    im, d = canvas()
    person(d, 960, 860, h=360, color=AMBER, width=6)
    bubble(d, (240, 260, 860, 420), "楽にこなせるはず", 48, tail=(860, 560))
    bubble(d, (1060, 260, 1680, 420), "好きでやっている", 48, tail=(1060, 560))
    text(d, (960, 960), "周りの2つの思い込み", 44, fill=LINE)
    return im


def s08d():
    im, d = canvas()
    desk(d, 960, 860, w=520)
    person(d, 760, 860, h=300, pose="sit", color=AMBER, width=5)
    tasks(d, 980, 800, 10, w=260, h=40, gap=48, color=WHITE)
    for k, (sx, sy) in enumerate([(220, 200), (220, 760), (1700, 200), (1700, 760)]):
        arrow(d, (sx, sy), (1110, 560), color=AMBER, width=5)
    text(d, (960, 120), "4つの正しさが、1人の机に重なる", 56, fill=WHITE)
    return im


def r_fix1(d):
    text(d, (960, 220), "割り振り方を変えると", 52, fill=WHITE)
    for x, lab, ok in [(560, "1つずつ頼む", False), (1360, "まとめて割り振る", True)]:
        d.rectangle([x - 320, 330, x + 320, 800], outline=AMBER if ok else LINE_DIM, width=6)
        text(d, (x, 400), lab, 50, fill=AMBER if ok else WHITE)
        ns = [1, 1, 2, 1] if ok else [0, 4, 1, 0]
        for k, n in enumerate(ns):
            tasks(d, x - 260 + k * 135, 760, n, w=100, h=40, gap=48, color=WHITE)
    text(d, (960, 900), "まとめて割り振ると、1人に集まりにくい", 44, fill=AMBER)


def r_fix2(d):
    text(d, (960, 220), "誰に何を頼んだか、書き出す", 52, fill=WHITE)
    d.rectangle([520, 320, 1400, 820], outline=WHITE, width=5)
    for k, (n, c) in enumerate(zip(NAMES, [2, 7, 2, 1])):
        y = 400 + k * 110
        text(d, (580, y), n, 46, fill=WHITE, anchor="lm")
        for j in range(c):
            d.line([(800 + j * 60, y - 25), (800 + j * 60, y + 25)], fill=AMBER if k == 1 else LINE, width=6)


def s09c():
    im, d = canvas()
    d.rectangle([260, 180, 1700, 860], outline=WHITE, width=6)
    text(d, (980, 240), "ホワイトボード：頼んだ仕事", 46, fill=LINE)
    for k, (n, w) in enumerate(zip(NAMES, [300, 1500, 360, 200])):
        y = 380 + k * 120
        text(d, (330, y), n, 46, fill=WHITE, anchor="lm")
        d.rectangle([520, y - 30, 520 + w, y + 30], fill=AMBER if k == 1 else LINE)
    text(d, (1820, 500), "はみ出す", 44, fill=AMBER, anchor="mm")
    return im


def s10b():
    im, d = canvas()
    text(d, (960, 180), "この3年後", 56, fill=LINE)
    for i, ch in enumerate("辞めます"):
        x = 600 + i * 240
        d.rectangle([x - 100, 300, x + 100, 500], outline=AMBER, width=6)
        text(d, (x, 400), ch, 120, fill=WHITE)
    text(d, (960, 680), "その職場の10年後は、別の図面に", 52, fill=WHITE)
    text(d, (960, 800), "「頼りにされていた人が辞めた職場は、10年後どうなるのか」", 40, fill=AMBER)
    return im


def s10c():
    im, d = canvas()
    b(d, x=340, w=460, poses=["look_up", "stand", "stand", "look_down"])
    text(d, (1380, 420), "ボードの端まで", 56, fill=WHITE)
    text(d, (1380, 530), "はみ出しているのは、誰？", 56, fill=AMBER)
    return im


SCENES = {
    "S01a": card("", ["仕事ができる人ほど、", "仕事が増えていく"], amber=(1,), size=100),
    "S01b": s01b,
    "S02a": M.s02a,
    "S02b": M.s02b,
    "S02c": s02c,
    "S02d": s02d,
    "S02e": stairs_to(0, "1階から、のぼっていく"),
    "S03a": floor_room(0, "困ったとき", s03a),
    "S03b": s03b,
    "S03c": s03c,
    "S03d": strength(0, "頼ってばかり？", "抱え込まずに聞ける力"),
    "S03e": quiz,
    "S04a": research("しっかりした人への割り振り", "2015年", r_kov1),
    "S04b": research("しっかりした人への割り振り", "2015年", r_kov1),
    "S04c": research("しっかりした人への割り振り", "2015年", r_kov2),
    "S04d": card("", ["仕事ができる人の苦労は、", "外からは見えにくい"], amber=(1,), size=88),
    "S05a": floor_room(1, "毎日", s05a),
    "S05b": floor_room(1, "頼まれると", s05b),
    "S05c": research("自分から仕事を引き受ける人の代償", "2005年", r_bol),
    "S05d": research("自分から仕事を引き受ける人の代償", "2005年", r_bol),
    "S05e": s05e,
    "S05f": strength(1, "仕事が好きな人？", "困りごとを自分の仕事にできる力"),
    "S05g": stairs_to(2, "仕事を割り振る3階では？"),
    "S06a": floor_room(2, "金曜締め切り", s06a),
    "S06b": floor_room(2, "誰に頼む？", s06b),
    "S06c": research("上司は誰に追加の仕事を頼むか", "2026年", r_bw1),
    "S06d": research("上司は誰に追加の仕事を頼むか", "2026年", r_bw2),
    "S06e": research("上司は誰に追加の仕事を頼むか", "2026年", r_bw3),
    "S06f": strength(2, "できる人に甘えている？", "確実に終わらせる段取りの力"),
    "S07a": floor_room(3, "チームの成績", s07a),
    "S07b": s07b,
    "S07c": card("", ["それは、", "ごほうびのつもり"], amber=(1,), size=96),
    "S07d": s07d,
    "S07e": strength(3, "現場の重さを知らない？", "任せる先を見抜く力"),
    "S08a": s08a,
    "S08b": s08a,
    "S08c": s08c,
    "S08d": s08d,
    "S09a": research("上司は誰に追加の仕事を頼むか", "2026年", r_fix1),
    "S09b": research("上司は誰に追加の仕事を頼むか", "2026年", r_fix2),
    "S09c": s09c,
    "S09d": card("", ["本人が言わなくても、", "書き出せば、見える"], amber=(1,), size=90),
    "S10a": card("", ["ホワイトボードが書かれたのは、", "少し遅かった"], amber=(1,), size=80),
    "S10b": s10b,
    "S10c": s10c,
    "S11": L.s11,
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
