"""模型の写真・AI 動画に、声に合わせて文字を重ねる長尺の書き出し（長尺第8弾から）。

render_final.py との違い：全部の場面を写真・動画の上に作る（紺地の文字カードなし）。1場面を複数のカットに分け、
文字は「声がその言葉を言う瞬間」に出す。場面ごとに並列で書き出してつなぐので、約9分の動画が数分で終わる。

台本の場面ごとに SCENES[key] = {"shots": [...], "ov": [...]} を渡す（例：make_long08.py）
shot: dict(src="B", at=0 または "言葉"（そのカットが始まる所）, ss=動画の開始秒, sp=動画の速さ, z=(cx,cy,倍率,cx2,cy2,倍率2), dark=0〜1)
      src に2つの組 ("B","C") を渡すと左右の分割画面
ov:   dict(png=透明PNG(PIL), at=秒 または "言葉", until=秒/"言葉"/None)
"""
import re
import subprocess
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONT = str(ROOT / "assets/fonts/NotoSansJP-Black.ttf")
W, H, FPS = 1920, 1080, 30
LEAD, PAD, PAD_LAST = 0.1, 0.35, 7.0      # 最後の7秒は「次の動画」を置く余白
FADE = 0.25
cv2.setNumThreads(1)


@lru_cache(None)
def font(size):
    return ImageFont.truetype(FONT, size)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout)


# ---------- 声の時刻 ----------
def chunks_of(text, limit=26):
    def split(s):
        if len(s) <= limit:
            return [s]
        commas = [m.end() for m in re.finditer("、", s) if 0 < m.end() < len(s)]
        cut = min(commas, key=lambda c: abs(c - len(s) / 2)) if commas else len(s) // 2
        return split(s[:cut]) + split(s[cut:])
    out = []
    for sent in [x for x in re.split(r"(?<=[。？！])", text) if x.strip()]:
        out += split(sent)
    return out


_KKS = None


def _num(m):
    """数字 → ひらがなの読み（長さの見積もり用）"""
    n, out = int(m.group()), ""
    if n >= 10000:
        return str(n)
    for u, y in ((1000, "せん"), (100, "ひゃく"), (10, "じゅう")):
        q, n = divmod(n, u)
        if q:
            out += ("" if q == 1 else "にい") + y
    return out + ("にい" if n else "")


def mora(text):
    """読み上げたときの長さ（拍の数）。漢字と数字は読みに直して数える。pykakasi がなければ文字数"""
    global _KKS
    if _KKS is None:
        try:
            import pykakasi
            _KKS = pykakasi.kakasi()
        except ImportError:
            _KKS = False
    text = re.sub(r"[、。？！「」・]", "", text)
    if not _KKS:
        return float(len(text)) or 1.0
    text = re.sub(r"\d+", _num, text)
    return float(len(re.sub(r"[ゃゅょぁぃぅぇぉャュョァィゥェォ]", "", "".join(x["hira"] for x in _KKS.convert(text))))) or 1.0


def speech_times(narr, text):
    """字幕のかたまりごとの (開始, 終了)。文字数の割り振りを、実際の息継ぎ（無音）に合わせて直す"""
    log = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(narr), "-af", "silencedetect=n=-38dB:d=0.12",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    sil = [(a, b) for a, b in zip(st, en)]
    total = dur(narr)
    chunks = chunks_of(text)
    n = len(chunks) - 1
    if n <= 0:
        return [(0.0, total, chunks[0])]
    # 重み：文字＋句点の間。無音の候補から、割り振りに一番近く、長い無音を順に選ぶ（DP）
    w = [mora(c) for c in chunks]
    pause = [2.6 if c[-1] in "。？！" else 1.0 for c in chunks]
    full = sum(w) + sum(pause[:-1])
    ideal, acc = [], 0
    for i in range(n):
        acc += w[i]
        ideal.append((acc + pause[i] / 2) / full * total)
        acc += pause[i]
    cand = [((a + b) / 2, a, b) for a, b in sil if 0.2 < a and b < total - 0.1]
    if len(cand) < n:
        bounds = [(t, t) for t in ideal]
    else:
        m = len(cand)
        INF = 1e9
        dp = [[INF] * m for _ in range(n)]
        bk = [[-1] * m for _ in range(n)]
        for i in range(n):
            for j in range(m):
                gap = cand[j][2] - cand[j][1]
                cost = abs(cand[j][0] - ideal[i]) - min(gap, 0.8) * (2.0 if chunks[i][-1] in "。？！" else 0.8)
                if i == 0:
                    dp[i][j] = cost
                else:
                    k = min(range(j), key=lambda q: dp[i - 1][q], default=None)
                    if k is not None:
                        dp[i][j] = dp[i - 1][k] + cost
                        bk[i][j] = k
        j = min(range(m), key=lambda q: dp[n - 1][q])
        pick = [j]
        for i in range(n - 1, 0, -1):
            j = bk[i][j]
            pick.append(j)
        bounds = [(cand[j][1], cand[j][2]) for j in reversed(pick)]
    out, t0 = [], 0.0
    for i, c in enumerate(chunks):
        t1 = bounds[i][0] if i < n else total
        out.append((t0, t1, c))
        if i < n:
            t0 = bounds[i][1]
    return out


