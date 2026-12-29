"""No.39〜61 の全文ナレーションを場面ごとに切り、呼びかけ（_共通/narr_1から4.mp3）を最後の場面に入れる。
python3 channel_produce/shorts/split_0109to0131.py <全文mp3のフォルダ（39.mp3…）> [39 40 …]"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import split_narration as sn  # noqa: E402
from tts_kana import kana, scenes  # noqa: E402

sn.spoken_len = lambda t: float(sum(c not in "、。？！?,「」 　" for c in kana(t)))
src = Path(sys.argv[1])
for n in sys.argv[2:] or [str(i) for i in range(39, 62)]:
    folder, items = scenes(n)
    keys = [k for k, _ in items]
    print("==", folder.name)
    sn.main(folder, src / f"{n}.mp3", keys)
    allk = [s.key for sc in sn.parse_script((folder / "script.md").read_text(encoding="utf-8-sig")).scenes for s in sc.sections]
    for k in allk:
        if k not in keys:
            shutil.copy(HERE / "_共通/narr_1から4.mp3", folder / "narr" / f"{k}.mp3")
