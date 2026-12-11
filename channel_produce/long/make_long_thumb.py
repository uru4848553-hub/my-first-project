"""長尺のサムネ（1280×720）：縦長の Midjourney の絵を右に置き、左に問いの文字（予告ショートと同じ絵でつながりを出す）。

python channel_produce/long/make_long_thumb.py 3   → 03_仕事が集まる/サムネイル.jpg
python channel_produce/long/make_long_thumb.py 4   → 04_年収は何階/サムネイル.jpg
新しい Midjourney を使わない。make_long02_thumb.py を一般化したもの。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_long01_thumb import AMBER, CYAN, WHITE, font, heavy  # noqa: E402

SHORTS = HERE.parent / "shorts"
# 番号: (フォルダ, 絵, [(文字, 大きさ, 色)…], 帯)
THUMBS = {
    3: ("03_仕事が集まる", SHORTS / "16_仕事が集まる" / "サムネ素材_mj.png",
        [("仕事ができる人ほど", 70, WHITE), ("仕事が", 116, WHITE), ("増える理由", 116, AMBER)], "役職別に見える世界"),
    4: ("04_年収は何階", SHORTS / "17_年収は何階" / "サムネ素材_mj.png",
        [("あなたの年収は", 84, WHITE), ("何階？", 190, AMBER)], "データで見る4つの階"),
    # 2026-12-11：勝ち型「同じ〇〇、△△で違う」。絵は一番伸びたショート12・14と同じ（予告とのつながり）
    5: ("05_同じ会議", SHORTS / "12_同じ会議" / "サムネ素材_mj.png",
        [("同じ会議", 116, WHITE), ("4つの席で", 92, WHITE), ("見える世界が違う", 70, AMBER)], "役職別に見える世界"),
    6: ("06_給料日前", SHORTS / "14_同じボーナス" / "サムネ素材_mj.png",
        [("年収1000万でも", 80, WHITE), ("給料日前は", 104, WHITE), ("苦しい", 150, AMBER)], "年収別に見える世界"),
}


def main(n):
    folder, src, lines, band = THUMBS[n]
    w, h = 1280, 720
    pic = Image.open(src).convert("RGB")
    pic = pic.resize((round(pic.width * h / pic.height), h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 3))
    base = Image.new("RGB", (w, h), pic.getpixel((4, h // 2)))
    x0 = w - pic.width - 60
    mask = Image.new("L", pic.size, 255)
    md = ImageDraw.Draw(mask)
    for x in range(90):
        v = int(255 * x / 90)
        md.line([(x, 0), (x, h)], fill=v)
        md.line([(pic.width - 1 - x, 0), (pic.width - 1 - x, h)], fill=v)
    base.paste(pic, (x0, 0), mask)
    d = ImageDraw.Draw(base)
    x, y = 56, 60
    for s, size, col in lines:
        heavy(d, (x, y), s, size, col)
        y += int(size * 1.18)
    by = max(y + 20, 500)
    bw = font(44).getlength(band) + 60
    d.rounded_rectangle([x, by, x + bw, by + 78], radius=10, fill=AMBER)
    d.text((x + bw / 2, by + 39), band, font=font(44), fill=(10, 20, 46), anchor="mm", stroke_width=1, stroke_fill=(10, 20, 46))
    d.text((x, by + 105), "人生の断面図", font=font(42), fill=CYAN, stroke_width=1, stroke_fill=CYAN)
    out = HERE / folder / "サムネイル.jpg"
    base.save(out, quality=92)
    print("ok:", out)


if __name__ == "__main__":
    for a in sys.argv[1:] or ["3", "4", "5", "6"]:
        main(int(a))
