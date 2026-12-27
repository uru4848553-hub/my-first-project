"""ショートのサムネ：Midjourney の文字なしの絵（ビルの断面のミニチュア）に、Pillow で文字を入れる。

python channel_produce/shorts/make_thumbs_mj.py        → 10本とも
python channel_produce/shorts/make_thumbs_mj.py 6 7    → 指定した回だけ

各フォルダの「サムネ素材_mj.png」（Midjourney の 9:16）を下絵にして「サムネイル.jpg」（1080×1920）を書き出す。

文字の位置（2026-11-25 ヒロキの指摘）：チャンネルのショート一覧は 9:16 の上下を約8%ずつ切って 2:3 で見せるため、
1行目が隠れていた。文字と帯は上から 230px より下にまとめ、一番下には何も置かない（一覧で切られ、1階の部屋も隠れるため）。
文字は GPT Image を使わず Pillow で入れる（クレジット節約、字も崩れない）。
"""
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from blueprint import font

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920
SAFE = 230            # 一覧で切られる上下の幅（約150px）＋余白
AMBER = (255, 176, 32)
WHITE = (255, 255, 255)
NAVY = (8, 16, 40)

# 回: (フォルダ, 1行目, 2行目, 下の帯)。{ } で囲んだ所がアンバー
THUMBS = {
    1: ("01_年収_同じ3万円", "同じ{3万円}が", "なぜこんなに{重い}？", "年収別｜人生の断面図"),
    2: ("02_世代_同じニュース", "株価最高値", "なぜ{世代}で違う？", "世代別｜人生の断面図"),
    3: ("03_IQ_同じ迷路", "同じ迷路が", "{IQ}でこう見える", "IQ別｜人生の断面図"),
    4: ("04_AI_同じ明日までに", "明日までに", "{AI}で帰る時間が違う", "AIの使い方別｜人生の断面図"),
    5: ("05_会社の大きさ_同じアイデア", "同じアイデア", "{判子}の数が違う", "会社の大きさ別｜人生の断面図"),
    6: ("06_大雪の朝", "同じ大雪", "{朝の長さ}が違う", "年収別｜人生の断面図"),
    7: ("07_自分の時間30分", "自分の時間は", "1日{30分}", "年収別｜人生の断面図"),
    8: ("08_時間を買う", "家事にお金を", "{払う}？払わない？", "年収別｜人生の断面図"),
    9: ("09_ちょっとした知り合い", "仕事を運ぶのは", "{親友}じゃない", "年収別｜人生の断面図"),
    10: ("10_20年後の手紙", "20年前の自分から", "{手紙}が届いた", "年収別｜人生の断面図"),
    11: ("11_辞めます", "「辞めます」が", "{5年後}に効いてくる", "役職別｜人生の断面図"),
    12: ("12_同じ会議", "同じ会議", "{沈黙}は賛成じゃない", "役職別｜人生の断面図"),
    13: ("13_今日中に", "同じ「今日中に」", "{重さ}が違う", "役職別｜人生の断面図"),
    14: ("14_同じボーナス", "同じボーナス", "{財布}が違う", "年収別｜人生の断面図"),
    15: ("15_反対です", "「反対です」は", "{辞める前}の声", "役職別｜人生の断面図"),
    16: ("16_仕事が集まる", "仕事ができる人に", "なぜ{仕事が集まる}？", "役職別｜人生の断面図"),
    17: ("17_年収は何階", "あなたの年収は", "{何階}？", "年収別｜人生の断面図"),
    18: ("18_同じ贅沢", "同じ「贅沢」", "{年収}で意味が違う", "年収別｜人生の断面図"),
    19: ("19_残業1時間", "同じ残業1時間", "{値段}が違う", "年収別｜人生の断面図"),
    20: ("20_人事異動", "同じ人事異動", "{4つ}の見え方", "役職別｜人生の断面図"),
    # 2026-12-12 ウルの希望で形式4（No.24〜28）も MJ 形式に戻した。絵は以前の回の使い回し（クレジット0）：
    # 24←07、25←16、26←13、27←09、28←11（12・14 は長尺5・6のサムネで使用中のため避けた）
    24: ("24_同じ給付金", "同じ{10万円}", "年収で{消え方}が違う", "年収別｜人生の断面図"),
    25: ("25_同じ昇進の話", "同じ昇進の話", "役職で{答え}が違う", "役職別｜人生の断面図"),
    26: ("26_同じ1時間の会議", "同じ1時間の会議", "役職で{値段}が違う", "役職別｜人生の断面図"),
    27: ("27_同じ給料日前", "同じ給料日前", "{口座の中}が違う", "年収別｜人生の断面図"),
    28: ("28_同じ転職の誘い", "同じ転職の誘い", "年収で{答え}が違う", "年収別｜人生の断面図"),
    # 2026-12-20 CAPD：No.29〜は文字の上に「断面図 No.〇」を入れる（NUMBERED）。絵は以前の回の使い回し（クレジット0）：
    # 29←05、30←01、31←04、32←19、33←20（24〜28 で使った 07・16・13・09・11 と、長尺の 12・14 は避けた）
    29: ("29_同じ忘年会", "同じ{忘年会の誘い}", "あなたなら{行く}？", "役職別｜人生の断面図"),
    30: ("30_同じ年末ジャンボ", "同じ{年末ジャンボ}", "あなたなら{買う}？", "年収別｜人生の断面図"),
    31: ("31_同じ副業OK", "同じ{「副業OK」}", "あなたなら{始める}？", "年収別｜人生の断面図"),
    32: ("32_同じ有給5日", "同じ{有給5日}", "あなたなら{使い切る}？", "役職別｜人生の断面図"),
    33: ("33_同じ転勤の話", "同じ{転勤の話}", "あなたなら{受ける}？", "役職別｜人生の断面図"),
    # 2026-12-22 ショート34（Seedance 試作）。絵は 15 の使い回し（クレジット0）
    34: ("34_同じ課長の話", "課長、{やらないか}。", "{10年後}、同じことを言った", "役職別｜人生の断面図"),
    # 2026-12-27 CAPD：1/2〜1/8 の7本。絵は以前の回の使い回し（クレジット0）：35←10、36←02、37←17、38←18、21←03、22←08、23←06
    21: ("21_バットとボール", "{ボール}は、いくら？", "あなたなら{何秒}？", "考えた秒数別｜人生の断面図"),
    22: ("22_急な出費", "同じ{急な出費6万円}", "あなたなら{払える}？", "年収別｜人生の断面図"),
    23: ("23_年収が100万上がったら", "同じ{年収+100万円}", "幸せは{増える}？", "年収別｜人生の断面図"),
    35: ("35_同じお年玉", "同じ{お年玉}", "あなたなら{いくら}？", "年収別｜人生の断面図"),
    36: ("36_今年こそ", "同じ{「今年こそ」}", "あなたなら{何をする}？", "役職別｜人生の断面図"),
    37: ("37_同じ賃上げ", "同じ{昇給の話}", "「上げて」と{言う}？", "役職別｜人生の断面図"),
    38: ("38_同じ定時", "同じ{18時の定時}", "あなたなら{帰る}？", "役職別｜人生の断面図"),
}
NUMBERED = set(range(21, 24)) | set(range(29, 100))   # 「断面図 No.〇」を入れる回


