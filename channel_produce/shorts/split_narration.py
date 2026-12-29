"""1本のナレーション（場面の間に長い間を入れて読ませたもの）を、場面ごとのファイルに切り分ける。

python channel_produce/shorts/split_narration.py <ショートのフォルダ> <ナレーション.mp3>
→ <フォルダ>/narr/S01.mp3, S02.mp3, … S09b.mp3

仕組み：無音（-35dB 以下が0.45秒以上）を探し、長い順に「場面の数−1」か所を選んで、その無音の真ん中で切る。
切った後、各ファイルの頭と終わりの無音を0.05秒まで詰める。
無音の数が足りないときは止める（場面の境目が分からないため。読ませ直すか、間を長くする）。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT))
from core.script import parse_script  # noqa: E402


def silences(path):
    out = subprocess.run(["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-35dB:d=0.45", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(starts, ends))


def pick_gaps(gaps, lengths, total):
    """境目を「場面の数−1」か所選ぶ。各場面の文字数から予想した境目の時刻に近く、
    しかも長い無音ほど選ばれやすくする（文の途中の短い間を、場面の境目と取り違えないため）"""
    n = len(lengths) - 1
    pause_total = sum(e - s for s, e in sorted(gaps, key=lambda g: g[1] - g[0], reverse=True)[:n])
    speech = max(total - pause_total, 1.0)
    cum, acc = [], 0
    for i, length in enumerate(lengths[:-1]):
        acc += length
        cum.append(acc)
    char_total = sum(lengths)
    mids = [(s + e) / 2 for s, e in gaps]
    # 予想の境目：話している時間を文字数で割り振り、それまでの境目の無音の平均の長さを足す
    avg_pause = pause_total / max(n, 1)
    expected = [speech * c / char_total + avg_pause * (i + 0.5) for i, c in enumerate(cum)]
    INF = float("inf")
    g = len(gaps)
    # dp[i][j]：i 番目の境目に j 番目の無音を使ったときの最小のずれ
    dp = [[INF] * g for _ in range(n)]
    back = [[-1] * g for _ in range(n)]
    for j in range(g):
        dp[0][j] = cost(mids[j], expected[0], gaps[j])
    for i in range(1, n):
        best, arg = INF, -1
        for j in range(g):
            if j - 1 >= 0 and dp[i - 1][j - 1] < best:
                best, arg = dp[i - 1][j - 1], j - 1
            if best < INF:
                dp[i][j] = best + cost(mids[j], expected[i], gaps[j])
                back[i][j] = arg
    j = min(range(g), key=lambda k: dp[n - 1][k])
    picked = []
    for i in range(n - 1, -1, -1):
        picked.append(gaps[j])
        j = back[i][j]
    return list(reversed(picked))


def spoken_len(t):
    """読み上げの長さの目安：かなに直してから数え、数字は1桁1.5文字分、句読点は数えない"""
    from tts_text import KANA
    for a, b in KANA:
        t = re.sub(r"(?<![0-9０-９,])" + re.escape(a), b, t)
    n = 0.0
    for ch in t:
        if ch.isdigit():
            n += 1.5
        elif ch in "、。？！,「」 　":
            continue
        else:
            n += 1
    return n


def pick_gaps_v2(gaps, texts, total, min_pause=None):
    """2026-12-11 追加。ElevenLabs は文の終わり（。？）にも [long pause] と同じくらいの間を入れるため、
    「文字数×速さ＋文の終わりの数×間」で境目の時刻を予想し、0.9秒以上の無音だけから選ぶ"""
    n = len(texts) - 1
    # [long pause] の間は文の終わりの間より長いことが多い。1.5秒から下げていき、境目の数だけ候補が集まる長さを使う
    th = 1.5 if min_pause is None else min_pause
    cands = [g for g in gaps if g[1] - g[0] >= th]
    while len(cands) < n and th > 0.45:
        th -= 0.05
        cands = [g for g in gaps if g[1] - g[0] >= th]
    if len(cands) < n:
        return None
    lens = [spoken_len(t) for t in texts]
    ends = [max(1, len(re.findall(r"[。？！?]", t.strip()))) for t in texts]
    p = sum(e - s for s, e in cands) / len(cands)
    pauses_total = (sum(ends) - 1) * p
    rate = max(total - pauses_total, 1.0) / sum(lens)
    expected, acc_t = [], 0.0
    for i in range(n):
        acc_t += lens[i] * rate + ends[i] * p
        expected.append(acc_t - p / 2)
    mids = [(s + e) / 2 for s, e in cands]
    INF = float("inf")
    g = len(cands)
    dp = [[INF] * g for _ in range(n)]
    back = [[-1] * g for _ in range(n)]
    for j in range(g):
        dp[0][j] = (mids[j] - expected[0]) ** 2
    for i in range(1, n):
        best, arg = INF, -1
        for j in range(g):
            if j - 1 >= 0 and dp[i - 1][j - 1] < best:
                best, arg = dp[i - 1][j - 1], j - 1
            if best < INF:
                dp[i][j] = best + (mids[j] - expected[i]) ** 2
                back[i][j] = arg
    j = min(range(g), key=lambda k: dp[n - 1][k])
    picked = []
    for i in range(n - 1, -1, -1):
        picked.append(cands[j])
        j = back[i][j]
    return list(reversed(picked))


def pick_gaps_v3(gaps, texts, total, min_gap=0.45, w_len=3.0, w_abs=0.02):
    """2026-12-12 追加。長尺（1回に20場面前後）では v2 がずれたため作り直し。
    0.45秒以上の無音すべてを候補にし、「各場面の長さ＝文字数×速さ＋文末の間×数＋場面の間」との差（場面ごと）
    ＋無音が長いほど有利＋全体の位置の差（小さめ）が最小になる組み合わせを DP で選ぶ。ショート5本は v2 と同じ結果"""
    n = len(texts) - 1
    cands = [g for g in gaps if g[1] - g[0] >= min_gap]
    if len(cands) < n:
        return None
    lens = [spoken_len(t) for t in texts]
    ends = [max(1, len(re.findall(r"[。？！?]", t.strip()))) for t in texts]
    glens = sorted((e - s for s, e in cands), reverse=True)
    p_long = sum(glens[:n]) / n if n else 0
    inner = sum(ends) - len(texts)
    # 文中の文末の間：候補の長さ上位から、境目分を除いた次の inner 個の平均
    rest = glens[n:n + inner] or [0.6]
    p_sent = sum(rest) / len(rest)
    rate = max(total - n * p_long - inner * p_sent, 1.0) / sum(lens)
    exp_d = [lens[i] * rate + (ends[i] - 1) * p_sent + p_long for i in range(len(texts))]
    exp_abs = []
    acc = 0
    for i in range(n):
        acc += exp_d[i]; exp_abs.append(acc - p_long / 2)
    mids = [(s + e) / 2 for s, e in cands]
    gl = [e - s for s, e in cands]
    G = len(cands); INF = float('inf')
    def c_local(d, e):
        return (d - e) ** 2 / max(e, 1.0)
    dp = [[INF] * G for _ in range(n)]; back = [[-1] * G for _ in range(n)]
    for j in range(G):
        dp[0][j] = c_local(mids[j], exp_d[0]) - w_len * gl[j] + w_abs * (mids[j] - exp_abs[0]) ** 2
    for i in range(1, n):
        for j in range(i, G):
            best, arg = INF, -1
            for k in range(i - 1, j):
                if dp[i - 1][k] == INF: continue
                v = dp[i - 1][k] + c_local(mids[j] - mids[k], exp_d[i])
                if v < best: best, arg = v, k
            if arg >= 0:
                dp[i][j] = best - w_len * gl[j] + w_abs * (mids[j] - exp_abs[i]) ** 2
                back[i][j] = arg
    # last section length
    j = min(range(G), key=lambda k: dp[n - 1][k] + c_local(total - mids[k], exp_d[n] - p_long) if dp[n-1][k] < INF else INF)
    picked = []
    for i in range(n - 1, -1, -1):
        picked.append(cands[j]); j = back[i][j]
    return list(reversed(picked))


def cost(mid, expected, gap):
    """予想とのずれ（秒の2乗）から、無音の長さぶんを引く（長い無音ほど境目らしい）"""
    return (mid - expected) ** 2 - 4.0 * (gap[1] - gap[0])


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def main(folder, narration, scenes=None):
    """scenes：シーン番号のリスト（例 ["S04","S05"]）。台本の一部だけを1回で読ませたときに使う"""
    folder, narration = Path(folder), Path(narration)
    result = parse_script((folder / "script.md").read_text(encoding="utf-8-sig"))
    if scenes:
        result.scenes = [sc for sc in result.scenes if sc.id in scenes]
    keys = [s.key for sc in result.scenes for s in sc.sections]
    total = duration(narration)
    # 頭と終わりの無音は境目にしない
    gaps = [(s, e) for s, e in silences(narration) if s > 0.2 and e < total - 0.2]
    if len(gaps) < len(keys) - 1:
        raise SystemExit(f"場面の境目が足りません：無音 {len(gaps)} か所、必要 {len(keys) - 1} か所。読ませ直してください")
    texts = [sec.text for sc in result.scenes for sec in sc.sections]
    chosen = pick_gaps_v3(gaps, texts, total) or pick_gaps_v2(gaps, texts, total) or pick_gaps(gaps, [len(t) for t in texts], total)
    cuts = [0.0] + [(s + e) / 2 for s, e in chosen] + [total]
    out_dir = folder / "narr"
    out_dir.mkdir(exist_ok=True)
    trim = ("silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05,"
            "areverse,silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05,areverse")
    for key, a, b in zip(keys, cuts, cuts[1:]):
        dst = out_dir / f"{key}.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(narration),
                        "-af", trim, "-c:a", "libmp3lame", "-q:a", "2", str(dst)], check=True)
        print(f"{key}: {a:6.2f}〜{b:6.2f}秒 → {duration(dst):.2f}秒")


if __name__ == "__main__":
    # 例：split_narration.py <フォルダ> <ナレーション.mp3> S04,S05
    main(sys.argv[1], sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
