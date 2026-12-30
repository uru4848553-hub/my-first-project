"""長尺16〜のサムネ（仮説H2：文字は1か所、夜の断面図の中で比べる2部屋だけ明るく）
使い方: python3 make_long16_thumb.py 16"""
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from long_parts import AMBER, HERE, WHITE
from make_long01_thumb import heavy

W, H = 1280, 720
# 番号: (フォルダ, 左の部屋, 右の部屋, 暗い部屋の絵, [(x, 文字, 大きさ, 色, y)])　部屋は (写真, cx, cy, 倍率)
T = {
    "16": ("16_年下の上司", ("J", .60, .37, 1.35), ("G", .345, .40, 1.45), ("D", "Q", "H", "E"),
           [(38, "上司が10歳下", 128, WHITE, 26), (850, "残る?", 142, AMBER, 16)]),
    "17": ("17_転勤を受けた男", ("E", .60, .56, 1.75), ("J", .38, .42, 1.12), ("O", "N", "D", "C"),
           [(38, "転勤で+80万円", 128, WHITE, 26), (905, "行く?", 134, AMBER, 22)]),
    "18": ("18_役職を外れた55歳", ("D", .28, .47, 1.55), ("K", .40, .42, 1.12), ("S", "N", "A", "H"),
           [(38, "55歳 −260万円", 120, WHITE, 30), (846, "辞める?", 116, AMBER, 32)]),
}


def crop(folder, nm, cx, cy, z, w, h):
    im = Image.open(folder / "seedance_src" / f"{nm}.jpg").convert("RGB")
    ch = im.height / z
    cw = ch * w / h
    x = min(max(cx * im.width - cw / 2, 0), im.width - cw)
    y = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    return im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((w, h), Image.LANCZOS)


def make(no):
    nm, left, right, dim, words = T[no]
    folder = HERE / nm
    img = Image.new("RGB", (W, H), (7, 12, 30))
    # 上と下の階：明かりの消えた部屋
    for i, n in enumerate(dim):
        x = 24 + (i % 2) * 622
        y = -170 if i < 2 else 688
        r = ImageEnhance.Brightness(ImageEnhance.Color(crop(folder, n, .5, .5, 1.0, 610, 343)).enhance(.35)).enhance(.22)
        img.paste(r, (x, y))
    glow = Image.new("RGB", (W, H))
    for x, spec in ((24, left), (646, right)):
        r = ImageEnhance.Brightness(crop(folder, *spec, 610, 480)).enhance(1.32)
        img.paste(r, (x, 196))
        ImageDraw.Draw(glow).rectangle((x - 6, 190, x + 616, 682), outline=(255, 190, 90), width=14)
    g = glow.filter(ImageFilter.GaussianBlur(9))
    img = Image.composite(Image.new("RGB", (W, H), (255, 200, 110)), img, g.convert("L").point(lambda v: min(200, v)))
    d = ImageDraw.Draw(img)
    for x, s, size, col, y in words:
        heavy(d, (x, y), s, size, col[:3])
    img.save(folder / "サムネイル.jpg", quality=94)


for n in sys.argv[1:] or T:
    make(n)
