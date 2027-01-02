"""長尺第23弾のお金の計算（元利均等、金利が変わるたびに残りの期間で返済額を計算し直す）"""
P, N = 45_000_000, 420


def pay(b, r, n):
    i = r / 12
    return b * i / (1 - (1 + i) ** -n)


def run(rate, months):
    b, paid, p = P, 0, 0
    for k in range(months):
        if k == 0 or rate(k) != rate(k - 1):
            p = pay(b, rate(k), N - k)
        b -= p - b * rate(k) / 12
        paid += p
    return paid / 1e4, b / 1e4, p


def var(after):
    return lambda k: .006 if k < 96 else .0075 if k < 102 else .01 if k < 114 else .0125 if k < 120 else after


def fix(k):
    return .0112


if __name__ == "__main__":
    for name, r in (("固定", fix), ("変動", var(.015))):
        for m in (96, 120):
            print(name, f"{m // 12}年", "払った%.0f万 残り%.0f万 月%.0f円" % run(r, m))
    print("固定 35年 %.0f万" % run(fix, N)[0])
    for a in (.0125, .015, .02, .0225):
        total, _, month = run(var(a), N)
        print("変動 以後%.2f%% 35年 %.0f万 月%.0f円" % (a * 100, total, month))
