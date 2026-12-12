"""ショートの最初の1〜2秒（形式2）：AI 動画（ミニチュア模型を1階から最上階へなめる）に、サムネと同じ問いの文字を重ねる。

python channel_produce/shorts/make_opening.py <番号> <AI動画.mp4>
→ <フォルダ>/media/S01_冒頭.mp4（1080×1920・30fps・音なし）

AI 動画は TapNow の seedance-2.0-mini（720p・4秒・音なし、1本約48ポイント、2026-11-30）。
文字と暗い紺の帯は make_thumbs_mj.overlay と同じものなので、サムネと冒頭が同じ見た目になる。
AI 動画は後半で建物が崩れることがあるので、使うのは最初の2秒ほど（S01 の長さで切れる）。崩れは上の暗い部分に隠れやすい。
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_thumbs_mj import THUMBS, overlay  # noqa: E402


def main(n, video):
    folder = HERE / THUMBS[n][0]
    out = folder / "media" / "S01_冒頭.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        ov = Path(tmp) / "ov.png"
        overlay(n).save(ov)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(ov),
            "-filter_complex",
            "[0:v]scale=1080:1920:flags=lanczos,fps=30,unsharp=5:5:0.6[v];[v][1:v]overlay=0:0,format=yuv420p",
            "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", str(out)], check=True)
    print("ok:", out)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2])
