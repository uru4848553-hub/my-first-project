"""指定した場面だけを1回で読ませた声を、場面ごとに切り分けて narr/ に入れる（読み間違いの録り直し用）。

    python channel_produce/shorts/split_keys.py <動画フォルダ> <録り直した声.mp3> S04a,S04b,S07a

全編を録り直さずにすむので、ポイントの節約になる。場面の文は script.md から読む。
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split_narration as S  # noqa: E402

EDGE = "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05,areverse"
TRIM = f"{EDGE},{EDGE}"  # 前と後ろの無音を取る


def main(folder, mp3, keys):
    parsed = S.parse_script((folder / "script.md").read_text(encoding="utf-8-sig"))
    text = {x.key: x.text for scene in parsed.scenes for x in scene.sections}
    total = S.duration(mp3)
    gaps = [(a, b) for a, b in S.silences(mp3) if a > .2 and b < total - .2]
    chosen = S.pick_gaps_v3(gaps, [text[k] for k in keys], total) if len(keys) > 1 else []      # 1場面だけなら切らない
    cuts = [0] + [(a + b) / 2 for a, b in chosen] + [total]
    for i, key in enumerate(keys):
        out = folder / "narr" / f"{key}.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{cuts[i]:.3f}", "-to", f"{cuts[i + 1]:.3f}", "-i", str(mp3),
                        "-af", TRIM, "-c:a", "libmp3lame", "-q:a", "2", str(out)], check=True)
        sec = S.duration(out)
        print(key, f"{cuts[i]:.2f}〜{cuts[i + 1]:.2f}秒", f"長さ {sec:.2f}秒", f"1秒に {S.spoken_len(text[key]) / sec:.1f} 音")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], sys.argv[3].split(","))
