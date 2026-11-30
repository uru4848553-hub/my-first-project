"""ショート16〜20（2026-11-30 企画。research/1130_企画決定.md）。形式を変えた最初の回（形式2）。

形式2で変えたこと（ショート7本が全部約1,000回で止まったため。ChatGPT・Gemini も同じ指摘）
- 最初の1〜2秒：ミニチュア模型の絵を AI 動画で動かし（1階から最上階へカメラが上がる）、大きな問いの文字を重ねる（make_opening.py）
- 話す速さ：ナレーションを1.25倍にして約6.5字/秒（speedup_narr.py）
- 長さ：台本を約200字にして30〜40秒

python channel_produce/shorts/make_shorts_16to20.py      → 5本とも（S01 の動画は make_opening.py で別に作る）
python channel_produce/shorts/make_shorts_16to20.py 17   → 17本目だけ
16は長尺第3弾（仕事が集まる）、17は長尺第4弾（年収は何階）の予告。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from blueprint import AMBER, LINE, LINE_DIM, WHITE, canvas, person, text  # noqa: E402
from make_shorts_2to5 import write_folder  # noqa: E402
from make_shorts_11to15 import DOUKI, INCOMES, ROLES, STAFF, card, end, research, stack, thought  # noqa: E402

OPEN = "S01_冒頭"  # make_opening.py が作る mp4（AI 動画＋問いの文字）。write_folder は media を空にするので後から入れる


# ======================================================== 16. 仕事が集まる（長尺第3弾の予告）
S16 = """# 仕事ができる人に、なぜ仕事が集まる？（長尺第3弾の予告）
// 研究：Koval ほか 2015（JPSP）

## S01
// テロップなし（冒頭の動画に問いの文字が入っている）
効果音：K01 +0.1
仕事ができる人ほど、仕事が増える。

## S02
テロップ：同じ設計部の4人 役職別
{TON}
同じ設計部の4人。新しい仕事が、5つ届いた。

## S03
テロップ：平社員「アオイさんに聞けば早い」
平社員は、早く答えてくれる人に聞く。

## S04
テロップ：課長「確実な人に頼もう」
課長は、確実な人に頼む。

## S05
テロップ：部長「できるチームに任せよう」
部長は、結果の出るチームに任せる。

## S06
テロップ：「あの人なら楽にできる」は思い込み（研究）
研究では、周りは、しっかりした人なら少ない苦労でできると思い込み、多く割り振っていた。本人の苦労は、同じだった。

## S07
テロップ：4つの正しさが、1人に重なる
誰も悪くないのに、4つの正しさが、1人の机に重なる。続きは本編で。
"""


def desk_pile(n):
    def make():
        im, d = canvas()
        text(d, (540, 700), "アオイ（係長）の机", 48, fill=AMBER)
        d.rectangle([200, 1300, 880, 1330], fill=LINE)
        person(d, 380, 1300, h=330, pose="sit", color=AMBER, width=5)
        for k in range(n):
            y = 1290 - k * 55
            d.rectangle([560, y - 45, 820, y], outline=WHITE, width=4)
        text(d, (690, 1400), f"届いた仕事：{n}つ", 48, fill=WHITE)
        return im
    return make


def s16_research(d):
    text(d, (540, 790), "周りの見積もり と 本人の苦労", 46, fill=WHITE)
    for k, (lab, h, col) in enumerate([("周りが思う苦労", 200, LINE), ("本人の苦労", 420, AMBER)]):
        x = 320 + k * 440
        d.rectangle([x - 120, 1400 - h, x + 120, 1400], fill=col)
        text(d, (x, 1460), lab, 44, fill=WHITE)
    d.line([(140, 1400), (940, 1400)], fill=WHITE, width=4)
    text(d, (540, 1580), "しっかりした人ほど、多く割り振られた", 42, fill=AMBER)


# ======================================================== 17. 年収は何階（長尺第4弾の予告）
S17 = """# あなたの年収は、何階？（長尺第4弾の予告）
// 統計：国税庁「令和7年分 民間給与実態統計調査」第16表（1年を通じて勤務した給与所得者5,163万人）

