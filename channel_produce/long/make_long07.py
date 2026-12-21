"""長尺第7弾「同じ課長の話」の場面の絵（1920×1080）と、Seedance の動く場面。

python channel_produce/long/make_long07.py → channel_produce/long/07_同じ課長の話/media/S01a_動画.mp4, S01c_絵.png …
動く場面は 07_同じ課長の話/seedance_src/ の Seedance（720p 5秒・8秒）から、ナレーションの長さに合わせて作る。
ゆっくり再生（最大2倍）しても足りない分は、最後の絵をゆっくり寄せてつなぐ（止まった絵を作らない）。
ビルの階：1F 若手／2F 係長（ハルト）／3F 課長（アオイ）／4F 部長（ジュン）
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
from core.ffmpeg import still_to_video  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance  # noqa: E402
import make_long01 as L  # noqa: E402
from parts_1211 import (AMBER, LINE, LINE_DIM, WHITE, arrow, bubble, canvas, heading, person,  # noqa: E402
                        reason, room_say, save_all, set_cast, strength, text, tower)
from make_long01 import big  # noqa: E402


def _heading(d, s, y=120, color=LINE):
    text(d, (960, y), s, 56, fill=WHITE if color == LINE else color)


L.heading = _heading   # 見出しを大きく（v2：スマホで読めるように）。字幕の場所（y>830）には何も描かない

FOLDER = HERE / "07_同じ課長の話"
OUT = FOLDER / "media"
SRC = FOLDER / "seedance_src"
ROLES = ["若手", "係長", "課長", "部長"]
NAMES = ["", "ハルト", "アオイ", "ジュン"]
set_cast(ROLES, NAMES)
AOI, HARUTO = 2, 1


# ---------- 絵 ----------
def card(head, lines, amber=(), size=84, sub=None):
    def make():
        im, d = canvas()
        if head:
            _heading(d, head, y=170, color=AMBER)
        big(d, lines, y=460, size=size, amber=amber)
        if sub:
            text(d, (960, 740), sub, 52, fill=WHITE)
        return im
    return make


def research(title, year, draw, kind="研究"):
    def make():
        im, d = canvas()
        text(d, (960, 120), f"{kind}｜{title}（{year}）", 44, fill=LINE)
        draw(d)
        return im
    return make


def photo_card(head, lines, amber=(), size=96, sub=None, photo="izk48_16x9.png", dark=0.32):
    """居酒屋の写真を暗くして、大きな文字を重ねる（冒頭用）"""
    def make():
        im = Image.open(SRC / photo).convert("RGB").resize((1920, 1080), Image.LANCZOS)
        im = ImageEnhance.Brightness(im).enhance(dark)
        d = ImageDraw.Draw(im)
        if head:
            text(d, (960, 200), head, 60, fill=AMBER, stroke=4)
        top = 470 - (len(lines) - 1) * size * 0.65
        for i, line in enumerate(lines):
            text(d, (960, top + i * size * 1.3), line, size, fill=AMBER if i in amber else WHITE, stroke=5)
        if sub:
            text(d, (960, 760), sub, 64, fill=AMBER, stroke=5)
        return im
    return make


def overlay_png(name, draw):
    """動画に重ねる透明な絵（1920×1080）"""
    path = OUT / "_overlay" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw(ImageDraw.Draw(im))
    im.save(path)
    return path


def say_box(d, box, s, size=50, tail=None, color=WHITE):
    """声に出したセリフの吹き出し（角丸＋とがったしっぽ）"""
    d.rounded_rectangle(box, radius=30, outline=color, fill=(14, 27, 51), width=5)
    if tail:
        cx = (box[0] + box[2]) / 2
        base_y = box[3] if tail[1] > box[3] else box[1]
        d.polygon([(cx - 40, base_y), (cx + 40, base_y), tail], fill=(14, 27, 51), outline=color)
        d.line([(cx - 38, base_y), (cx + 38, base_y)], fill=(14, 27, 51), width=6)
    text(d, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), s, size, fill=WHITE)


def room_talk(floor, sub, say, lines=(), color=AMBER, pose="stand"):
    """1つの階の部屋。声に出したセリフ（考えごとは room_say）"""
    def make():
        im, d = canvas()
        box = L.room(d, floor, sub)
        person(d, 520, box[3] - 8, h=420, color=AMBER, pose=pose, width=6)
        size = 54
        while size > 36 and L.bp.font(size).getlength(say) > 900:
            size -= 2
        say_box(d, (700, 260, 1680, 420), say, size, tail=(600, 470))
        for k, s in enumerate(lines):
            text(d, (1200, 560 + k * 90), s, 60 if k == 0 else 48, fill=color if k == 0 else WHITE)
        return im
    return make


def quiz(q, choices, head="ここで、1問"):
    def make():
        im, d = canvas()
        text(d, (960, 140), head, 56, fill=AMBER)
        big(d, q, y=300, size=64)
        for k, c in enumerate(choices):
            y = 500 + k * 110
            d.rounded_rectangle([400, y - 45, 1520, y + 45], radius=14, outline=LINE, width=4)
            text(d, (460, y), "ABC"[k], 48, fill=AMBER, anchor="lm")
            text(d, (980, y), c, 46, fill=WHITE)
        return im
    return make


def as_kakaricho(fn):
    """係長だった頃のアオイ（2F）を描くときだけ、2階の名前をアオイにする"""
    def make():
        set_cast(ROLES, ["", "アオイ", "", "ジュン"])
        try:
            return fn()
        finally:
            set_cast(ROLES, NAMES)
    return make


def lines_card(head, items, hi=(), size=60, sub=None):
    """番号つきの箇条書き"""
    def make():
        im, d = canvas()
        heading(d, head, y=150, color=WHITE)
        for k, s in enumerate(items):
            y = 360 + k * 150
            col = AMBER if k in hi else (WHITE if not hi else LINE_DIM)
            text(d, (520, y), f"{k + 1}", size, fill=AMBER, anchor="mm")
            text(d, (600, y), s, size, fill=col, anchor="lm")
        if sub:
            text(d, (960, 790), sub, 48, fill=AMBER)
        return im
    return make


def two_people(left, right, head=None, sub_l="", sub_r=""):
    def make():
        im, d = canvas()
        if head:
            heading(d, head, y=130, color=WHITE)
        for x, (name, act, sub, col) in [(620, (*left, sub_l, AMBER)), (1300, (*right, sub_r, LINE))]:
            person(d, x, 560, h=300, color=col, width=6)
            text(d, (x, 620), name, 56, fill=col)
            text(d, (x, 700), act, 64, fill=WHITE)
            if sub:
                text(d, (x, 790), sub, 50, fill=col)
        return im
    return make


def s02e():
    im, d = canvas()
    heading(d, "2人の10年を、3つの図面で開ける", y=180, color=WHITE)
    d.line([(260, 560), (1660, 560)], fill=WHITE, width=5)
    for k, (x, lab, age) in enumerate([(300, "あの金曜", "38歳"), (760, "2年後", "40歳"), (1200, "5年後", "43歳"),
                                       (1620, "10年後", "48歳")]):
        d.ellipse([x - 18, 542, x + 18, 578], fill=AMBER if k else WHITE)
        text(d, (x, 650), lab, 50, fill=AMBER if k else WHITE)
        text(d, (x, 730), age, 38, fill=LINE_DIM)
    return im


def s02b():
    set_cast(ROLES, ["", "アオイ・ハルト", "空席 ×2", "ジュン"])
    try:
        return tower([1, 2], "来月、3階の課長の席が2つ空く", [(2, "課長の席が2つ空く"), (1, "係長の2人（38歳）")])()
    finally:
        set_cast(ROLES, NAMES)


def s02c():
    im, d = canvas()
    text(d, (960, 140), "金曜の夕方｜部長のジュンから", 44, fill=LINE)
    bubble(d, (460, 230, 1460, 380), "来月から、課長をやってみないか", 54, tail=(960, 430))
    d.rounded_rectangle([360, 520, 920, 800], radius=20, outline=AMBER, width=6)
    text(d, (640, 590), "課長の手当", 44, fill=WHITE)
    text(d, (640, 700), "月 +5万円", 72, fill=AMBER)
    d.rounded_rectangle([1000, 520, 1560, 800], radius=20, outline=LINE, width=6)
    text(d, (1280, 590), "残業代", 44, fill=WHITE)
    text(d, (1280, 700), "つかなくなる", 66, fill=LINE)
    return im


def s02d():
    im, d = canvas()
    text(d, (960, 150), "ここで、1問", 46, fill=AMBER)
    text(d, (960, 330), "あなたなら、受ける？", 90, fill=WHITE)
    for x, n, s, col in [(660, "1", "受ける", AMBER), (1260, "2", "断る", LINE)]:
        d.ellipse([x - 90, 470, x + 90, 650], outline=col, width=8)
        text(d, (x, 560), n, 110, fill=col)
        text(d, (x, 730), s, 60, fill=WHITE)
    return im


def r_apac(d):
    text(d, (960, 330), "アジアと太平洋の 14の国と地域", 60, fill=WHITE)
    text(d, (960, 450), "管理職ではない人に聞いた", 50, fill=LINE)
    text(d, (960, 620), "「管理職に、なりたいですか？」", 66, fill=AMBER)


def r_apac_num(d):
    text(d, (960, 300), "管理職になりたい日本人", 56, fill=WHITE)
    text(d, (960, 520), "21.4%", 200, fill=AMBER)
    text(d, (960, 740), "14の国と地域で、一番少ない", 50, fill=LINE)


def s06b():
    im, d = canvas()
    heading(d, "40歳のアオイ（課長）の1日", y=150, color=WHITE)
    for k, (t, s, col) in enumerate([("8:00", "部下の面談", WHITE), ("12:00", "ほかの部と打ち合わせ", WHITE),
                                     ("20:00〜", "やっと自分の図面", AMBER)]):
        y = 360 + k * 160
        text(d, (640, y), t, 64, fill=col, anchor="rm")
        d.line([(690, y), (760, y)], fill=LINE_DIM, width=4)
        text(d, (800, y), s, 60, fill=col, anchor="lm")
    return im


def r_kashima(d):
    text(d, (960, 230), "日本の男性 1,454人を 4年分", 56, fill=WHITE)
    text(d, (960, 310), "そのうち 管理職になったのは 133人", 46, fill=LINE)
    d.line([(300, 640), (1620, 640)], fill=WHITE, width=5)
    for x, lab, s, col in [(420, "なる前", "", LINE_DIM), (860, "なった直後", "まだ変わらない", LINE),
                           (1440, "2年後", "不調のサインが出る人 ↑", AMBER)]:
        d.ellipse([x - 16, 624, x + 16, 656], fill=col)
        text(d, (x, 720), lab, 46, fill=col)
        if s:
            text(d, (x, 550), s, 42, fill=col)
    text(d, (960, 800), "Kashima & Takahashi（2025）", 36, fill=LINE_DIM)


def r_kashima_good(d):
    text(d, (960, 300), "良い変化もあった", 56, fill=WHITE)
    text(d, (960, 420), "自分の役割が、はっきりする", 64, fill=AMBER)
    text(d, (960, 600), "理由の候補として調べたもの", 44, fill=LINE)
    text(d, (960, 700), "働く時間・仕事の重さが増えること", 56, fill=WHITE)


def r_johnston(d):
    text(d, (960, 230), "オーストラリアの研究者｜働く人を何年も追った", 44, fill=LINE)
    for k, (s, mark, col) in enumerate([("仕事の満足", "↑ しばらくは", AMBER), ("職を失わない安心", "↑ しばらくは", AMBER),
                                        ("健康・幸せ", "→ ほぼ変わらない", WHITE), ("心の健康（2年後）", "↓", LINE)]):
        y = 330 + k * 115
        text(d, (900, y), s, 56, fill=WHITE, anchor="rm")
        text(d, (980, y), mark, 60, fill=col, anchor="lm")
    text(d, (960, 800), "Johnston & Lee（2013）", 36, fill=LINE_DIM)


def s08d():
    return tower([2, 3], "決めるのは、いつも上の階", [(3, "部長"), (2, "課長（4つ年下）"), (1, "ハルト：決められない")])()


def r_whitehall(d):
    text(d, (960, 290), "イギリスの公務員 1万人以上を、何年も追った", 50, fill=WHITE)
    text(d, (960, 470), "仕事のやり方を", 60, fill=LINE)
    text(d, (960, 560), "自分で決められない人ほど", 72, fill=AMBER)
    text(d, (960, 680), "その後、心臓の病気になる人が多かった", 64, fill=WHITE)
    text(d, (960, 800), "Bosma ほか（1997）ホワイトホールII", 36, fill=LINE_DIM)


def r_anderson(d):
    text(d, (960, 250), "大学院の学生を、卒業の前と後で追った", 46, fill=WHITE)
    text(d, (960, 330), "幸せと強く結びついていたのは？", 52, fill=LINE)
    text(d, (960, 520), "身近な人たちからの尊敬", 84, fill=AMBER)
    text(d, (960, 640), "＞", 70, fill=WHITE)
    text(d, (960, 740), "収入などの社会的な地位", 56, fill=LINE)


def s11d():
    return two_people(("アオイ", "うらやましい"), ("ハルト", "うらやましい"), "48歳。2人とも、少しだけ",
                      "図面を描く時間が", "自分で決められる席が")()


def s12b():
    im, d = canvas()
    heading(d, "受けるか断るかの前に、紙に2つ", y=150, color=WHITE)
    d.rectangle([420, 260, 1500, 820], outline=WHITE, width=5)
    text(d, (500, 400), "① 今の仕事で、自分で決められること", 50, fill=AMBER, anchor="lm")
    d.line([(520, 500), (1400, 500)], fill=LINE_DIM, width=3)
    text(d, (500, 640), "② 自分を頼ってくれる人の名前", 50, fill=LINE, anchor="lm")
    d.line([(520, 740), (1400, 740)], fill=LINE_DIM, width=3)
    return im


SCENES = {
    "S01c": photo_card("10年前", ["課長を、やってみないか。", "1人は受けて、1人は断った"], amber=(0,)),
    "S01d": photo_card("先に、答えを", ["10年後に笑っていたのは、", "受けた方でも、断った方でもない"], amber=(1,), size=80,
                       sub="ある2つのものを、持っていた方　？　？"),
    "S02b": s02b,
    "S02c": s02c,
    "S02d": s02d,
    "S02e": s02e,
    "S03a": research("APAC就業実態・成長意識調査（パーソル総合研究所）", "2019年", r_apac, kind="調査"),
    "S03b": research("APAC就業実態・成長意識調査（パーソル総合研究所）", "2019年", r_apac_num, kind="調査"),
    "S03c": card("", ["日本では、なりたいと思っていない人が", "多数派"], amber=(1,), size=80),
    "S03d": two_people(("アオイ", "受けた"), ("ハルト", "断った"), "それでも、2人とも理由があった"),
    "S04a": card("", ["アオイが受けた、", "3つの理由"], amber=(1,), size=110),
    "S04b": lines_card("アオイが受けた、3つの理由", ["お金（残業が減れば、年収は上がる）", "いつか年下が上に来るのは、悔しい",
                                             "部のやり方を、自分の手で変えたい"], hi=(0, 1, 2)),
    "S04d": as_kakaricho(room_talk(HARUTO, "金曜の夜", "やってみます", ["その日のうちに返事"])),
    "S05a": card("", ["ハルトが断った、", "3つの理由"], amber=(1,), size=110),
    "S05b": lines_card("ハルトが断った、3つの理由", ["娘が来年、中学受験", "残業代を足すと、手当とほぼ同じ",
                                              "図面を描くのが、好きだ"], hi=(0, 1)),
    "S05c": lines_card("ハルトが断った、3つの理由", ["娘が来年、中学受験", "残業代を足すと、手当とほぼ同じ",
                                              "図面を描くのが、好きだ"], hi=(2,), sub="課長になれば、描く時間は、ほとんど消える"),
    "S05e": card("", ["どちらが正しいかは、", "まだ、誰にも分からない"], amber=(1,), size=90),
    "S06a": card("2年後", ["40歳のアオイ"], amber=(0,), size=110),
    "S06b": s06b,
    "S06e": quiz(["管理職になった人の心は、", "その後どうなった？"], ["すぐ良くなる", "すぐ悪くなる",
                                                     "少し遅れて、不調のサインが出る人が増える"], head="ここで、2問目"),
    "S07a": card("答え", ["少し遅れて、", "不調のサインが出る人が増える"], amber=(1,), size=90),
    "S07b": research("日本の男性の4年間", "2025年発表", r_kashima),
    "S07c": research("日本の男性の4年間", "2025年発表", r_kashima_good),
    "S07d": research("昇進のあとの変化", "2013年", r_johnston),
    "S07e": card("", ["昇進は、毒ではない。", "けれど、薬でもない。"], amber=(1,), size=96,
                 sub="アオイが眠れないのは、2年目に来やすい重さ"),
    "S08a": card("", ["では、断ったハルトは、", "楽だったのか？"], amber=(1,), size=90),
    "S08d": s08d,
    "S08e": research("イギリスの公務員（ホワイトホールII）", "1997年", r_whitehall),
    "S09a": card("5年後", ["43歳のアオイ"], amber=(0,), size=110),
    "S09b": room_say(AOI, "5年後", "答えを、自分で決められる", ["眠れない夜は、減っていた"]),
    "S09c": room_talk(AOI, "会議", "1回目で見落としたミスの数です", ["チェック 2回→1回 を", "アオイが止めた"]),
    "S09d": strength(AOI, "眠れない課長", "決める重さに慣れていく力"),
    "S09e": reason(1, "アオイの場合：上の階の重さは、2年目に来て、", "5年目に、手ごたえに変わった"),
    "S10a": card("5年後", ["43歳のハルト"], amber=(0,), size=110),
    "S10d": research("幸せと結びつくもの", "2012年", r_anderson),
    "S10e": strength(HARUTO, "出世しなかった人", "頼られる場所を作る力"),
    "S10f": reason(2, "幸せは、何階にいるかより、", "その階で、頼られているかと結びつく"),
    "S11b": two_people(("アオイ", "来年から部長"), ("ハルト", "若手を教える係"), "10年後。48歳"),
    "S11d": s11d,
    "S11e": card("2人とも、持っていた", ["自分で決められること", "自分を頼ってくれる人"], amber=(0, 1), size=90),
    "S11f": card("冒頭の答え", ["決められることと、頼られる場所。", "この2つを、持っていた方"], amber=(0,), size=80),
    "S12a": card("", ["もし今、あなたが", "同じ話をされたら"], amber=(1,), size=100),
    "S12b": s12b,
    "S12c": two_people(("アオイ", "受けた先で、増やした"), ("ハルト", "断った場所で、守った"), "どちらの道にも、2つは置いてあった"),
}
from parts_1211 import ending  # noqa: E402
SCENES["S12d"] = ending

# ---------- Seedance の動く場面 ----------
# key: (素材, 頭から飛ばす秒, 切り抜き w:h:x:y（1280×720の中）または None)
def ov_quote(d):
    say_box(d, (360, 90, 1560, 250), "「お前のほうを、選べばよかったかな」", 64)


def ov_names(d):
    text(d, (1620, 250), "アオイ", 64, fill=AMBER, stroke=5)
    text(d, (1620, 780), "ハルト", 64, fill=LINE, stroke=5)


def ov_kacho(d):
    say_box(d, (360, 80, 1560, 230), "この書き方に、そろえてもらえますか", 58, tail=(560, 330))
    text(d, (420, 780), "4つ年下の課長（昔の後輩）", 52, fill=AMBER, stroke=5, anchor="lm")


def ov_wakate(d):
    say_box(d, (300, 80, 1620, 230), "ハルトさん、この穴の位置、なんでここなんですか", 54)


def ov_comment(d):
    d.rectangle([0, 0, 1920, 1080], fill=(8, 16, 32, 120))
    text(d, (960, 230), "コメントに、数字1つ", 80, fill=WHITE, stroke=5)
    for x, n, s, col in [(660, "1", "受ける", AMBER), (1260, "2", "断る", LINE)]:
        d.ellipse([x - 110, 340, x + 110, 560], outline=col, width=10)
        text(d, (x, 450), n, 130, fill=col, stroke=4)
        text(d, (x, 650), s, 72, fill=WHITE, stroke=5)


# key: (素材, 頭から飛ばす秒, 切り抜き w:h:x:y（1280×720の中）または None, 重ねる絵 or None)
CLIPS = {
    "S01a": ("F_居酒屋.mp4", 0.0, None, None),
    "S01b": ("F_居酒屋.mp4", 4.0, "760:428:300:200", ov_quote),
    "S02a": ("A_ビル.mp4", 0.0, None, ov_names),
    "S04c": ("A_ビル.mp4", 0.0, "560:315:640:0", None),
    "S05d": ("A_ビル.mp4", 0.0, "560:315:640:380", None),
    "S06c": ("B_電話.mp4", 0.0, None, None),
    "S06d": ("B_電話.mp4", 3.0, "900:506:330:60", None),
    "S08b": ("C_年下課長.mp4", 0.0, None, None),
    "S08c": ("C_年下課長.mp4", 2.5, "640:360:560:340", ov_kacho),
    "S10b": ("D_若手.mp4", 0.0, None, None),
    "S10c": ("D_若手.mp4", 2.5, "560:315:600:370", ov_wakate),
    "S11a": ("F_居酒屋.mp4", 1.0, "1000:563:140:100", None),
    "S11c": ("izk48_16x9.png", 0.0, None, None),
    "S12e": ("E_全階.mp4", 0.0, None, ov_comment),
}
MAX_SLOW = 2.0


def dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def make_clip(key, src, ss, crop, need, dst, overlay=None):
    """src を need 秒以上の 1920×1080 動画にする"""
    scale = "scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p"
    if overlay is not None:
        raw = dst.with_name(dst.stem + "_raw.mp4")
        make_clip(key, src, ss, crop, need, raw)
        ff("-i", str(raw), "-i", str(overlay_png(key, overlay)), "-filter_complex", "[0][1]overlay=0:0,format=yuv420p",
           "-c:v", "libx264", "-crf", "16", str(dst))
        raw.unlink()
        return
    if src.suffix == ".png":
        still_to_video(str(src), str(dst), int(need * 30) + 1, 30, motion="in", zoom=1.08)
        return
    length = dur(src) - ss
    k = min(need / length, MAX_SLOW)
    vf = (f"crop={crop}," if crop else "") + f"setpts={k:.3f}*(PTS-STARTPTS)," + scale
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        a = tmp / "a.mp4"
        ff("-ss", f"{ss}", "-i", str(src), "-an", "-vf", vf, "-c:v", "libx264", "-crf", "16", str(a))
        rest = need - length * k
        if rest <= 0.05:
            a.replace(dst)
            return
        last = tmp / "last.png"
        ff("-sseof", "-0.1", "-i", str(a), "-frames:v", "1", "-update", "1", str(last))
        b = tmp / "b.mp4"
        still_to_video(str(last), str(b), int(rest * 30) + 2, 30, motion="in", zoom=1.06)
        lst = tmp / "l.txt"
        lst.write_text(f"file '{a}'\nfile '{b}'\n")
        ff("-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
           str(dst))


def make_clips():
    only = [a for a in sys.argv[1:] if a.startswith("S")]   # 場面を指定すれば、その動く場面だけ作り直す
    for old in OUT.glob("*_動画.mp4"):
        if not only or old.name.split("_")[0] in only:
            old.unlink()
    for key, (name, ss, crop, ov) in CLIPS.items():
        if only and key not in only:
            continue
        need = dur(FOLDER / "narr" / f"{key}.mp3") + 1.5
        make_clip(key, SRC / name, ss, crop, need, OUT / f"{key}_動画.mp4", ov)
    print("ok:", len(CLIPS), "本の動く場面")


if __name__ == "__main__":
    save_all(SCENES, OUT)
    if "--no-clips" not in sys.argv:
        make_clips()
    keys = set(SCENES) | set(CLIPS)
    missing = [p.stem for p in (FOLDER / "narr").glob("*.mp3") if p.stem not in keys]
    print("絵がない場面:", missing or "なし")
