"""ショート21〜23（形式3：冒頭だけを変えたテスト。2026-12-07 ヒロキ承認）。

python channel_produce/shorts/make_shorts_21to23.py      → 3本とも
python channel_produce/shorts/make_shorts_21to23.py 22   → 22本目だけ

形式3（スキル5章）：中身・話す速さ・長さは形式1のまま、冒頭だけ変える。
- 0秒目から大きな文字2行で、数字か対立を出す（前置き・フェードなし）。第一声も同じ言葉
- 1コマ目のレイアウトは毎回同じ。上に小さくシリーズ名「断面図 No.〇」
- サムネイル.jpg も同じカード（全部同じ建物の絵で見分けがつかない、というインサイトの指摘から）
テーマは「具体的なお金の数字」か「自分ごとの決断」だけ（インサイトで強かった型）。
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from blueprint import AMBER, LINE, LINE_DIM, NAVY, WHITE, W, building, canvas, font, text  # noqa: E402
from make_shorts_11to15 import DOUKI, INCOMES, end, research, stack, thought  # noqa: E402
from make_shorts_2to5 import write_folder  # noqa: E402


# ------------------------------------------------------------ 冒頭のカード（形式3の共通レイアウト）
def _parts(s):
    return [(p, AMBER if k % 2 else WHITE) for k, p in enumerate(re.split(r"[{}]", s)) if p]


def _width(s, size):
    return font(size).getlength(s.replace("{", "").replace("}", ""))


def _fit(s, max_w, start):
    size = start
    while size > 60 and _width(s, size) > max_w:
        size -= 4
    return size


def _heavy(d, cy, s, size):
    f = font(size)
    for stroke, own in ((14, False), (3, True)):
        x = (W - _width(s, size)) / 2
        for piece, color in _parts(s):
            d.text((x, cy), piece, font=f, fill=color, anchor="lm", stroke_width=stroke,
                   stroke_fill=color if own else NAVY)
            x += f.getlength(piece)


def hook_card(no, l1, l2, band):
    """0秒目から出す1コマ目。ショート一覧で上下約8%が切られるため、文字は y=330〜1250 に収める。
    右下（y>1450）は YouTube のボタンと題名に隠れるので、小さなビルの絵だけ"""
    def make():
        im, d = canvas()
        # シリーズ名
        tag = f"断面図 No.{no}"
        tw = font(48).getlength(tag) + 60
        d.rounded_rectangle([(W - tw) / 2, 350, (W + tw) / 2, 434], radius=12, fill=AMBER)
        text(d, (W / 2, 392), tag, 48, fill=NAVY)
        s1 = _fit(l1, W - 100, 120)
        s2 = _fit(l2, W - 80, 132)
        _heavy(d, 640, l1, s1)
        _heavy(d, 640 + s1 // 2 + s2 // 2 + 60, l2, s2)
        by = 640 + s1 // 2 + s2 + 150
        bs = 46
        bw = font(bs).getlength(band) + 70
        d.rounded_rectangle([(W - bw) / 2, by, (W + bw) / 2, by + 84], radius=14, fill=NAVY, outline=AMBER, width=4)
        text(d, (W / 2, by + 42), band, bs, fill=WHITE)
        # 小さなビル（チャンネルの目印）。1つの階だけアンバー
        building(d, 330, 1300, 300, 400, highlight=[1], width=5, side_labels=False)
        return im
    return make


def save_thumb(folder, make):
    """サムネイル.jpg＝1コマ目と同じカード（Midjourney を使わないので追加クレジット0）"""
    im = make()
    out = HERE / folder / "サムネイル.jpg"
    im.save(out, quality=92)
    print("ok:", out)


# ============================================================ 21. バットとボール（頭の良さの深掘り）
S21 = """# バットとボール、合わせて1,100円（考える秒数別）
// 形式3（冒頭だけ変えたテスト）。研究：Frederick 2005（Journal of Economic Perspectives 19(4)）
// 数字はカーネマン『ファスト＆スロー』の紹介による：ハーバード・MIT・プリンストンの学生でも50%超が直感の答え、ほかの大学では80%超

