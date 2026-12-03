"""ショートのナレーションを速くする（形式2：約5字/秒 → 約6.5字/秒）。

python channel_produce/shorts/speedup_narr.py <フォルダ> [倍率=1.25]
narr/*.mp3 を、音の高さを変えずに速くして上書きする（元は narr/_原速/ に残す。2回かけないように、残っていれば元から作り直す）。
ElevenLabs（TapNow 経由）には話す速さの設定がないため、ffmpeg の atempo で速くする。
"""
import shutil
import subprocess
import sys
from pathlib import Path


def main(folder, rate=1.25):
    narr = Path(folder) / "narr"
    orig = narr / "_原速"
    orig.mkdir(exist_ok=True)
    for mp3 in sorted(narr.glob("*.mp3")):
        keep = orig / mp3.name
        if not keep.exists():
            shutil.copy2(mp3, keep)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(keep), "-af", f"atempo={rate}",
                        "-c:a", "libmp3lame", "-q:a", "2", str(mp3)], check=True)
    print("ok:", narr, f"x{rate}")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.25)
