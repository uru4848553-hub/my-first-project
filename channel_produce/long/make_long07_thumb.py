"""長尺第7弾「同じ課長の話」のサムネ（1280×720）：Seedance の居酒屋（乾杯する2人）の上に文字。
Astra v5 の案「受けた男／断った男　10年後」。新しい AI 画像は使わない。

python channel_produce/long/make_long07_thumb.py <居酒屋のコマ.png>  → 07_同じ課長の話/サムネイル.jpg
コマは: ffmpeg -ss 6.5 -i seedance_src/F_居酒屋.mp4 -frames:v 1 -vf "crop=1000:563:0:120,scale=1280:720" 出力.png
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_long01_thumb import AMBER, CYAN, WHITE, heavy  # noqa: E402


def main(src):
    w, h = 1280, 720
    img = Image.open(src).convert("RGB").resize((w, h))
    shade = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(shade)
    for x in range(w):   # 左を暗く（文字を読ませる）
        sd.line([(x, 0), (x, h)], fill=max(0, int(215 * (1 - x / 760))))
    img = Image.composite(Image.new("RGB", (w, h), (5, 10, 28)), img, shade)
    d = ImageDraw.Draw(img)
    heavy(d, (48, 60), "課長を", 80, WHITE)
    heavy(d, (48, 160), "受けた男", 118, AMBER)
    heavy(d, (48, 310), "断った男", 118, CYAN)
    heavy(d, (48, 490), "10年後、", 84, WHITE)
    heavy(d, (48, 590), "同じことを言った", 84, WHITE)
    dst = HERE / "07_同じ課長の話" / "サムネイル.jpg"
    img.save(dst, quality=92)
    print("ok:", dst)


if __name__ == "__main__":
    main(sys.argv[1])