## S01
// テロップなし（1コマ目のカードに文字が入っている）
効果音：K01 +0.1
バットとボール、合わせて1,100円。バットは、ボールより1,000円高い。ボールは、いくら？

## S02
テロップ：同期4人 答えるまでの秒数別
{TON}
同じ問題を、同期の4人に出してみた。

## S03
テロップ：1F 0秒「100円！」
ケンタは、すぐに答えた。100円。

## S04
テロップ：2F 1秒「100円…だよね」
ユイも、100円。少しだけ、引っかかったけれど。

## S05
テロップ：3F 3秒「待てよ」
ショウは、手を止めた。待てよ。それだと、合計が1,200円になる。

## S06
テロップ：4F 5秒「50円」
リクは、紙に書いた。答えは、50円。

## S07
テロップ：一流大学でも 半分以上が「100円」
アメリカの研究では、ハーバードやマサチューセッツ工科大学の学生でも、半分以上が100円と答えた。ほかの大学では、8割を超えた。

## S08
テロップ：差は「答える前の数秒」
差は、頭の良さより、答える前の数秒。疲れた夜は、誰でも1階になる。あなたは、何階でした？
"""

SECS = ["0秒で答える", "1秒で答える", "3秒考える", "5秒考える"]


def s21_extra(lines, color=LINE):
    def draw(d, box):
        for k, s in enumerate(lines):
            text(d, (680, 1150 + k * 90), s, 52, fill=color)
    return draw


def s21_research(d):
    text(d, (540, 800), "「100円」と答えた学生の割合", 46, fill=WHITE)
    for k, (lab, v, col) in enumerate([("一流大学", 0.5, LINE), ("ほかの大学", 0.8, AMBER)]):
        x = 330 + k * 420
        h = v * 600
        d.rectangle([x - 110, 1400 - h, x + 110, 1400], fill=col)
        text(d, (x, 1460), lab, 46, fill=WHITE)
        text(d, (x, 1400 - h - 55), "半分以上" if k == 0 else "8割以上", 52, fill=col)
    d.line([(150, 1400), (930, 1400)], fill=WHITE, width=4)


def make_21():
    card = hook_card(21, "バットとボールで{1,100円}", "差は1,000円。{ボールは？}", "考える秒数別｜人生の断面図")
    write_folder("21_バットとボール", S21, "ピロン", [
        ("S01_問題", card, "png"),
        ("S02_同期4人", stack(SECS, DOUKI), "mp4"),
        ("S03_0秒", thought(0, "同じ問題", "100円！", SECS, DOUKI, s21_extra(["100円？"])), "png"),
        ("S04_1秒", thought(1, "同じ問題", "100円…だよね", SECS, DOUKI, s21_extra(["100円？", "…"])), "png"),
        ("S05_3秒", thought(2, "同じ問題", "待てよ", SECS, DOUKI,
                            s21_extra(["100＋1,100", "＝1,200円？"], AMBER)), "png"),
        ("S06_5秒", thought(3, "同じ問題", "50円", SECS, DOUKI,
                            s21_extra(["50＋1,050", "＝1,100円"], AMBER)), "png"),
        ("S07_研究", research("答えを確かめない（2005年の研究）", s21_research), "png"),
        ("S08_最後", end(SECS, DOUKI), "png"),
    ])
    save_thumb("21_バットとボール", card)


# ============================================================ 22. 急な出費6万円（3万円の深掘り）
S22 = """# 車の修理代6万円、今すぐ現金で払える？（年収別）
// 形式3（冒頭だけ変えたテスト）。調査：米連邦準備制度理事会（FRB）「Economic Well-Being of U.S. Households in 2025」（2026年5月）
// 400ドルの急な出費を現金（またはそれと同じもの）で払える大人 63%。3か月分の貯え：年収2.5万ドル未満21%、10万ドル以上75%

