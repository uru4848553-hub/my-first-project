"""長尺第8弾「同じ転職の誘い」のサムネ（1280×720）：左＝雨の中のダイチ、右＝窓の中のレン。Astra v1 の案1。

python channel_produce/long/make_long08_thumb.py  → 08_同じ転職の誘い/サムネイル.jpg
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_long01_thumb import AMBER, CYAN, WHITE, heavy  # noqa: E402

FOLDER = HERE / "08_同じ転職の誘い"
W, H = 1280, 720


def crop(name, cx, cy, w, z):
    im = Image.open(FOLDER / "seedance_src" / f"{name}.jpg").convert("RGB")
    ch = im.height / z
    cw = ch * w / H
    x = min(max(cx * im.width - cw / 2, 0), im.width - cw)
    y = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    return ImageEnhance.Brightness(im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((w, H), Image.LANCZOS)).enhance(1.15)


def main():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    img.paste(crop("B", .315, .50, 636, 1.22), (0, 0))
    img.paste(crop("C", .615, .50, 636, 1.6), (644, 0))
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(H):   # 上と下だけ暗く（文字を読ませる）
        a = max(0, 200 * (1 - y / 250)) + max(0, 230 * (1 - (H - y) / 210))
        sd.line([(0, y), (W, y)], fill=int(min(235, a)))
    img = Image.composite(Image.new("RGB", (W, H), (5, 10, 28)), img, shade)
    d = ImageDraw.Draw(img)
    heavy(d, (215, 14), "年収+100万円", 140, AMBER)
    heavy(d, (36, 470), "移った男", 74, AMBER)
    heavy(d, (950, 470), "残った男", 74, CYAN)
    heavy(d, (205, 568), "10年後の差は？", 124, WHITE)
    img.save(FOLDER / "サムネイル.jpg", quality=93)


if __name__ == "__main__":
    main()