## S01
// テロップなし（冒頭の動画に問いの文字が入っている）
効果音：K01 +0.1
あなたの年収は、何階だろう。

## S02
テロップ：会社員5,163万人を 4階建てのビルに
{TON}
日本の会社員、5,163万人を、4階建てのビルに入れてみた。

## S03
テロップ：1階 300万円以下 31.5%
1階、300万円以下。31.5パーセント。

## S04
テロップ：2階 300〜500万円 30.8%
2階、500万円まで。30.8パーセント。

## S05
テロップ：3階 500〜800万円 25.1%
3階、800万円まで。25.1パーセント。

## S06
テロップ：4階 800万円超 12.6%
そして4階、800万円超は、12.6パーセント。8人に1人だ。

## S07
テロップ：平均487万円は、真ん中より上
1階と2階だけで、6割を超える。平均の487万円は、ビルの真ん中より上にある。階を分けるものは、本編で。
"""


def tower(highlight=None, show=4):
    """4階建てに人数の割合を書いたビル（下から順に見せる）"""
    pct = ["31.5%", "30.8%", "25.1%", "12.6%"]
    lab = ["300万円以下", "300〜500万円", "500〜800万円", "800万円超"]

    def make():
        im, d = canvas()
        x0, x1, base, fh = 160, 920, 1560, 190
        d.polygon([(x0 - 30, base - 4 * fh), (540, base - 4 * fh - 130), (x1 + 30, base - 4 * fh)], outline=LINE, width=5)
        for i in range(4):
            top = base - (i + 1) * fh
            on = highlight == i
            d.rectangle([x0, top, x1, top + fh], outline=AMBER if on else LINE, width=8 if on else 4)
            text(d, (x0 + 50, top + 40), f"{i + 1}F", 36, fill=LINE_DIM)
            if i < show:
                text(d, (x0 + 230, top + fh / 2), lab[i], 46, fill=AMBER if on else WHITE)
                text(d, (x1 - 140, top + fh / 2), pct[i], 60, fill=AMBER if on else WHITE)
        d.line([(80, base), (1000, base)], fill=WHITE, width=6)
        text(d, (540, 620), "国税庁 令和7年分（会社員5,163万人）", 36, fill=LINE_DIM)
        return im
    return make


def s17_avg():
    im = tower(show=4)()
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    y = 1370 - 190 * 0.935  # 平均487万円は2階（300〜500万円）の上のほう
    for x in range(100, 980, 40):
        d.line([(x, y), (x + 22, y)], fill=AMBER, width=6)
    text(d, (540, 1660), "オレンジの点線＝平均 487万円", 46, fill=AMBER)
    return im


# ======================================================== 18. 同じ贅沢
S18 = """# 同じ「贅沢」、年収で意味が違う
// 研究：Brickman, Coates & Janoff-Bulman 1978（JPSP）宝くじ当選者

## S01
// テロップなし（冒頭の動画に問いの文字が入っている）
効果音：K01 +0.1
あなたにとって、贅沢って何だろう。

## S02
テロップ：同期4人 年収別
{TON}
同じ日に入社した、同期の4人。同じ「贅沢」が、まったく違うものだった。

## S03
テロップ：300万「コンビニの新作スイーツ」
300万のケンタには、コンビニの新作スイーツ。

## S04
テロップ：500万「家族で回転寿司」
500万のユイには、家族で回転寿司。

## S05
テロップ：700万「年に1回の温泉旅行」
700万のショウには、年に1回の温泉旅行。

## S06
テロップ：1000万「贅沢って、何だっけ」
1000万のリクは、何が贅沢か、もう分からない。

## S07
テロップ：慣れると、小さな楽しみが薄れる（研究）
宝くじに当たった人を調べた研究では、当選者は、日々の小さな楽しみを、当たっていない人ほど楽しめていなかった。

