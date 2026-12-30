"""1コマ目の写真の右（と下）を足す。主役がスマホの右ボタン（x>900）に入るとき、左へ寄せられるようにする。
python3 _共通/hook_pad.py → 部屋/hookNNw.jpg"""
from pathlib import Path

from PIL import Image, ImageFilter

D = Path(__file__).resolve().parent / "部屋"
PAD = {43: (190, 344), 47: (150, 272), 50: (150, 272), 52: (190, 344), 54: (150, 272), 56: (150, 272), 57: (190, 344), 58: (110, 199)}      # 足す幅（右, 下）px。元は 1200x2172。縦横の比は変えない


def right(im, r):
    """右の端の色をのばして、ぼかす"""
    w, h = im.size
    out = Image.new("RGB", (w + r, h))
    out.paste(im, (0, 0))
    out.paste(im.crop((w - 6, 0, w, h)).resize((r + 30, h)).filter(ImageFilter.GaussianBlur(8)), (w - 30, 0))
    m = Image.new("L", (30, 1))
    m.putdata([int(255 * k / 30) for k in range(30)])
    old = im.crop((w - 30, 0, w, h))
    out.paste(Image.composite(out.crop((w - 30, 0, w, h)), old, m.resize((30, h))), (w - 30, 0))
    return out


for n, (r, b) in PAD.items():
    im = right(Image.open(D / f"hook{n}.jpg").convert("RGB"), r)
    im = right(im.transpose(Image.ROTATE_90), b).transpose(Image.ROTATE_270)      # 下も同じ方法（左へ倒して、右を足す）
    im.save(D / f"hook{n}w.jpg", quality=92)