def when(times, at):
    """秒、または台本の中の言葉 → その言葉を言い始める秒"""
    if at is None or isinstance(at, (int, float)):
        return at
    full = "".join(c for _, _, c in times)
    p = full.find(at)
    if p < 0:
        raise SystemExit(f"台本にない言葉: {at}（{full[:30]}…）")
    for a, b, c in times:
        if p < len(c):
            return a + (b - a) * (mora(c[:p]) / mora(c) if p else 0)
        p -= len(c)


# ---------- 絵 ----------
def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


SHOW = {}      # 台本の かな書き → 字幕の表記


def subtitle(text):
    im, d = layer()
    text = text.strip()
    for a, b in SHOW.items():
        text = text.replace(a, b)
    size = 54
    while font(size).getlength(text) > 1700:
        size -= 2
    d.text((W / 2, 985), text, font=font(size), fill=(255, 255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(6, 12, 28, 255))
    return im


def prep(im):
    """透明 PNG → (範囲, 色×α, 1-α) にして速く重ねる"""
    box = im.getbbox()
    if not box:
        return None
    a = np.asarray(im.crop(box)).astype(np.float32)
    alpha = a[..., 3:4] / 255
    return box, a[..., 2::-1] * alpha, alpha


def paste(frame, ov, k):
    (x0, y0, x1, y1), col, alpha = ov
    r = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = np.clip(r * (1 - alpha * k) + col * k, 0, 255).astype(np.uint8)


class Source:
    def __init__(self, folder, name, still=False):
        mp4, jpg = folder / f"{name}.mp4", folder / f"{name}.jpg"
        self.still = still or not mp4.exists()
        if self.still:
            self.frames = [cv2.imread(str(jpg))]
        else:
            cap = cv2.VideoCapture(str(mp4))
            self.fps = cap.get(cv2.CAP_PROP_FPS)
            self.frames = []
            while True:
                ok, f = cap.read()
                if not ok:
                    break
                self.frames.append(f)

    def get(self, t):
        if self.still:
            return self.frames[0]
        x = min(max(t * self.fps, 0), len(self.frames) - 1)
        i, r = int(x), x - int(x)
        if r < 0.08 or i + 1 >= len(self.frames):
            return self.frames[i]
        return cv2.addWeighted(self.frames[i], 1 - r, self.frames[i + 1], r, 0)

    @property
    def length(self):
        return 0 if self.still else len(self.frames) / self.fps


def crop_to(img, cx, cy, z, w=W, h=H):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih) * z
    # 画面からはみ出さない範囲で中心を決める
    vw, vh = w / s, h / s
    x = min(max(cx * iw - vw / 2, 0), iw - vw)
    y = min(max(cy * ih - vh / 2, 0), ih - vh)
    M = np.float32([[s, 0, -x * s], [0, s, -y * s]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def ease(p):
    return p * p * (3 - 2 * p) * 0.35 + p * 0.65


def render_scene(job):
    folder, key, text, spec, nframes, dst, still_at = job
    times = [(a + LEAD, b + LEAD, c) for a, b, c in speech_times(folder / "narr" / f"{key}.mp3", text)]
    shots = spec["shots"]
    starts = [when(times, s.get("at", 0)) if i else 0.0 for i, s in enumerate(shots)]
    ends = starts[1:] + [nframes / FPS]
    srcs = {}

    def src(n, still):
        if (n, still) not in srcs:
            srcs[(n, still)] = Source(folder / "seedance_src", n, still)
        return srcs[(n, still)]

    ovs = []
    for o in spec.get("ov", []):
        p = prep(o["png"])
        a = when(times, o.get("at", 0))
        b = when(times, o.get("until"))
        ovs.append((a, b, p, o.get("k", 1.0)))
    subs = [(a, (times[i + 1][0] if i + 1 < len(times) else b + 0.3), prep(subtitle(c))) for i, (a, b, c) in enumerate(times)]
    grad = np.ones((H, 1, 1), np.float32)
    grad[860:, 0, 0] = np.linspace(1, 0.45, H - 860)
    grad = (np.repeat(np.repeat(grad, W, 1), 3, 2) * 255).astype(np.uint8)

    def frame_at(fi):
        t = fi / FPS
        si = max(i for i, a in enumerate(starts) if t >= a - 1e-6)
        s, t0, t1 = shots[si], starts[si], ends[si]
        p = ease(min(1, (t - t0) / max(t1 - t0, 0.1)))

        def one(name, z, w, ss):
            so = src(name, s.get("still", False))
            speed = 1.0
            if not so.still:
                speed = s.get("sp") or min(1.0, max(0.42, (so.length - ss - 0.05) / (t1 - t0)))
            img = so.get(ss + (t - t0) * speed)
            zz = z if len(z) == 6 else (*z, z[0], z[1], z[2] * 1.07)
            q = [zz[k] + (zz[k + 3] - zz[k]) * p for k in range(3)]
            return crop_to(img, *q, w=w)
        if isinstance(s["src"], tuple):
            l, r = s["src"]
            zl, zr = s["z"]
            ssl, ssr = s.get("ss", (0, 0))
            f = np.concatenate([one(l, zl, W // 2 - 4, ssl), np.full((H, 8, 3), (24, 14, 8), np.uint8), one(r, zr, W // 2 - 4, ssr)], 1)
        else:
            f = one(s["src"], s.get("z", (0.5, 0.5, 1.0)), W, s.get("ss", 0))
        if s.get("dark"):
            f = cv2.convertScaleAbs(f, alpha=1 - s["dark"])
            if s.get("blur"):
                f = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4)), (0, 0), 4), (W, H))
        f = cv2.multiply(f, grad, scale=1 / 255)
        for a, b, o, k in ovs:
            if t >= a and (b is None or t < b):
                paste(f, o, min(1, (t - a) / FADE + 0.15) * k if a > 0 else k)
        for a, b, o in subs:
            if a <= t < b:
                paste(f, o, 1.0)
        return f

    if still_at is not None:      # 確認用の1コマ
        out = []
        for x in still_at:
            fr = frame_at(min(int(nframes * x), nframes - 1))
            out.append(cv2.resize(fr, (640, 360), interpolation=cv2.INTER_AREA))
        return key, out
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "1",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-vf", "scale=out_color_matrix=bt709", str(dst)], stdin=subprocess.PIPE)
    for fi in range(nframes):
        enc.stdin.write(frame_at(fi).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit(f"{key} の書き出しに失敗")
    return key, None


def timeline(folder, sections):
    """[(key, text, 開始フレーム, フレーム数)]"""
    out, t = [], 0.0
    for i, (key, text) in enumerate(sections):
        d = LEAD + dur(folder / "narr" / f"{key}.mp3") + (PAD_LAST if i == len(sections) - 1 else PAD)
        out.append((key, text, round(t * FPS), round((t + d) * FPS) - round(t * FPS)))
        t += d
    return out


def render(folder, sections, scenes, only=None, preview=None, workers=4):
    parts = folder / "parts"
    parts.mkdir(exist_ok=True)
    tl = timeline(folder, sections)
    jobs = [(folder, k, tx, scenes[k], n, parts / f"{k}.mp4", preview) for k, tx, _, n in tl
            if not only or k in only]
    with ProcessPoolExecutor(workers) as ex:
        res = list(ex.map(render_scene, jobs))
    return tl, res


def mix(folder, tl, out, sfx=(), bgm_volume=0.11):
    """映像をつなぎ、ナレーション＋BGM＋効果音を重ねて -14 LUFS に。sfx: [(wav, 開始秒, 音量)]"""
    lst = folder / "parts" / "list.txt"
    lst.write_text("".join(f"file '{folder / 'parts' / (k + '.mp4')}'\n" for k, *_ in tl), encoding="utf-8")
    total = (tl[-1][2] + tl[-1][3]) / FPS
    inp, g, lab = ["-f", "concat", "-safe", "0", "-i", str(lst)], [], []
    n = 1
    for k, _, f0, _ in tl:
        inp += ["-i", str(folder / "narr" / f"{k}.mp3")]
        ms = int((f0 / FPS + LEAD) * 1000)
        g.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms}[a{n}]")
        lab.append(f"[a{n}]")
        n += 1
    for wav, at, vol in sfx:
        inp += ["-i", str(wav)]
        g.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(at * 1000)}|{int(at * 1000)},volume={vol}[a{n}]")
        lab.append(f"[a{n}]")
        n += 1
    inp += ["-stream_loop", "-1", "-i", str(folder / "bgm.mp3")]
    g.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={bgm_volume},atrim=0:{total:.3f},"
             f"afade=t=out:st={total - 1.5:.3f}:d=1.5[bgm]")
    lab.append("[bgm]")
    g.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0,apad,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[aud]")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", *inp, "-filter_complex", ";".join(g), "-map", "0:v", "-map", "[aud]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)],
                   check=True)
    return total