## S08
テロップ：贅沢の大きさ ≠ うれしさの大きさ
贅沢の大きさと、うれしさの大きさは、同じではない。あなたの贅沢は、何階でしたか？
"""


def s18_research(d):
    text(d, (540, 790), "日々の小さな楽しみ", 50, fill=WHITE)
    for k, (lab, h, col) in enumerate([("当たっていない人", 400, AMBER), ("宝くじの当選者", 260, LINE)]):
        x = 320 + k * 440
        d.rectangle([x - 120, 1400 - h, x + 120, 1400], fill=col)
        text(d, (x, 1460), lab, 42, fill=WHITE)
    d.line([(140, 1400), (940, 1400)], fill=WHITE, width=4)
    text(d, (540, 1580), "高さ＝楽しめた度合い（イメージ）", 40, fill=LINE_DIM)


# ======================================================== 19. 残業1時間の値段
S19 = """# 同じ残業1時間、年収で値段が違う
// 計算の目安：年収÷約2,000時間（1日8時間×約250日）。研究ではなく計算

## S01
// テロップなし（冒頭の動画に問いの文字が入っている）
効果音：K01 +0.1
同じ残業1時間。あなたの1時間は、いくらだろう。

## S02
テロップ：年収 ÷ 2,000時間 で計算
{TON}
年収別の同期4人。年収を、1年に働く時間、およそ2,000時間で割ってみる。

## S03
テロップ：300万 1時間 約1,500円
300万のケンタは、1時間、約1,500円。

## S04
テロップ：500万 1時間 約2,500円
500万のユイは、約2,500円。

## S05
テロップ：700万 1時間 約3,500円
700万のショウは、約3,500円。

## S06
テロップ：1000万 1時間 約5,000円
1000万のリクは、約5,000円。

## S07
テロップ：時間を売る階と、時間を買う階
同じ1時間でも、3倍以上違う。1階は時間を売ってお金を守り、4階はお金で時間を買う。あなたの1時間は、何階でしたか？
"""


def yen_room(floor, yen):
    def extra(d, box):
        d.rounded_rectangle([600, 1130, 980, 1300], radius=20, outline=AMBER, width=6)
        text(d, (790, 1180), "1時間", 40, fill=WHITE)
        text(d, (790, 1255), yen, 56, fill=AMBER)
    return thought(floor, "残業1時間", f"1時間 {yen}", INCOMES, DOUKI, extra)


def s19_last():
    im, d = canvas()
    for k, (lab, v) in enumerate(zip(["300万", "500万", "700万", "1000万"], [1500, 2500, 3500, 5000])):
        x = 200 + k * 230
        h = v * 0.12
        d.rectangle([x - 80, 1450 - h, x + 80, 1450], fill=AMBER if k == 3 else LINE)
        text(d, (x, 1510), lab, 40, fill=WHITE)
        text(d, (x, 1450 - h - 40), f"{v:,}円", 36, fill=WHITE)
    d.line([(80, 1450), (1000, 1450)], fill=WHITE, width=4)
    text(d, (540, 700), "1時間の値段（年収÷2,000時間）", 44, fill=LINE)
    return im


# ======================================================== 20. 同じ人事異動
S20 = """# 同じ人事異動、4つの役職でどう見える？

## S01
// テロップなし（冒頭の動画に問いの文字が入っている）
効果音：K01 +0.1
4月から、営業部に異動です。

## S02
テロップ：同じ設計部の4人 役職別
{TON}
同じ設計部の4人。同じ1枚の辞令が、まったく違って見えた。

## S03
テロップ：平社員「やっと仕事を覚えたのに」
平社員は思う。やっと、仕事を覚えたのに。

## S04
テロップ：係長「抜けた穴は、誰が埋める？」
係長は思う。抜けた穴は、誰が埋めるんだろう。

## S05
テロップ：課長「人を育てる、いい機会だ」
課長は思う。人を育てる、いい機会だ。