def parts(s):
    """「同じ{3万円}が」→ [("同じ", 白), ("3万円", アンバー), ("が", 白)]"""
    out = []
    for k, piece in enumerate(re.split(r"[{}]", s)):
        if piece:
            out.append((piece, AMBER if k % 2 else WHITE))
    return out


def line_width(s, size):
    return font(size).getlength(s.replace("{", "").replace("}", ""))


def heavy_line(d, cy, s, size):
    """1行を中央ぞろえで描く。黒紺の太い縁＋同じ色の細い縁で極太に見せる"""
    f = font(size)
    x = (W - line_width(s, size)) / 2
    for piece, color in parts(s):
        d.text((x, cy), piece, font=f, fill=color, anchor="lm", stroke_width=16, stroke_fill=NAVY)
        x += f.getlength(piece)
    x = (W - line_width(s, size)) / 2
    for piece, color in parts(s):
        d.text((x, cy), piece, font=f, fill=color, anchor="lm", stroke_width=3, stroke_fill=color)
        x += f.getlength(piece)


def fit(s, max_w, start):
    size = start
    while size > 50 and line_width(s, size) > max_w:
        size -= 4
    return size


def overlay(n):
    """問いの文字・帯と、文字の後ろの暗い紺（上の方）を、透明な RGBA の1枚にする。
    サムネと、ショートの最初の1〜2秒（make_opening.py）の両方で同じものを使う"""
    folder, l1, l2, band = THUMBS[n]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(880):
        top = max(0.0, 1 - max(0, y - 640) / 240)
        od.line([(0, y), (W, y)], fill=NAVY + (int(210 * top),))
    d = ImageDraw.Draw(ov)
    s1 = fit(l1, W - 90, 150)
    s2 = fit(l2, W - 70, 170)
    y_1 = SAFE + 80
    if n in NUMBERED:
        # シリーズ名（1コマ目のカードと同じアンバーの札）。一覧で切られないよう SAFE より下に置き、問いを下げる
        tag = f"断面図 No.{n}"
        tw = font(56).getlength(tag) + 70
        d.rounded_rectangle([(W - tw) / 2, SAFE + 10, (W + tw) / 2, SAFE + 104], radius=14, fill=AMBER)
        d.text((W / 2, SAFE + 57), tag, font=font(56), fill=NAVY, anchor="mm", stroke_width=1, stroke_fill=NAVY)
        y_1 = SAFE + 220
    y_2 = y_1 + s1 // 2 + s2 // 2 + 40
    heavy_line(d, y_1, l1, s1)
    heavy_line(d, y_2, l2, s2)
    # 帯は問いのすぐ下（一番下に置くと、一覧で切られるうえ、1階の部屋を隠すため）
    bs = fit(band, W - 300, 52)
    bw = font(bs).getlength(band) + 70
    by = y_2 + s2 // 2 + 50
    d.rounded_rectangle([(W - bw) / 2, by, (W + bw) / 2, by + 84], radius=14, fill=NAVY, outline=AMBER, width=4)
    d.text((W / 2, by + 42), band, font=font(bs), fill=WHITE, anchor="mm", stroke_width=1, stroke_fill=WHITE)
    return ov


def make(n):
    folder = THUMBS[n][0]
    src = HERE / folder / "サムネ素材_mj.png"
    im = Image.open(src).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
    im = im.filter(ImageFilter.UnsharpMask(2, 50, 3)).convert("RGBA")
    im = Image.alpha_composite(im, overlay(n)).convert("RGB")
    out = HERE / folder / "サムネイル.jpg"
    im.save(out, quality=92)
    print("ok:", out)


if __name__ == "__main__":
    for n in ([int(a) for a in sys.argv[1:]] or sorted(THUMBS)):
        make(n)
