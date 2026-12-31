"""No.62〜89 の声（数本を続けて1回で読ませたもの）を、動画ごと・場面ごとに切り分ける（2026-12-31）。
python3 channel_produce/shorts/split_feb.py <mp3> 62 63 64 65
呼びかけ（_共通/narr_1から4.mp3）の場面にはコピーを入れる。
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import split_narration as sn  # noqa: E402
import tts_kana as k  # noqa: E402
from tts_kana_feb import yomi  # noqa: E402

EDGE = "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05,areverse"


def main(mp3, items):
    """items＝[(書き出し先, 読みの文)]。切った位置を返す"""
    sn.spoken_len = lambda t: float(sum(c not in "、。？！?,「」 　" for c in t))
    total = sn.duration(mp3)
    gaps = [(s, e) for s, e in sn.silences(mp3) if s > .2 and e < total - .2]
    chosen = sn.pick_gaps_v3(gaps, [t for _, t in items], total)
    cuts = [0.0] + [(a + b) / 2 for a, b in chosen] + [total]
    for (dst, t), a, b in zip(items, cuts, cuts[1:]):
        dst.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(mp3),
                        "-af", f"{EDGE},{EDGE}", "-c:a", "libmp3lame", "-q:a", "2", str(dst)], check=True)
    return cuts


if __name__ == "__main__":
    items = []
    for n in sys.argv[2:]:
        folder, sc = k.scenes(n)
        items += [(folder / "narr" / f"{key}.mp3", yomi(t)) for key, t in sc]
        if len(sc) < 8:
            (folder / "narr").mkdir(exist_ok=True)
            shutil.copy(HERE / "_共通/narr_1から4.mp3", folder / "narr" / "S08.mp3")
    cuts = main(sys.argv[1], items)
    for (dst, t), a, b in zip(items, cuts, cuts[1:]):
        d = sn.duration(dst)
        r = sn.spoken_len(t) / d
        print(dst.parts[-3][:14], dst.stem, f"{a:.1f}〜{b:.1f} {d:.1f}秒 1秒{r:.1f}音", "★" if not 4 < r < 7.5 else "")