## S01
// テロップなし（1コマ目のカードに文字が入っている）
効果音：K01 +0.1
車の修理代、6万円。今すぐ、現金で払える？

## S02
テロップ：同期4人 年収別
{TON}
同じ年に入社した、同期の4人。同じ6万円が、まったく違う重さだった。

## S03
テロップ：1F 300万「分割にしよう」
300万のケンタは思う。カードの分割に、しよう。

## S04
テロップ：2F 500万「旅行はやめよう」
500万のユイは思う。貯金はある。でも、夏の旅行は、やめよう。

## S05
テロップ：3F 700万「痛いけど、払える」
700万のショウは思う。痛いけど、払える。

## S06
テロップ：4F 1000万「（気づかない）」
1000万のリクは、来月の明細を見るまで、気づかない。

## S07
テロップ：すぐ現金で払える 63%
アメリカの中央銀行の調査では、約6万円の急な出費を、すぐ現金で払えるのは、大人の63パーセント。3人に1人は、払えなかった。

## S08
テロップ：差は「クッションの厚さ」
差は、性格じゃない。クッションの厚さだ。同じ衝撃を、どこで受け止めるかが違うだけ。あなたは、何階でした？
"""


def s22_extra(label, color=LINE):
    def draw(d, box):
        d.rounded_rectangle([520, 1120, 860, 1290], radius=16, outline=color, width=5)
        text(d, (690, 1205), label, 48, fill=color)
    return draw


def s22_research(d):
    text(d, (540, 800), "約6万円（400ドル）の急な出費", 46, fill=WHITE)
    cx, cy, r = 540, 1150, 260
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * 0.63, fill=LINE)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -90 + 360 * 0.63, 270, fill=AMBER)
    text(d, (cx + 110, cy + 60), "63%", 64, fill=NAVY)
    text(d, (cx - 120, cy - 90), "37%", 56, fill=NAVY)
    text(d, (360, 1470), "すぐ現金で払える", 40, fill=LINE)
    text(d, (760, 1470), "払えない", 40, fill=AMBER)


def make_22():
    card = hook_card(22, "車の修理代 {6万円}", "今すぐ{現金で払える？}", "年収別｜人生の断面図")
    write_folder("22_急な出費", S22, "ドサッ", [
        ("S01_修理代", card, "png"),
        ("S02_同期4人", stack(INCOMES, DOUKI), "mp4"),
        ("S03_300万", thought(0, "修理代", "分割にしよう", INCOMES, DOUKI, s22_extra("分割払い")), "png"),
        ("S04_500万", thought(1, "修理代", "旅行はやめよう", INCOMES, DOUKI, s22_extra("旅行 ×")), "png"),
        ("S05_700万", thought(2, "修理代", "痛いけど、払える", INCOMES, DOUKI, s22_extra("貯金から")), "png"),
        ("S06_1000万", thought(3, "修理代", "（気づかない）", INCOMES, DOUKI, s22_extra("来月の明細", AMBER)), "png"),
        ("S07_研究", research("アメリカの中央銀行の調査（2026年）", s22_research), "png"),
        ("S08_最後", end(INCOMES, DOUKI), "png"),
    ])
    save_thumb("22_急な出費", card)


# ============================================================ 23. 年収+100万で幸せは増える？
S23 = """# 年収が100万円上がる。幸せは増える？（年収別）
// 形式3（冒頭だけ変えたテスト）。研究：Killingsworth, Kahneman & Mellers 2023「Income and emotional well-being: A conflict resolved」PNAS 120(10)
// 幸せが頭打ちになるのは、もっとも幸せでない約2割だけ（年収10万ドルあたりから）。ほかの人は年収とともに上がり続ける

