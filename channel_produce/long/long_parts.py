"""模型の写真の長尺（第10弾〜）で共通に使う文字・吹き出し・お金の札・音・書き出し。

make_long10.py〜make_long14.py は、ここから部品を読み、場面（SCENES）だけを書く。
    python channel_produce/long/make_long12.py               → 全部書き出して 完成.mp4
    python channel_produce/long/make_long12.py S01a S04c     → その場面だけ作り直して、つなぎ直す
    python channel_produce/long/make_long12.py --sheet       → 確認用の一覧（/tmp/sheet<番号>_*.jpg）
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
from core.script import parse_script  # noqa: E402
import photo_render as R  # noqa: E402

WHITE, AMBER, CYAN, GREY = (255, 255, 255, 255), (255, 186, 48, 255), (128, 208, 255, 255), (196, 206, 222, 255)
NAVY = (8, 16, 36, 255)
PLATE = (8, 16, 36, 215)
F = R.font
FULL = (0.5, 0.5, 1.0)

# 読ませるために かな書きにした言葉を、字幕だけ元の表記に戻す
R.SHOW.update({"がんじつ": "元日", "はたち": "二十歳", "おおやさん": "大家さん", "はんとし": "半年", "なんの人": "何の人",
               "あるかたは": "ある方は", "次の図面をかいて": "次の図面を描いて", "いれて": "入れて", "思いえがいて": "思い描いて"})


def T(*items, box=None):
    """items: (x, y, 文字, 大きさ, 色[, anchor])。box=(x0,y0,x1,y1) で暗い板を敷く"""
    im, d = R.layer()
    if box:
        d.rounded_rectangle(box, 26, fill=PLATE)
    for it in items:
        x, y, s, size, col = it[:5]
        d.text((x, y), s, font=F(size), fill=col, anchor=it[5] if len(it) > 5 else "mm", stroke_width=max(4, size // 13), stroke_fill=NAVY)
    return im


def head(s, size=84, col=WHITE, y=150, sub=None, subcol=AMBER, subsize=None, x=960):
    """上の見出し（1〜2行）。読みやすいように暗い板を敷く"""
    subsize = subsize or size
    w = max(F(size).getlength(s), F(subsize).getlength(sub) if sub else 0) / 2 + 46
    bottom = y + size * .75 + (subsize * 1.45 if sub else 0)
    items = [(x, y, s, size, col)] + ([(x, y + size * .62 + subsize * .82, sub, subsize, subcol)] if sub else [])
    return T(*items, box=(x - w, y - size * .75, x + w, bottom))


def tag(s, col=AMBER):
    """左上の札：いつ・誰"""
    im, d = R.layer()
    w = F(50).getlength(s)
    d.rounded_rectangle((60, 50, 60 + w + 76, 138), 14, fill=(8, 16, 36, 225))
    d.rectangle((60, 50, 74, 138), fill=col)
    d.text((104, 94), s, font=F(50), fill=WHITE, anchor="lm")
    return im


def name(x, y, s, sub, col):
    """人の近くに置く名札"""
    im, d = R.layer()
    w = max(F(58).getlength(s), F(44).getlength(sub)) + 60
    d.rounded_rectangle((x - w / 2, y - 72, x + w / 2, y + 72), 18, fill=(8, 16, 36, 225), outline=col, width=5)
    d.text((x, y - 28), s, font=F(58), fill=col, anchor="mm")
    d.text((x, y + 38), sub, font=F(44), fill=WHITE, anchor="mm")
    return im


def say(x, y, lines, tip, size=62):
    """声に出したセリフ（白い吹き出し、しっぽは話す人へ。tip=None は画面にいない人の声）"""
    im, d = R.layer()
    lines = [lines] if isinstance(lines, str) else lines
    w = max(F(size).getlength(s) for s in lines) / 2 + 48
    h = len(lines) * size * 1.35 / 2 + 26
    if tip:
        dx = max(-w + 60, min(w - 60, tip[0] - x))
        edge = y + h - 4 if tip[1] > y else y - h + 4
        d.polygon([(x + dx * .7 - 32, edge), (x + dx * .7 + 32, edge), tip], fill=(255, 255, 255, 245))
    d.rounded_rectangle((x - w, y - h, x + w, y + h), 34, fill=(255, 255, 255, 245))
    for i, s in enumerate(lines):
        d.text((x, y + (i - (len(lines) - 1) / 2) * size * 1.35), s, font=F(size), fill=(12, 22, 48, 255), anchor="mm")
    return im


def think(x, y, lines, tip, col=CYAN, size=62):
    """心の声（暗い丸い板＋小さな丸）"""
    im, d = R.layer()
    lines = [lines] if isinstance(lines, str) else lines
    w = max(F(size).getlength(s) for s in lines) / 2 + 56
    h = len(lines) * size * 1.35 / 2 + 30
    d.rounded_rectangle((x - w, y - h, x + w, y + h), 60, fill=(8, 16, 36, 225), outline=col, width=5)
    for k, r in ((.35, 17), (.7, 11)):
        ey = y + h if tip[1] > y else y - h
        px, py = x + (tip[0] - x) * (0.5 + k / 2), ey + (tip[1] - ey) * k
        d.ellipse((px - r, py - r, px + r, py + r), fill=(8, 16, 36, 225), outline=col, width=4)
    for i, s in enumerate(lines):
        d.text((x, y + (i - (len(lines) - 1) / 2) * size * 1.35), s, font=F(size), fill=WHITE, anchor="mm")
    return im


def money(x, y, label, value, col, size=120):
    """お金の札：小さい説明＋大きい数字"""
    im, d = R.layer()
    w = max(F(50).getlength(label), F(size).getlength(value)) / 2 + 44
    d.rounded_rectangle((x - w, y - 50 - size * .62, x + w, y + 34 + size * .62), 24, fill=PLATE, outline=col, width=5)
    d.text((x, y - size * .55), label, font=F(50), fill=WHITE, anchor="mm")
    d.text((x, y + size * .28), value, font=F(size), fill=col, anchor="mm")
    return im


def envelope(x, y, title, sub, col):
    """名前を書いた封筒（お金を分ける場面）"""
    im, d = R.layer()
    d.rounded_rectangle((x - 210, y - 130, x + 210, y + 150), 16, fill=(236, 214, 168, 255), outline=(150, 118, 70, 255), width=6)
    d.polygon([(x - 208, y - 128), (x + 208, y - 128), (x, y - 20)], fill=(222, 196, 146, 255), outline=(150, 118, 70, 255))
    d.text((x, y + 44), title, font=F(66), fill=(40, 30, 20, 255), anchor="mm")
    if sub:
        d.rounded_rectangle((x - 190, y + 176, x + 190, y + 250), 16, fill=PLATE)
        d.text((x, y + 212), sub, font=F(46), fill=col, anchor="mm")
    return im


def source(s):
    """画面の一番上の細い出典"""
    return T((960, 46, s, 42, WHITE), box=(960 - F(42).getlength(s) / 2 - 30, 12, 960 + F(42).getlength(s) / 2 + 30, 80))


def merge(*ims):
    out = ims[0].copy()
    for im in ims[1:]:
        out.alpha_composite(im)
    return out


def choice(*labels, y=440):
    """1・2（・3）の丸"""
    im, d = R.layer()
    cols = [AMBER, CYAN, (190, 235, 160, 255)]
    n = len(labels)
    for i, s in enumerate(labels):
        x = 960 + (i - (n - 1) / 2) * (1260 if n == 2 else 650)      # 真ん中の人物の顔を隠さない
        d.ellipse((x - 115, y - 115, x + 115, y + 115), fill=(8, 16, 36, 225), outline=cols[i], width=11)
        d.text((x, y - 4), str(i + 1), font=F(140), fill=cols[i], anchor="mm")
        d.text((x, y + 190), s, font=F(78), fill=WHITE, anchor="mm", stroke_width=7, stroke_fill=NAVY)
    return im


def ending():
    return T((960, 150, "人生の断面図", 150, WHITE), (960, 290, "次の図面を描いて、お待ちしています", 60, GREY))


def subscribe(small):
    """チャンネル登録の呼びかけ（声に合わせて上に小さく出す。人物の顔は隠さない）"""
    im = T((960, 82, small, 56, WHITE), box=(960 - F(56).getlength(small) / 2 - 40, 30, 960 + F(56).getlength(small) / 2 + 40, 134))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((960 - 265, 158, 960 + 265, 268), 55, fill=(214, 30, 38, 255))
    d.text((960, 211), "チャンネル登録", font=F(62), fill=WHITE, anchor="mm")
    return im


# 登録の呼びかけの文（長尺は全部同じ。声は 共通_登録の呼びかけ/ を使い回す。2027-01-02 ウル）
SUB_EARLY = "こういう、どっちが得かを、毎週、図面にしています。気になる人は、チャンネル登録を、お願いします。"
SUB_LAST = "この動画が、良かったと思った人は、チャンネル登録を、お願いします。"


# ---------- 音（合成。素材を買わない） ----------
def noise_wav(path, kind, seconds=40, sr=48000):
    """kind: wave=海の波, wind=冬の風, room=夜の部屋"""
    rng = np.random.default_rng(5)
    n = seconds * sr
    t = np.arange(n) / sr
    f = np.fft.rfftfreq(n, 1 / sr)
    out = []
    for ch in range(2):
        S = np.fft.rfft(rng.standard_normal(n))
        if kind == "wave":
            S *= 1 / np.sqrt(np.maximum(f, 60) / 400) / (1 + (f / 4200) ** 2)
            env = .25 + .75 * np.clip(np.sin(2 * np.pi * t / 6.7 + ch * .3), 0, 1) ** 1.6
        elif kind == "wind":
            S *= 1 / (1 + ((f - 420) / 260) ** 2)
            env = .45 + .3 * np.sin(2 * np.pi * t / 7.3 + ch) + .2 * np.sin(2 * np.pi * t / 3.1)
        else:
            S *= 1 / (1 + (f / 220) ** 2)
            env = 1
        y = np.fft.irfft(S, n)
        out.append(y / y.std() * .06 * env)
    a = (np.clip(np.stack(out, 1), -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(sr), w.writeframes(a.tobytes())


def ambience(folder, tl, spec):
    """spec: [(種類, 始めの場面, 終わりの場面, 音量)] → mix に渡す (wav, 開始秒, 音量)"""
    at = {k: (f / R.FPS, n / R.FPS) for k, _, f, n in tl}
    out = []
    for i, (kind, a, b, v) in enumerate(spec):
        base = folder / "parts" / f"_{kind}.wav"
        if not base.exists():
            noise_wav(base, kind)
        t0, t1 = at[a][0], sum(at[b])
        tail = min(4, (t1 - t0) / 3)  # ゆっくり消す（急に消えると、次の場面で声の響きが変わって聞こえる）
        p = folder / "parts" / f"_amb{i}.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(base), "-t", f"{t1 - t0:.2f}", "-af",
                        f"afade=t=in:d=0.6,afade=t=out:st={t1 - t0 - tail:.2f}:d={tail:.2f}", str(p)], check=True)
        out.append((p, t0, v))
    return out


# ---------- 書き出し ----------
def sections(folder):
    r = parse_script((folder / "script.md").read_text(encoding="utf-8-sig"))
    if r.errors:
        raise SystemExit("\n".join(r.errors))
    return [(s.key, s.text) for sc in r.scenes for s in sc.sections]


def main(folder, scenes, amb=(), bgm_volume=0.11):
    args = sys.argv[1:]
    secs = sections(folder)
    only = [a for a in args if a.startswith("S")]
    lack = [k for k, _ in secs if k not in scenes]
    if lack:
        raise SystemExit(f"絵がない場面: {lack}")
    if "--sheet" in args:
        import cv2
        _, res = R.render(folder, secs, scenes, only, preview=(.12, .38, .64, .93))
        rows = []
        for k, fr in res:
            row = np.concatenate(fr, 1)
            cv2.putText(row, k, (12, 345), 0, 1, (0, 0, 255), 2)
            rows.append(row)
        for i in range(0, len(rows), 7):
            cv2.imwrite(f"/tmp/sheet{folder.name[:2]}_{i // 7}.jpg", np.concatenate(rows[i:i + 7]), [1, 82])
        print("ok", len(rows))
        return
    tl, _ = R.render(folder, secs, scenes, only)
    out = folder / "完成.mp4"
    print("ok:", out, R.mix(folder, tl, out, ambience(folder, tl, amb), bgm_volume), "秒")
    for k, tx, f, n in tl:
        if k.endswith("a"):
            print(f"{int(f / 30 // 60)}:{int(f / 30 % 60):02d} {k} {tx[:20]}")


# ---------- サムネ（1280×720、左右2分割） ----------
def thumb(folder, left, right, top, lname, rname, bottom):
    """left/right: (写真, cx, cy, 倍率)、top: (x, 文字, 大きさ)、lname/rname: (x, 文字)、bottom: (x, 文字, 大きさ)"""
    from make_long01_thumb import heavy
    W, H = 1280, 720

    def crop(nm, cx, cy, z, w=636):
        im = Image.open(folder / "seedance_src" / f"{nm}.jpg").convert("RGB")
        ch = im.height / z
        cw = ch * w / H
        x = min(max(cx * im.width - cw / 2, 0), im.width - cw)
        y = min(max(cy * im.height - ch / 2, 0), im.height - ch)
        return ImageEnhance.Brightness(im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((w, H), Image.LANCZOS)).enhance(1.18)
    img = Image.new("RGB", (W, H), (255, 255, 255))
    img.paste(crop(*left), (0, 0))
    img.paste(crop(*right), (644, 0))
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(H):
        a = max(0, 200 * (1 - y / 250)) + max(0, 230 * (1 - (H - y) / 210))
        sd.line([(0, y), (W, y)], fill=int(min(235, a)))
    img = Image.composite(Image.new("RGB", (W, H), (5, 10, 28)), img, shade)
    d = ImageDraw.Draw(img)
    for it in top:
        heavy(d, (it[0], it[4] if len(it) > 4 else 14), it[1], it[2], it[3][:3])
    heavy(d, (lname[0], 470), lname[1], 74, AMBER[:3])
    heavy(d, (rname[0], 470), rname[1], 74, CYAN[:3])
    heavy(d, (bottom[0], 568), bottom[1], bottom[2], WHITE[:3])
    img.save(folder / "サムネイル.jpg", quality=93)
