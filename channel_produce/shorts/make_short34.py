"""ショート34「課長、やらないか。」（試作：Seedance 版）の素材を作る。

python channel_produce/shorts/make_short34.py
python channel_produce/shorts/render_final.py channel_produce/shorts/34_同じ課長の話 --telop-size 96 --bgm-volume 0.25 --pad-last 0.35 --bgm-fade 0.5

v4（Fable v3＝74点・Astra v3＝68点を受けて）
- 1コマ目は3階と2階を大きく（人物が小さすぎた）→ 3秒で10年後の居酒屋を先に見せて「2人は同じことを言った」と予告
- 夜の電話は2階を暗くして3階だけ光らせる（下の階も光って「断った方にも電話？」に見えた）
- 研究は平均の線をやめ、「不調のサインが出る人が増えた」を順に出す（論文で差が出たのは K6≥5 の割合。平均点ははっきりしない）
- 年下の課長は「断った方」の机に来る絵を Seedance mini で作り直し
- 札・数字は右15%・下22%に置かない。止まる絵をなくす（素材を場面より長く）
- BGM は元の曲の6秒目から（最初が小さすぎた）、終わりのフェードは短く

v3（Fable の確認 v1＝58点 → v2＝67点を受けて）
- 1コマ目から動く絵。題（太字2行＋「断面図 No.34」）は上に寄せ、唯一明るい3階を隠さない。全体を明るくする
- 3.5〜4秒で別の構図（3階の課長席の寄り）に切り替え、4〜6秒でスマホが光る
- 人物に札（受けた／断った／課長 4つ年下）。音を消しても誰が誰か分かるように
- 研究の場面は、暗くなる課長席の上に「1,454人」と下向きの線を重ねる（Pillow）
- 最後は「1」「2」を3階と2階に順に灯して問いを絵で見せ、1コマ目と同じ絵で終える
- 太字は assets/fonts/NotoSansJP-Black.ttf（OFL。Noto Sans JP の可変フォントから wght=900 を書き出したもの）
- 素材は seedance_src/（TapNow project bbcacda4-624d-5fff-9d93-ebb988dc4458。mp4 は git 管理外、共有フォルダ 1221_Seedance試作/seedance_src/ に保管）
  ビル全体・夜の電話：Seedance 2.5 flash／年下の課長・48歳の2人の居酒屋：Seedance 2.0 mini（すべて 720p・音なし、Midjourney の絵を1コマ目に）
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import blueprint  # noqa: E402

BLACK_FONT = ROOT / "assets/fonts/NotoSansJP-Black.ttf"
blueprint.FONT_CANDIDATES.insert(0, str(BLACK_FONT))   # このショートだけ極太にする
import sfx  # noqa: E402
from blueprint import AMBER, NAVY, W, WHITE, font, text  # noqa: E402
from make_shorts_21to23 import _fit, _parts, _width  # noqa: E402

FOLDER = HERE / "34_同じ課長の話"
SRC = FOLDER / "seedance_src"
ENC = ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-an", "-r", "30"]
FIT = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
CLOSE = "crop=760:1351:160:560,scale=1080:1920"     # 3階の課長席の寄り（FIT の後）


def _heavy(d, cy, s, size):
    """極太フォント用の見出し。同じ色の縁は付けない（画数の多い字がつぶれるため）。紺の縁だけ"""
    f = font(size)
    x = (W - _width(s, size)) / 2
    for piece, color in _parts(s):
        d.text((x, cy), piece, font=f, fill=color, anchor="lm", stroke_width=10, stroke_fill=NAVY)
        x += f.getlength(piece)


def rgba():
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def tag(d, x, y, s, fill=AMBER, size=46, fg=NAVY):
    """人物の札。x,y は札の中心"""
    tw = font(size).getlength(s) + 44
    d.rounded_rectangle([x - tw / 2, y - size * 0.75, x + tw / 2, y + size * 0.75], radius=12, fill=fill,
                        outline=NAVY, width=4)
    text(d, (x, y), s, size, fill=fg)


def title_png(path):
    """1コマ目の題（v4）。2つの階を大きく映した上に1行だけ。人物の頭（y≈540）にかからないよう y<470"""
    im, d = rgba()
    im.alpha_composite(Image.new("RGBA", (1080, 330), (10, 20, 46, 130)), (0, 150))
    t = "断面図 No.34"
    tw = font(40).getlength(t) + 50
    d.rounded_rectangle([(W - tw) / 2, 175, (W + tw) / 2, 241], radius=12, fill=AMBER)
    text(d, (W / 2, 208), t, 40, fill=NAVY)
    l1 = "課長、{やらないか}。"
    _heavy(d, 360, l1, _fit(l1, W - 90, 130))
    tag(d, 200, 700, "受けた")
    tag(d, 200, 1190, "断った", fill=(120, 200, 255))
    im.save(path)


def preview_png(path):
    """1コマ目の後半：10年後の居酒屋を先に見せて「同じことを言った」と予告"""
    im, d = rgba()
    im.alpha_composite(Image.new("RGBA", (1080, 380), (10, 20, 46, 140)), (0, 170))
    l1, l2 = "{10年後}、2人は", "{同じこと}を言った"
    s = min(_fit(l1, W - 120, 116), _fit(l2, W - 120, 116))
    _heavy(d, 280, l1, s)
    _heavy(d, 280 + s + 20, l2, s)
    tag(d, 330, 800, "受けた")
    tag(d, 740, 800, "断った", fill=(120, 200, 255))
    im.save(path)


def labels_png(path, items):
    im, d = rgba()
    for x, y, s, fill in items:
        tag(d, x, y, s, fill=fill)
    im.save(path)


def research_pngs(prefix):
    """研究の場面（v4）：平均の線はやめ、言葉を順に出す。すべて y≤1500（下22%に置かない）
    Kashima & Takahashi 2025：はっきり差が出たのは「不調のサイン（K6≥5）の人の割合」。平均点の差ははっきりしない"""
    im, d = rgba()
    im.alpha_composite(Image.new("RGBA", (1080, 520), (10, 20, 46, 185)), (0, 990))
    text(d, (W / 2, 1050), "日本の男性・4年分の追跡（2025年の研究）", 40, fill=(180, 200, 230))
    im.save(f"{prefix}_a.png")
    im, d = rgba()
    text(d, (W / 2, 1160), "管理職になって 2年後", 64, fill=WHITE)
    im.save(f"{prefix}_b.png")
    im, d = rgba()
    _heavy(d, 1290, "心の{不調のサイン}が", 84)
    _heavy(d, 1400, "出る人が{増えた}", 84)
    im.save(f"{prefix}_c.png")


def number_png(path, n, x, y, color):
    im, d = rgba()
    d.ellipse([x - 95, y - 95, x + 95, y + 95], fill=color, outline=NAVY, width=8)
    f = font(150)
    d.text((x, y + 6), n, font=f, fill=NAVY, anchor="mm")
    im.save(path)


def dark_band_png(path, y0, alpha=205):
    """下の階を暗くする帯（FIT 後の座標で y0 より下）。上の階だけが光って見えるように"""
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    band = Image.new("RGBA", (1080, 1920 - y0), (4, 8, 18, alpha))
    im.alpha_composite(band, (0, y0))
    im.save(path)


def quote_png(path):
    """居酒屋のセリフ（v5）：2人から同時に出る吹き出し。声が言う瞬間に出す。y≤1500"""
    im, d = rgba()
    box = [90, 1080, 990, 1400]
    d.rounded_rectangle(box, radius=40, fill=(250, 246, 236), outline=NAVY, width=6)
    for tip in ((330, 1000), (740, 1000)):          # 2人の頭の方へ、しっぽを2本
        d.polygon([(tip[0] - 40, 1084), (tip[0] + 40, 1084), tip], fill=(250, 246, 236), outline=NAVY)
        d.line([(tip[0] - 38, 1084), (tip[0] + 38, 1084)], fill=(250, 246, 236), width=8)
    text(d, (W / 2, 1175), "「お前の方を", 86, fill=NAVY)
    text(d, (W / 2, 1300), "選べばよかったかな」", 86, fill=NAVY)
    im.save(path)


def number_tag_png(path, n, x, y, color, label):
    """最後の問い：丸数字の横に「受ける」「断る」"""
    im, d = rgba()
    d.ellipse([x - 95, y - 95, x + 95, y + 95], fill=color, outline=NAVY, width=8)
    d.text((x, y + 6), n, font=font(150), fill=NAVY, anchor="mm")
    tag(d, x + 230, y, label, fill=color, size=58)
    im.save(path)


def ff(args, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, *ENC, str(out)], cwd=SRC, check=True)


def main():
    media = FOLDER / "media"
    media.mkdir(exist_ok=True)
    for old in media.glob("*"):
        if old.is_file():
            old.unlink()
    title_png(SRC / "_title.png")
    preview_png(SRC / "_preview.png")
    research_pngs(str(SRC / "_research"))
    dark_band_png(SRC / "_dark2f.png", 1215)
    labels_png(SRC / "_s02.png", [(250, 800, "受けた方", AMBER)])
    labels_png(SRC / "_s04.png", [(330, 690, "課長（4つ年下）", (240, 245, 255)), (720, 780, "断った", (120, 200, 255))])
    labels_png(SRC / "_izakaya.png", [(330, 800, "受けた", AMBER), (740, 800, "断った", (120, 200, 255))])
    quote_png(SRC / "_quote.png")
    number_tag_png(SRC / "_n1.png", "1", 190, 1010, AMBER, "受ける")
    number_tag_png(SRC / "_n2.png", "2", 190, 1330, (120, 200, 255), "断る")
    bright = "eq=brightness=0.06:contrast=1.08:saturation=1.1"
    two_floors = "crop=600:1067:300:700,scale=1080:1920"     # 3階と2階を大きく（FIT の後）
    # v5：-ss は -i の前（場面の時計を0から数える）。元のビル動画は2.1秒で3階が消灯するので、2秒より前だけ使う
    # S01 前半（0〜3秒）：3階と2階を大きく、題と札。後半：10年後の居酒屋を先に見せて予告
    ff(["-i", "S03_上の階だけ灯り.mp4", "-i", "_title.png", "-t", "3.0", "-filter_complex",
        f"[0]setpts=1.45*PTS,{FIT},{two_floors},{bright}[v];[v][1]overlay=0:0"], media / "S01a_2つの階と題.mp4")
    ff(["-i", "居酒屋48_mini.mp4", "-i", "_preview.png", "-t", "2.6", "-filter_complex",
        f"[0]{FIT}[v];[v][1]overlay=0:0"], media / "S01b_10年後の予告.mp4")
    # render_final は1場面＝1ファイルなので、前半と後半をつなぐ
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(media / "S01a_2つの階と題.mp4"), "-i",
                    str(media / "S01b_10年後の予告.mp4"), "-filter_complex",
                    "[0]setsar=1[x];[1]setsar=1[y];[x][y]concat=n=2:v=1:a=0", *ENC, str(media / "S01_題と予告.mp4")],
                   check=True)
    for part in ("S01a_2つの階と題.mp4", "S01b_10年後の予告.mp4"):
        (media / part).unlink()
    # S02：2階を暗くして3階だけ光る。光る部屋を画面の真ん中に（黒い帯を減らす）
    ff(["-ss", "0.8", "-i", "S02_夜の電話.mp4", "-i", "_dark2f.png", "-i", "_s02.png", "-filter_complex",
        f"[0]setpts=1.1*PTS,{FIT}[f];[f][1]overlay=0:0,crop=600:1067:300:500,scale=1080:1920,{bright}[v];"
        "[v][2]overlay=0:0"], media / "S02_夜の電話.mp4")
    # S03：前半は課長席（少し引き）、3.3秒で顔の寄りに切り替え。研究の言葉は声に合わせて順に（a→b 3.2秒→c 4.2秒）
    ff(["-ss", "2.5", "-i", "S02_夜の電話.mp4", "-i", "_dark2f.png", "-t", "3.3", "-filter_complex",
        f"[0]setpts=1.3*PTS,{FIT}[f];[f][1]overlay=0:0,crop=720:1280:240:560,scale=1080:1920,setsar=1"],
       SRC / "_s03a.mp4")
    # 顔の寄り：3階の人が研究の文字（y≥990）より上に来るように。2階は暗く
    ff(["-ss", "0.5", "-i", "S02_夜の電話.mp4", "-i", "_dark2f.png", "-t", "4.6", "-filter_complex",
        f"[0]setpts=1.0*PTS,{FIT}[f];[f][1]overlay=0:0,crop=450:800:360:700,scale=1080:1920,setsar=1"],
       SRC / "_s03b.mp4")
    ff(["-i", "_s03a.mp4", "-i", "_s03b.mp4", "-i", "_research_a.png", "-i", "_research_b.png",
        "-i", "_research_c.png", "-filter_complex",
        "[0][1]concat=n=2:v=1:a=0[v];[v][2]overlay=0:0[a];[a][3]overlay=0:0:enable='gte(t,3.2)'[b];"
        "[b][4]overlay=0:0:enable='gte(t,4.2)'"], media / "S03_研究.mp4")
    # S04：年下の課長が「断った方」の机に来て書類を置く。寄った後（下の階の人が外れてから）を使い、札は早めに
    ff(["-ss", "2.0", "-i", "S04_年下の課長_2階.mp4", "-i", "_s04.png", "-filter_complex",
        f"[0]setpts=1.5*PTS,{FIT}[v];[v][1]overlay=0:0:enable='gte(t,0.2)'"], media / "S04_年下の課長.mp4")
    # S05：居酒屋の続き。セリフの吹き出しは声が言う瞬間（場面の2.5秒）に2人から同時に
    ff(["-ss", "2.4", "-i", "居酒屋48_mini.mp4", "-i", "_izakaya.png", "-i", "_quote.png", "-t", "5.2",
        "-filter_complex",
        f"[0]setpts=1.9*PTS,{FIT},crop=980:1742:50:89,scale=1080:1920[v];[v][1]overlay=0:0[a];"
        "[a][2]overlay=0:0:enable='gte(t,2.5)'"], media / "S05_居酒屋.mp4")
    ff(["-ss", "5.0", "-i", "居酒屋48_mini.mp4", "-vf",
        f"setpts=1.15*PTS,{FIT},crop=900:1600:0:200,scale=1080:1920"], media / "S06_笑う2人.mp4")
    # S07：ビル全体（S01 と同じビル、3階は灯ったまま）。1（受ける）→2（断る）の順に。札・数字は左
    ff(["-i", "S03_上の階だけ灯り.mp4", "-i", "_n1.png", "-i", "_n2.png", "-t", "4.4", "-filter_complex",
        f"[0]setpts=2.2*PTS,{FIT},{bright}[v];[v][1]overlay=0:0:enable='gte(t,0.3)'[a];"
        "[a][2]overlay=0:0:enable='gte(t,1.4)'"], media / "S07_1か2.mp4")
    se = FOLDER / "se"
    se.mkdir(exist_ok=True)
    for old in se.glob("*.wav"):
        old.unlink()
    sfx.make("ピロン", se / "_K01.wav")
    # ループで頭に戻ったとき目立ちすぎないよう、ピロンは6dB下げる（Fable v4）
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(se / "_K01.wav"), "-af", "volume=-6dB",
                    str(se / "K01_ピロン.wav")], check=True)
    (se / "_K01.wav").unlink()
    sfx.make("ブーッ", se / "K02_ブーッ.wav")
    sfx.make("トン", se / "K03_トン.wav")
    print("ok:", media)


if __name__ == "__main__":
    main()