## S01
// テロップなし（1コマ目のカードに文字が入っている）
効果音：K01 +0.1
年収が、100万円上がる。幸せは、増える？

## S02
テロップ：同期4人 年収別
{TON}
同期の4人に、同じ100万円の昇給が来た。

## S03
テロップ：1F 300万「家賃の心配が消える」
300万のケンタは思う。家賃の心配が、1つ消える。

## S04
テロップ：2F 500万「塾を1つ増やせる」
500万のユイは思う。子どもの塾を、1つ増やせる。

## S05
テロップ：3F 700万「思ったほど残らない」
700万のショウは思う。税金で、思ったほど残らない。

## S06
テロップ：4F 1000万「何も変わらない」
1000万のリクは思う。正直、何も変わらない。

## S07
テロップ：多くの人は 上がり続けていた
年収が一定を超えると、幸せは頭打ちになる。そう言われてきた。ところが2023年に調べ直した研究では、多くの人は、年収が上がるほど、幸せも上がり続けていた。頭打ちになったのは、もともと一番つらい、2割の人だけだった。

## S08
テロップ：お金で消える悩み、消えない悩み
お金で消える悩みは、どの階にもある。消えない悩みは、お金の外にある。あなたは、何階でした？
"""


def s23_research(d):
    text(d, (540, 800), "年収と、幸せの関係（2023年）", 46, fill=WHITE)
    x0, y0, x1, y1 = 170, 1400, 930, 950
    d.line([(x0, y0), (x1, y0)], fill=WHITE, width=4)
    d.line([(x0, y0), (x0, y1)], fill=WHITE, width=4)
    text(d, (x1, y0 + 45), "年収 →", 38, fill=LINE_DIM, anchor="rm")
    text(d, (x0 + 10, y1 - 30), "幸せ", 38, fill=LINE_DIM, anchor="lm")
    d.line([(x0 + 20, 1330), (x1 - 40, 990)], fill=LINE, width=10)
    text(d, (x1 - 60, 960), "多くの人", 40, fill=LINE, anchor="rm")
    d.line([(x0 + 20, 1390), (560, 1300), (x1 - 40, 1300)], fill=AMBER, width=10)
    text(d, (x1 - 40, 1345), "一番つらい2割は頭打ち", 38, fill=AMBER, anchor="rm")


def s23_extra(label, color=LINE):
    def draw(d, box):
        text(d, (680, 1160), "+100万", 64, fill=AMBER)
        text(d, (680, 1260), label, 48, fill=color)
    return draw


def make_23():
    card = hook_card(23, "年収が{+100万円}", "{幸せ}は増える？", "年収別｜人生の断面図")
    write_folder("23_年収が100万上がったら", S23, "ピロン", [
        ("S01_昇給", card, "png"),
        ("S02_同期4人", stack(INCOMES, DOUKI), "mp4"),
        ("S03_300万", thought(0, "昇給の日", "家賃の心配が消える", INCOMES, DOUKI, s23_extra("家賃")), "png"),
        ("S04_500万", thought(1, "昇給の日", "塾を1つ増やせる", INCOMES, DOUKI, s23_extra("塾")), "png"),
        ("S05_700万", thought(2, "昇給の日", "思ったほど残らない", INCOMES, DOUKI, s23_extra("税金")), "png"),
        ("S06_1000万", thought(3, "昇給の日", "何も変わらない", INCOMES, DOUKI, s23_extra("いつもどおり")), "png"),
        ("S07_研究", research("年収と幸せを調べ直した研究（2023年）", s23_research), "png"),
        ("S08_最後", end(INCOMES, DOUKI), "png"),
    ])
    save_thumb("23_年収が100万上がったら", card)


MAKERS = {21: make_21, 22: make_22, 23: make_23}

if __name__ == "__main__":
    for n in ([int(a) for a in sys.argv[1:]] or sorted(MAKERS)):
        MAKERS[n]()