## S06
テロップ：部長「会社全体を知ってほしい」
部長は思う。会社全体を、知ってほしい。

## S07
テロップ：誰も間違っていない 見えている階が違うだけ
4人とも、間違っていない。見えている階が、違うだけだ。あなたは、何階で、その辞令を見ましたか？
"""


def jirei():
    im, d = canvas()
    d.rectangle([240, 760, 840, 1400], outline=WHITE, width=6)
    text(d, (540, 860), "辞 令", 80, fill=WHITE)
    text(d, (540, 1040), "4月1日付で", 48, fill=LINE)
    text(d, (540, 1140), "営業部へ異動を命ず", 52, fill=AMBER)
    text(d, (540, 1520), "同じ1枚が、4つの階で違って見える", 42, fill=LINE)
    return im


def make_16():
    write_folder("16_仕事が集まる", S16, "ドサッ", [
        ("S02_届いた仕事", desk_pile(4), "png"),
        ("S03_平社員", thought(0, "4月の月曜", "アオイさんに聞けば早い"), "png"),
        ("S04_課長", thought(2, "4月の月曜", "確実な人に頼もう"), "png"),
        ("S05_部長", thought(3, "4月の月曜", "できるチームに任せよう"), "png"),
        ("S06_研究", research("しっかりした人への割り振り（2015年）", s16_research), "png"),
        ("S07_重なる", desk_pile(9), "png"),
    ])


def make_17():
    write_folder("17_年収は何階", S17, "ピコン", [
        ("S02_ビル", tower(show=0), "png"),
        ("S03_1階", tower(0, 1), "png"),
        ("S04_2階", tower(1, 2), "png"),
        ("S05_3階", tower(2, 3), "png"),
        ("S06_4階", tower(3, 4), "png"),
        ("S07_平均", s17_avg, "png"),
    ])


def make_18():
    write_folder("18_同じ贅沢", S18, "ピロン", [
        ("S02_同期4人", stack(INCOMES, DOUKI), "mp4"),
        ("S03_300万", thought(0, "贅沢", "新作スイーツ", INCOMES, DOUKI), "png"),
        ("S04_500万", thought(1, "贅沢", "家族で回転寿司", INCOMES, DOUKI), "png"),
        ("S05_700万", thought(2, "贅沢", "年に1回の温泉", INCOMES, DOUKI), "png"),
        ("S06_1000万", thought(3, "贅沢", "贅沢って何だっけ", INCOMES, DOUKI), "png"),
        ("S07_研究", research("宝くじ当選者の研究（1978年）", s18_research), "png"),
        ("S08_最後", end(INCOMES, DOUKI), "png"),
    ])


def make_19():
    write_folder("19_残業1時間", S19, "ピコン", [
        ("S02_同期4人", stack(INCOMES, DOUKI), "mp4"),
        ("S03_300万", yen_room(0, "約1,500円"), "png"),
        ("S04_500万", yen_room(1, "約2,500円"), "png"),
        ("S05_700万", yen_room(2, "約3,500円"), "png"),
        ("S06_1000万", yen_room(3, "約5,000円"), "png"),
        ("S07_比べる", s19_last, "png"),
    ])


def make_20():
    write_folder("20_人事異動", S20, "ドサッ", [
        ("S02_辞令", jirei, "png"),
        ("S03_平社員", thought(0, "辞令", "やっと覚えたのに"), "png"),
        ("S04_係長", thought(1, "辞令", "穴は誰が埋める？"), "png"),
        ("S05_課長", thought(2, "辞令", "育てるいい機会だ"), "png"),
        ("S06_部長", thought(3, "辞令", "全体を知ってほしい"), "png"),
        ("S07_最後", end(ROLES, STAFF), "png"),
    ])


MAKERS = {16: make_16, 17: make_17, 18: make_18, 19: make_19, 20: make_20}

if __name__ == "__main__":
    for n in ([int(a) for a in sys.argv[1:]] or sorted(MAKERS)):
        MAKERS[n]()
