"""script.md から、TapNow（ElevenLabs）に読ませる文を作る。場面（セクション）の間に [long pause] を入れる。

python channel_produce/shorts/tts_text.py <フォルダ> [S01,S02,...]   → 標準出力に読ませる文
読み間違えやすい語は、かなに直す（スキル9章の表）。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core.script import parse_script  # noqa: E402

KANA = [("1000万", "せんまん"), ("1000人", "せんにん"), ("4人", "よにん"), ("何階", "なんかい"), ("1階", "いっかい"),
        ("IQ", "アイキュー"), ("AI", "エーアイ"), ("Z世代", "ゼット世代"), ("7つ", "ななつ"), ("1つ", "ひとつ"),
        ("稟議", "りんぎ"), ("判子", "はんこ"), ("3階", "さんがい"), ("10秒", "じゅうびょう"), ("10万円", "じゅうまんえん"),
        ("1時間", "いちじかん"), ("2ミリ", "にミリ"), ("1枚", "いちまい"), ("23年", "にじゅうさんねん"),
        ("1500万", "せんごひゃくまん"), ("1等", "いっとう"), ("1から4", "いちから、よん"), ("1人", "ひとり"), ("1つ", "ひとつ"), ("1本", "いっぽん")]


def text_for(folder, scenes=None):
    parsed = parse_script((Path(folder) / "script.md").read_text(encoding="utf-8-sig"))
    out = []
    for sc in parsed.scenes:
        if scenes and sc.id not in scenes:
            continue
        for sec in sc.sections:
            out.append(sec.text)
    res = []
    for t in out:
        for a, b in KANA:
            t = re.sub(r"(?<![0-9０-９,])" + re.escape(a), b, t)
        res.append(t.strip())
    return " [long pause] ".join(res)


if __name__ == "__main__":
    print(text_for(sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else None))
