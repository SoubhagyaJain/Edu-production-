"""Geometric and analytic views of prime counting. No network or session state."""

from copy import copy
from functools import lru_cache
from math import comb, cos, exp, isqrt, log, pi, prod, sin, sqrt

from .art import BG, C, G, M, R, V, W, Y, clamp, lerp, mix, smooth
from .cinema import aperture, arc, layer, leader, phrase

D = "#43516a"
GRID = "#29344a"
AQUA = "#6bf0d6"
BRASS = "#ffd27b"
ICE = "#b9cde6"
ZERO = (
    14.134725141735,
    21.022039639,
    25.010857580,
    30.424876126,
    32.935061588,
    37.586178159,
    40.918719012,
)
PRIMES = tuple(n for n in range(2, 251) if all(n % j for j in range(2, isqrt(n) + 1)))
WEIGHTS = {p**j: log(p) for p in PRIMES for j in range(1, 9) if p**j <= 250}


def zeta(z):
    """Euler–Maclaurin through B6, for the plotted part of the critical line."""
    n = 64
    tail = n ** (-z) * (
        n / (z - 1)
        + 0.5
        + z / (12 * n)
        - z * (z + 1) * (z + 2) / (720 * n**3)
        + prod(z + j for j in range(5)) / (30240 * n**5)
    )
    return sum(k ** (-z) for k in range(1, n)) + tail


def derivatives(n):
    # f'' = -2 f³ by differentiation of f'² = 1 - f⁴.
    a = [0, 1]
    for k in range(n - 1):
        a.append(
            -2
            * sum(
                comb(k, i) * comb(k - i, j) * a[i] * a[j] * a[k - i - j]
                for i in range(k + 1)
                for j in range(k - i + 1)
            )
        )
    return a


def wave(x, beta=0.5, height=ZERO[0]):
    return -2 * (x ** complex(beta, height) / complex(beta, height)).real


def point(j):
    return 180 + 40 * (j % 10), 388 + 40 * (j // 10)


def marker(s, word=None, n=0):
    if not word:
        return s.at(s.id)
    seq = [w["start"] for w in s.tl[s.index]["words"] if w["word"] == word]
    return seq[n] if seq and -len(seq) <= n < len(seq) else s.at(s.id)


def on(s, word=None, d=0.55, delay=-0.12, n=0):
    return smooth((s.t - marker(s, word, n) - delay) / d)


def pct(s, a, b):
    return smooth((s.prog() - a) / (b - a))


def near(s, k, d=0.6):
    return smooth(1 - abs(s.t - marker(s, k)) / d)


def txt(s, y, text, size=36, c=W, a=1, x=360, width=585, face=1):
    if a > 0:
        s.txt(x, y + (1 - a) * 8, text, size, c, face, width, a)


def title(s, text=None, sub=None, c=C):
    t = s.beat["label"] if text is None else text
    p = 1 if s.index == 0 else 0.80 + 0.20 * s.since(s.id, -0.06, 0.44)
    phrase(
        s,
        190,
        [(w, c if j == 0 else W) for j, w in enumerate(t.split())],
        49,
        p,
        595,
        2,
    )
    if sub:
        txt(s, 254, sub, 26, ICE, p, face=0)


def jewel(s, x, y, r, c=Y, a=1):
    if a <= 0:
        return
    for scale, alpha in [(2.3, 0.07), (1.6, 0.13), (1, 0.94)]:
        s.dot(x, y, r * scale, c, a=a * alpha)
    s.dot(x - r * 0.23, y - r * 0.23, r * 0.39, W, a=a * 0.85)


def shine(s, pts, p=1, c=C, sw=4, a=1):
    if p > 0 and a > 0:
        for w, f in [(sw * 3.8, 0.055), (sw * 1.85, 0.16), (sw, 1)]:
            s.trace(pts, p, c, w, a * f)


def grid(s, x, y, w, h, n=8, m=6, a=1):
    for j in range(n + 1):
        s.line(x + w * j / n, y, x + w * j / n, y + h, GRID, 1.25, a)
    for j in range(m + 1):
        s.line(x, y + h * j / m, x + w, y + h * j / m, GRID, 1.25, a)


def token(s, x, y, v, c=Y, r=41, a=1):
    if a <= 0:
        return
    s.dot(x, y, r + 4, c, 1, a * 0.4)
    s.dot(x, y, r, c, 0, a * 0.13)
    s.dot(x, y, r, c, 2.4, a)
    arc(s, x, y, r - 5, 208, 71, c, 2, a * 0.65)
    txt(s, y + r * 0.35, str(v), r * 1.06, c, a, x, r * 1.66)


def note(s, y, words, a=1, c=Y):
    txt(s, y, words, 32, c, a, face=2)


def eq(s, y, parts, size=47, a=1):
    if a > 0:
        phrase(s, y, parts, size, a, 598, 1)


def frac(s, x, y, u, v, c=W, a=1, sz=34, w=70):
    if a <= 0:
        return
    txt(s, y - 10, u, sz, c, a, x, w)
    s.line(x - w / 2, y, x + w / 2, y, c, 2.4, a)
    txt(s, y + sz + 2, v, sz, c, a, x, w)


def puzzle(s):
    k = s.id
    close = k == "close"
    reveal = k == "reveal"
    fold = pct(s, 0.19, 0.52) if reveal else pct(s, 0.51, 0.79) if close else 0
    if reveal:
        phrase(s, 178, [("The", W), ("Riemann", C)], 64, pct(s, 0, 0.28), 575, 2)
        phrase(s, 248, [("Hypothesis", W)], 62, pct(s, 0.17, 0.37), 575, 2)
    else:
        title(s)
    remain = 1 - fold
    challenge = k == "challenge"
    hook = k == "hook"
    fill = on(s, "product", 1.32, -0.37) if k == "product" else float(reveal or close)
    extra = on(s, "five", 0.38, -0.12) if k == "product" else fill
    if remain > 0:
        s.box(157, 365, 406, 406, "#0e1927", 17, D, 2, remain)
        edge = pct(s, 0.07, 0.86) if hook else 1
        s.trace(
            [(158, 380), (158, 770), (562, 770), (562, 365), (158, 365)],
            edge,
            BRASS,
            3,
            remain,
        )
        for j in range(100):
            x, y = point(j)
            p = smooth(fill * 108 - j)
            a = remain * (0.34 + 0.66 * (smooth(edge * 12 - j // 10) if hook else 1))
            s.dot(
                x, y, 8 + p * 3, C if p else ICE, 0 if p else 1.8, a * (0.52 + 0.48 * p)
            )
            if p:
                s.dot(x - 2, y - 3, 3, W, a=0.55 * a)
        txt(s, 307, "1 ≤ n ≤ 100" if not fill else "100 places", 34, BRASS, remain)
        if hook or challenge or k == "product":
            for j, (v, t) in enumerate(zip((3, 5, 7), ("three", "five", "seven"))):
                a = 0 if hook else on(s, t, 0.36) if challenge else 1
                x = 210 + 150 * j
                if a:
                    token(s, x, 930, v, Y, 44 + 7 * near(s, t) if challenge else 44, a)
                else:
                    s.dot(x, 930, 42, D, 2)
                    txt(s, 942, "?", 38, ICE, 1, x)
                if j and k == "product":
                    txt(s, 943, "×", 38, M, on(s, "distinct"), x - 75)
            if k == "product":
                txt(s, 1056, "= 105", 56, Y, extra)
            if hook:
                txt(s, 1040, "Which factors fit?", 31, ICE, pct(s, 0.48, 0.9))
        else:
            eq(s, 968, [("3 × 5 × 7", BRASS), ("=", M), ("105", R)], 48, remain)
    for j in range(5):
        x, y = mix(point(100 + j), (360, 745 - j * 79), fold)
        if extra:
            hit = (
                near(s, "fit", 0.87)
                if close
                else near(s, "five", 0.62)
                if k == "product"
                else 0
            )
            jewel(s, x, y, (11 + 5 * hit) * extra, R if fold < 0.58 else BRASS, extra)
            if hit:
                s.dot(x, y, 15 + hit * 6, BRASS, 2, hit)
    if fold:
        shine(s, [(360, 815), (360, 373)], fold, AQUA, 3)
        txt(s, 870, "½", 44, AQUA, fold)
        if reveal:
            arc(s, 360, 855, 45, -90, 360 * on(s, "riemann", 1.37, -0.21), AQUA, 2.5)
            txt(s, 975, "Levent Alpöge", 45, W, on(s, "levent"))
            txt(s, 1031, "with Claude", 34, BRASS, on(s, "claude", 0.37, -0.22))
        else:
            txt(s, 958, "Every nontrivial zero", 35, W, smooth((fold - 0.72) / 0.28))
            txt(s, 1024, "Real part = ½", 48, AQUA, on(s, "geometry", 0.7, -0.72))


def prime(s):
    title(s)
    p = on(s, "divisors", 0.65, -0.18)
    q = on(s, "every", 1.5)
    r = on(s, "twelve", 0.66, -0.24)
    token(s, 360, 430 - 87 * q, 7, BRASS, 74 - 22 * q)
    for j, (num, x) in enumerate([(1, 220), (7, 500)]):
        a = on(s, "one" if not j else "itself", 0.52, -0.15)
        end = mix((360, 506 - 112 * q), (x, 618 - 165 * q), p)
        s.line(360, 506 - 112 * q, *end, D, 3, p)
        token(s, end[0], end[1] + 42, num, ICE, 37, a)
    txt(s, 790, "1 × 7 = 7", 47, W, p * (1 - q))
    if q:
        s.line(145, 584, 575, 584, D, 2, q)
        token(s, 360, 680, 12, W, 49, q)
        txt(
            s,
            902,
            "unique prime factors",
            33,
            ICE,
            on(s, "unique", 0.71, -0.48) * (1 - r),
        )
        for j, (x, v, k) in enumerate([(239, 2, "two"), (481, 6, "two")]):
            s.line(360, 733, *mix((360, 733), (x, 795), r), C, 3, r)
            token(s, x, 837, v, C, 40, r)
        for j, x in enumerate([380, 582]):
            a = on(s, "two" if not j else "three", 0.4, -0.18, n=-1)
            s.line(481, 881, *mix((481, 881), (x, 949), a), C, 3, a)
            token(s, x, 991, j + 2, BRASS, 37, a)
        txt(s, 1023, "2 × 2 × 3", 33, BRASS, on(s, "three", 0.42, -0.1), 179, 201)


@lru_cache(None)
def integral_table(end):
    # Li(x) = integral from 2 to x, a common additive normalization.
    out = [0.0]
    for n in range(2, end):
        out.append(out[-1] + sum(1 / log(n + (j + 0.5) / 80) for j in range(80)) / 80)
    return out


def stairs(s):
    back = s.id == "return"
    title(s, sub="Count each prime once")
    n = 200 if back else 40
    x = lambda t: 88 + 544 * (t - 2) / (n - 2)
    sy = 392 / (50 if back else 14)
    y = lambda v: 750 - sy * v
    b = integral_table(n)
    grid(s, 88, 323, 544, 427)
    s.arrow(88, 750, 656, 750, ICE, 2)
    s.arrow(88, 750, 88, 294, ICE, 2)
    for j in (2, n // 2, n):
        txt(s, 795, str(j), 24, M, 1, x(j))
    q = pct(s, 0.02, 0.68) if back else pct(s, 0.02, 0.48)
    stop = 2 + (n - 2) * q
    steps = [(88, 750)]
    count = 0
    for p in PRIMES:
        if p > stop:
            break
        steps.extend([(x(p), y(count)), (x(p), y(count + 1))])
        count += 1
        if not back:
            s.dot(x(p), y(count), 4.8, C)
    steps.append((x(stop), y(count)))
    s.path(steps, C, 4)
    jewel(s, *steps[-1], 7, C)
    t = q if back else on(s, "smooth", 2.1)
    curve = [(x(i + 2), y(v)) for i, v in enumerate(b)]
    shine(s, curve, t, BRASS, 3)
    txt(
        s,
        881,
        (f"{count} primes" if count != 1 else "1 prime")
        + (" at 40" if not back and q == 1 else ""),
        33,
        C,
        1,
        202,
        294,
    )
    txt(s, 881, "Li(x) estimate", 32, Y, t, 511, 252)
    a = on(s, "gap", 0.6, -0.1) if back else pct(s, 0.75, 0.92)
    if a:
        pos = round(stop) if back else 19
        v = sum(p <= pos for p in PRIMES)
        u = b[pos - 2]
        s.line(x(pos), y(u), x(pos), y(v), R, 7, a)
        if not back:
            s.line(x(pos), y(v) + 5, x(pos), 750, R, 1.7, a, True)
        if not back:
            leader(
                s,
                [
                    (x(pos) - 88, 435),
                    (x(pos) - 11, 403),
                    (x(pos) - 49, 527),
                    (x(pos) - 9, y((v + u) / 2)),
                ],
                a,
                R,
                3,
            )
            txt(s, 410, "gap at 19", 28, R, a, x(pos) - 95, face=2)
            eq(
                s,
                1002,
                [("8", C), ("−", M), (f"{u:.2f}", Y), ("≈", M), (f"{v - u:.2f}", R)],
                43,
                a,
            )
        else:
            txt(s, 966, "For large x, up to a constant", 27, ICE, a)
            eq(
                s,
                1046,
                [("| count − Li(x) |", W), ("≤", M), ("C √x log x", G)],
                42,
                on(s, "scale", 1.05),
            )


def series(s):
    title(s)
    recipe = s.id == "recipe"
    if not recipe:
        t = on(s, "two", 0.74, -0.15)
        eq(
            s,
            615,
            [
                ("1 / 1ˢ", ICE),
                ("+", M),
                ("1 / 2ˢ", C),
                ("+", M),
                ("1 / 3ˢ", C),
                ("+ …", M),
            ],
            41,
            on(s, "zeta", 1.25, -1.21) * (1 - t),
        )
        txt(s, 706, "for Re(s) > 1", 28, M, on(s, "zeta", 0.76, -0.62) * (1 - t))
        eq(s, 373, [("ζ", C), ("(2)" if t > 0.5 else "(s)", Y)], 85)
        a = on(s, "reciprocals", 1.15, -0.2)
        for j, num in enumerate(range(1, 5)):
            x = 130 + 136 * j
            f = smooth(a * 5 - j)
            frac(s, x, 526, "1", str(num) + "²", ICE, f, 42, 70)
            txt(s, 541, "+" if j < 3 else "…", 37, M, f, x + 66)
            q = on(s, ["one", "quarter", "ninth", "so"][j], 0.43, -0.12)
            if q:
                s.arrow(x, 600, x, 678, C, 2, q)
                frac(s, x, 745, "1", str(num * num), BRASS, q, 39, 69)
        n = 1 + int(199 * pct(s, 0.69, 0.99))
        if s.prog() > 0.66:
            txt(s, 924, f"First {n} terms" if n > 1 else "First term", 29, M)
            txt(s, 1011, f"{sum(i**-2 for i in range(1, n + 1)):.5f}", 57, AQUA)
    else:
        eq(s, 351, [("ζ(2)", C), ("=", M), ("1 + ¼ + 1/9 + …", W)], 41)
        for j, prime_value in enumerate([2, 3]):
            y = 503 + j * 161
            start = on(s, "multiplying", 0.85, j * 0.58)
            h = on(s, "quarter" if not j else "ninth", 0.65, -0.21)
            token(s, 106, y, prime_value, BRASS, 36, start)
            txt(s, y + 10, "1", 36, W, start, 208)
            for v in range(1, 4):
                x = 208 + 113 * v
                txt(s, y + 10, "+", 27, M, start, x - 59)
                col = C if v == 1 and h > 0.4 else W
                frac(s, x, y, "1", str(prime_value ** (2 * v)), col, start, 32, 61)
                if v == 1:
                    s.box(x - 45, y - 55, 90, 118, None, 14, C, 3, h)
            txt(s, y + 9, "…", 31, M, start, 617)
        note(
            s,
            807,
            "and so on for each prime",
            on(s, "series", 0.51) * (1 - on(s, "twos")),
        )
        q = on(s, "threes", 0.84, -0.25)
        if q:
            for j, v in enumerate([4, 9]):
                x, y = mix((321, 503 + j * 161), (244 + j * 232, 855), q)
                if j == 0:
                    x -= 155 * sin(pi * q)
                frac(
                    s,
                    x,
                    y,
                    "1",
                    str(v),
                    C,
                    smooth(5 * q - 2.6) * (1 - pct(s, 0.71, 0.77)),
                    36,
                    58,
                )
            txt(s, 871, "×", 40, M, q * (1 - pct(s, 0.71, 0.77)))
        f = pct(s, 0.73, 0.85)
        frac(s, 360, 880, "1", "12²", BRASS, f, 54, 125)
        txt(s, 1042, "4 × 9 = 144", 34, ICE, f)


@lru_cache(None)
def orbit():
    return [zeta(0.5 + 1j * lerp(6, ZERO[0], j / 360)) for j in range(361)]


def plane(s):
    k = s.id
    title(s)
    if k == "plane":
        grid(s, 94, 350, 532, 520, 8, 8, pct(s, 0.13, 0.35))
        s.arrow(75, 740, 654, 740, ICE, 2)
        t = on(s, "complex", 0.84, -0.15)
        s.arrow(227, 862, 227, lerp(861, 310, t), ICE, 2, t)
        for i in (-1, 0, 1, 2, 3):
            txt(s, 777, str(i), 24, ICE, 1, 227 + i * 133)
        for i in (-1, 1, 2, 3):
            txt(
                s,
                750 - i * 130,
                f"{i}i" if abs(i) > 1 else ("i" if i > 0 else "−i"),
                24,
                ICE,
                t,
                186,
            )
        a = on(s, "point", 1.1, -0.5)
        x, y = mix((227, 740), (493, 480), a)
        q = on(s, "real", 1)
        r = on(s, "imaginary", 1.46, -0.16)
        s.line(x, y, x, 740, D, 2, a, True)
        s.line(227, y, x, y, D, 2, a, True)
        shine(s, [(227, 740), (493, 740)], q, C, 6)
        shine(s, [(227, 740), (227, 480)], r, BRASS, 6)
        jewel(s, x, y, 10, AQUA, a)
        eq(s, 421, [("2", C), ("+", M), ("2i", Y)], 44, a)
        txt(s, 954, "real = 2", 33, C, q, 213, 237)
        txt(s, 954, "imaginary = 2", 32, Y, r, 507, 247)
        txt(s, 1040, "i² = −1", 35, ICE, r)
    elif k == "extend":
        a = on(s, "right", 1, -0.57)
        b = on(s, "continuation", 2)
        grid(s, 80, 340, 560, 500, 8, 8)
        s.box(430, 340, 210 * a, 500, C, 0, a=0.16)
        s.box(430 - 350 * b, 340, 350 * b, 500, V, 0, a=0.14)
        s.arrow(80, 652, 657, 652, ICE, 2)
        s.arrow(290, 840, 290, 312, ICE, 2)
        s.line(430, 340, 430, 840, Y, 2, 1, True)
        for i in [-1, 0, 1, 2]:
            txt(s, 697, str(i), 26, ICE, 1, 290 + i * 140)
        txt(s, 438, "sum", 36, C, a, 535, 174, 2)
        txt(s, 510, "Re(s) > 1", 29, C, a, 535, 195)
        txt(s, 442, "extension", 36, V, b, 252, 300, 2)
        t = on(s, "except", 0.76)
        s.dot(430, 652, 13, BG)
        s.dot(430, 652, 13, R, 3)
        leader(s, [(446, 917), (427, 860), (499, 798), (449, 669)], t, R)
        txt(s, 988, "s = 1 is a pole", 37, R, t)
    elif k == "orbit":
        p = pct(s, 0.065, 0.595)
        t = lerp(6, ZERO[0], p)
        grid(s, 103, 305, 514, 230, 8, 5)
        for v in (0, 0.5, 1):
            x = 172 + 376 * v
            s.line(x, 305, x, 535, AQUA if v == 0.5 else D, 2)
            txt(s, 574, ("½" if v == 0.5 else str(v)), 24, ICE, 1, x)
        yy = 528 - (t - 6) * 25
        shine(s, [(360, 528), (360, yy)], 1, BRASS, 4)
        jewel(s, 360, yy, 9, BRASS)
        txt(s, yy + 10, f"≈ {t:.3f}i", 27, BRASS, 1, 465)
        txt(s, 269, "Input   ½ + it", 31, ICE)
        txt(s, 662, "Output   ζ(½ + it)", 32, ICE)
        grid(s, 105, 705, 510, 320)
        s.arrow(102, 822, 642, 822, M, 2)
        s.arrow(183, 1035, 183, 687, M, 2)
        txt(s, 861, "0", 28, W, 1, 148)
        pts = [(183 + 212 * z.real, 822 - 212 * z.imag) for z in orbit()]
        s.dot(183, 822, 17, BRASS, 2)
        shine(s, pts, p, C, 4)
        x, y = pts[round(360 * p)]
        jewel(s, x, y, 9, C)
        a = on(s, "zero", 0.52, -0.32)
        arc(s, 183, 822, 31 + 8 * near(s, "zero"), -90, 360 * a, G, 3)
        txt(s, 1010, "ζ(s) = 0", 34, G, a, 561, 149)
        txt(s, 458, "first zero", 29, Y, on(s, "input", 0.52, -0.15, -1), 482, 174, 2)


def strip(s, y1=327, y2=877, a=1):
    grid(s, 90, y1, 540, y2 - y1, 10, 9, a)
    s.box(139, y1, 442, y2 - y1, C, 0, a=0.046 * a)
    for x, k in [(139, "0"), (360, "½"), (581, "1")]:
        c = AQUA if k == "½" else M
        s.line(x, y1, x, y2, c, 3 if k == "½" else 1.5, a)
        txt(s, y2 + 47, k, 32, c, a, x)
    if s.id != "exclude":
        txt(s, y2 + 100, "real part", 26, ICE, a)


def critical(s):
    mirror = s.id == "mirror"
    title(s)
    q = 1 if mirror else on(s, "negative", 1.6, 0.53)
    if q < 1:
        txt(s, 413, "Trivial zeros", 37, M, 1 - q)
        s.line(91, 590, 627, 590, M, 2, 1 - q)
        for i in range(4):
            x = 588 - i * 147
            s.dot(x, 590, 10, V, 3, 1 - q)
            txt(s, 651, str(-2 * (i + 1)), 32, V, 1 - q, x)
    if q:
        strip(s, a=q)
        alpha = 1 - pct(s, 0.23, 0.53) if mirror else 1
        for j, t in enumerate(ZERO):
            y = 877 - t * 12.7
            a = alpha * (1 if mirror else smooth((s.prog() - 0.29) * 19 - j))
            jewel(s, 360, y, 6.6, BRASS, a)
            txt(s, y + 8, f"≈ {t:.3f}", 21, ICE, a, 449, 134)
        if not mirror:
            txt(
                s,
                280,
                "1859   •   Riemann’s conjecture",
                29,
                ICE,
                on(s, "proposed", 0.6, -1),
            )
            shine(s, [(360, 877), (360, 326)], on(s, "exactly", 1.26, -0.28), AQUA, 4)
            eq(
                s,
                1058,
                [("nontrivial zero", Y), ("→", M), ("Re(s) = ½", G)],
                36,
                on(s, "half", 0.59, -0.69),
            )
        else:
            txt(s, 266, "Trillions checked", 31, ICE, alpha)
            txt(s, 266, "Hypothetical  •  any height", 28, BRASS, 1 - alpha)
            a = on(s, "pair", 0.87, -0.51)
            b = on(s, "reflected", 0.86, -0.19)
            for j, r in enumerate((a, b)):
                x = 360 + (1 - 2 * j) * 88.4 * r
                s.line(360, 609, x, 609, R, 2.5, r, True)
                s.dot(x, 609, 15, R, 4, r)
                txt(s, 557, "0.7" if not j else "0.3", 32, R, r, x)
            arc(s, 360, 609, 89, 0, -180 * b, R, 2, b * 0.65)
            note(s, 1044, "Symmetry still holds", on(s, "rule", 0.88), Y)


def weighted(s):
    k = s.id
    title(s)
    if k == "weigh":
        grid(s, 83, 411, 557, 323, 12, 4)
        a = on(s, "weight", 2.1, -0.12)
        b = on(s, "powers", 1.1, -0.13)
        for j in range(1, 13):
            x = 60 + j * 46.4
            p = j in PRIMES
            height = 110 * WEIGHTS.get(j, 0)
            q = a if p else b
            if height:
                s.box(x - 12, 734 - height * q, 24, height * q, BRASS if p else C, 4)
                if j in (2, 4, 8):
                    s.dot(
                        x,
                        734 - height * q,
                        7,
                        AQUA,
                        a=on(s, {2: "two", 4: "four", 8: "eight"}[j]),
                    )
            txt(s, 774, str(j), 23, ICE if p or height * q else D, 1, x)
        c = on(s, "two", 1, -0.16)
        s.line(119, 734 - log(2) * 110, 560, 734 - log(2) * 110, AQUA, 2, c, True)
        eq(
            s,
            908,
            [("log (2 × 3)", W), ("=", M), ("log 2 + log 3", Y)],
            41,
            on(s, "multiplication", 1.32, -0.48) * (1 - on(s, "powers", 0.78, -0.26)),
        )
        eq(s, 350, [("prime p", Y), ("→", M), ("log p", Y)], 38, a)
        eq(s, 917, [("2", Y), ("4", C), ("8", C), ("→", M), ("log 2", AQUA)], 45, c)
        txt(
            s,
            1005,
            "Add these weights to get ψ(x)",
            30,
            W,
            on(s, "equally", 0.6, -0.43),
        )
    elif k == "wave":
        grid(s, 100, 321, 521, 300)
        p = pct(s, 0, 0.4)

        def xy(t, v):
            return 100 + 521 * t / 64, 621 - 4.55 * v

        pts = [xy(0, 0)]
        y = 0
        for n in range(1, 65):
            pts.append(xy(n, y))
            y += WEIGHTS.get(n, 0)
            pts.append(xy(n, y))
        s.trace(pts, p, C, 3)
        shine(s, [xy(0, 0), xy(64, 64)], on(s, "straight", 1, -0.55), BRASS, 3)
        txt(s, 283, "ψ(x)", 30, C, 1, 155)
        txt(s, 284, "trend = x", 29, Y, p, 528)
        for x in (0, 32, 64):
            txt(s, 661, str(x), 23, M, 1, xy(x, 0)[0])
        a = on(s, "formula", 1.08)
        eq(
            s,
            759,
            [("ψ(x) − x", C), ("=", M), ("waves", Y), ("+ corrections", ICE)],
            33,
            a,
        )
        b = on(s, "zero", max(0.6, marker(s, "wave") - marker(s, "zero")), -0.22)
        s.line(83, 908, 635, 908, D, 2, a)
        pts = [
            (92 + 540 * j / 520, 908 - 66 * wave(lerp(2, 64, j / 520)))
            for j in range(521)
        ]
        shine(s, pts, b, BRASS, 3.3)
        if b > 0:
            jewel(s, *pts[round(520 * b)], 8, BRASS)
            s.line(
                pts[round(520 * b)][0],
                829,
                pts[round(520 * b)][0],
                978,
                BRASS,
                2,
                b * (1 - on(s, "wave", 0.64)),
            )
        txt(s, 1050, "First pair   ≈   ½ ± 14.135i", 27, ICE, a)
    else:
        growth = k == "growth"
        a = on(s, "right", 2, -0.28) if growth else 1
        beta = 0.5 + 0.2 * a
        txt(s, 274, "One pair   •   growth model", 26, M)
        eq(s, 385, [("real part", W), (f"{beta:.2f}", R if a else C)], 48)
        grid(s, 81, 475, 558, 388, 10, 6)
        s.line(81, 669, 639, 669, M, 1.8)
        times = [2 * exp(5.12 * j / 600) for j in range(601)]
        # A single normalized sinusoid using log-scale x. Schematic envelopes.
        f = lambda j: 81 + 558 * j / 600
        for sign in (-1, 1):
            pts = [(f(j), 669 + sign * 3 * t**0.5) for j, t in enumerate(times)]
            s.path(pts, AQUA, 2.4, 0.94, False, True)
        pts = [(f(j), 669 - 3 * t**beta * cos(5 * log(t))) for j, t in enumerate(times)]
        vis = pct(s, 0, 0.52) if growth else 1
        with aperture(s, 80, 475, 560, 388):
            shine(s, pts, vis, BRASS if growth else R, 3.5)
            if growth:
                jewel(s, *pts[round(600 * vis)], 7, BRASS)
            if not growth:
                q = on(s, "cancel", 0.93, -0.66) * (1 - on(s, "hide"))
                s.trace([(x, 1338 - y) for x, y in pts], 1, V, 3, q)
                b = on(s, "upward", 1.59, -0.89)
                track = on(s, "even", 2.02, -0.93)
                s.line(82, 669, 82 + 552 * track, 669, W, 3, track * (1 - b))
                j = next(
                    i
                    for i in range(601)
                    if times[i] > 80 and cos(5 * log(times[i])) > 0.99
                )
                s.dot(*pts[j], 22 + near(s, "upward") * 8, R, 3, b)
                s.arrow(pts[j][0], 689, pts[j][0], pts[j][1] + 20, W, 3, b)
        txt(s, 910, "x increases on a log scale", 24, M)
        if growth:
            eq(
                s,
                1018,
                [("√x", AQUA), ("vs", M), ("x", R), ("to the power 0.7", R)],
                37,
                a,
            )
            note(s, 1011, "square root growth", on(s, "half") * (1 - a), AQUA)
        else:
            txt(s, 1012, "Landau’s one-sided test", 38, W, on(s, "theorem"))


def sieve(s):
    title(s, sub="Shortened proof   •   an example with d = 9,239")
    a = on(s, "filters", 0.88, -0.15)
    b = on(s, "remainders", 1)
    c = on(s, "division", 1.12, -0.07)
    for j, n in enumerate((18481, 258721)):
        x = 201 + j * 318
        txt(s, 371, f"{n:,}", 46, Y, 1, x)
        s.line(x, 405, x, 405 + 105 * a, ICE, 2)
        txt(s, 567, "remainder 1", 30, C, b, x, 258)
        s.line(x, 589, x, 589 + 68 * c, D, 2)
        txt(s, 701, "split" if not j else "inert", 34, M if not j else G, c, x, 229, 2)
        if c:
            if not j:
                s.line(135, 688, 267, 688, R, 3, c)
            else:
                arc(s, x, 689, 72, -20, 360 * c, G, 2)
    txt(s, 459, "÷ 18,480", 31, ICE, a)
    q = on(s, "less", 2.3, -0.42)
    if q:
        s.arrow(108, 1001, 627, 1001, M, 2, q)
        pts = [
            (120 + 484 * i / 180, 1000 - 171 * ((1 / (1 + 4 * i / 180) - 0.2) / 0.8))
            for i in range(181)
        ]
        shine(s, pts, q, BRASS, 3)
        jewel(s, *pts[round(q * 180)], 6, Y, q)
        txt(s, 875, "weight   1/n − 1/x", 31, BRASS, q, 408)
        txt(s, 1057, "cutoff x", 27, ICE, on(s, "cutoff", 0.84), 566)
        s.line(604, 947, 604, 1009, BRASS, 3, on(s, "x", 0.58, -0.32))


def lattice(s, y, a=1, shear=0, wavefront=0):
    def pt(i, j):
        return 360 + 45 * i + 18 * j * shear, y + 45 * j - 6 * shear * abs(j)

    for i in range(-5, 6):
        s.line(*pt(i, -3), *pt(i, 3), D, 1.5, a * 0.78)
    for j in range(-3, 4):
        s.line(*pt(-5, j), *pt(5, j), D, 1.5, a * 0.78)
        for i in range(-5, 6):
            t = clamp(1 - abs(sqrt(i * i + j * j) - wavefront))
            s.dot(*pt(i, j), 3.2 + 3 * t, BRASS if t > 0.48 else AQUA, a=a)
    shine(s, [pt(0, 0), pt(1, 0), pt(1, -1), pt(0, -1), pt(0, 0)], 1, BRASS, 3, a)


@lru_cache(None)
def lemniscate():
    # Taylor series for |x| <= 1.21, then reflect using the real quarter period.
    a = derivatives(85)
    from math import factorial

    def f(t):
        u = min(t, 2.6220575542921196 - t)
        return sum(a[j] * u**j / factorial(j) for j in range(1, 86, 4))

    return [
        ((j - 200) * 0.013, (-1 if j < 200 else 1) * f(abs(j - 200) * 0.013))
        for j in range(401)
    ]


def arithmetic(s):
    k = s.id
    title(
        s,
        sub={
            "inert": "Model   •   numbers of the form a + bi",
            "model": "Model   •   lemniscate sine",
            "factors": "Model   •   square lattice",
            "theta": "Proof   •   grids with extra symmetry",
            "logsum": "Small example   •   a positive multiple N",
        }[k],
    )
    if k == "inert":
        lattice(s, 480, pct(s, 0, 0.21), 0, pct(s, 0.06, 0.39) * 6)
        a = on(s, "split", 1.02, -0.43)
        eq(
            s,
            755,
            [("5", BRASS), ("=", M), ("(2 + i)", C), ("×", M), ("(2 − i)", C)],
            46,
            a,
        )
        b = on(s, "stay", 0.75, -0.31)
        token(s, 174, 906, 3, Y, 42, b)
        token(s, 302, 906, 7, Y, 42, on(s, "inert", 0.48, -0.33))
        txt(s, 915, "stay prime", 32, G, b, 490, 197)
        note(s, 1047, "inert primes", on(s, "inert", 0.55, -0.22), G)
        s.trace(
            [(145, 966), (215, 983), (309, 984), (341, 977)],
            on(s, "force", 1, -0.1),
            G,
            3,
        )
    elif k == "model":
        grid(s, 84, 361, 552, 317)
        s.arrow(80, 519, 656, 519, ICE, 2)
        s.arrow(360, 683, 360, 327, ICE, 2)
        pts = [(360 + 102 * x, 519 - 121 * y) for x, y in lemniscate()]
        shine(s, pts, 0.32 + 0.68 * pct(s, 0, 0.34), C, 4)
        txt(s, 302, "Rubinstein  •  §6", 24, M, on(s, "michael", 1.13, -0.38))
        a = pct(s, 0.31, 0.58)
        j = round(105 + 95 * a)
        x, v = lemniscate()[j]
        u, y = pts[j]
        f = 121 / 102 * sqrt(max(0, 1 - v**4))
        s.line(u - 95, y + 95 * f, u + 95, y - 95 * f, BRASS, 3)
        jewel(s, u, y, 8, BRASS)
        txt(s, 734, "at zero", 27, M, a)
        q = pct(s, 0.55, 0.78)
        n = 1 + round(8 * q)
        for i in range(1, 10):
            c = BRASS if i == n else C if i < n else D
            x = 68 + 58 * i
            s.dot(x, 830, 21 + near(s, "ninth") * 7 * (i == 9), c, 2)
            txt(s, 839, str(i), 24, c, 1, x)
        txt(s, 928, f"Derivative {n}", 34, W)
        val = derivatives(n)[-1]
        if n < 9 or on(s, "thousand", 0.53, -0.48):
            txt(
                s,
                1027,
                f"{val:,}",
                59,
                BRASS,
                1 if n < 9 else on(s, "thousand", 0.53, -0.48),
            )
    elif k == "factors":
        t = on(s, "three", 0.73, -0.6)
        b = on(s, "seven", 0.62, -0.13)
        arc(s, 466, 464, 39, -90, 360 * b, Y, 3, b)
        c = on(s, "square", 1.2, -0.34)
        txt(s, 379, "3,024", 69, W)
        eq(
            s,
            486,
            [("2⁴", M), ("×", D), ("3³", BRASS), ("×", D), ("7", BRASS if b else ICE)],
            54,
            t,
        )
        if c:
            with layer(s, 360, 675, 0.7), layer(s, -360, -480):
                lattice(s, 480, c, 0, pct(s, 0.31, 0.6) * 6)
        a = on(s, "remainder", 1.2)
        eq(
            s,
            873,
            [("3", Y), ("7", Y), ("11", C), ("19", C), ("23", C), ("…", ICE)],
            38,
            a,
        )
        txt(s, 937, "remainder 3 after division by 4", 31, ICE, a)
        q = on(s, "order", 0.95, -1.19)
        s.trace(
            [(215, 894), (291, 889), (507, 893)],
            on(s, "guaranteed", 1.03, -0.44),
            BRASS,
            3,
        )
        txt(s, 1035, "p divides each derivative of order ≥ p", 34, AQUA, q)
    elif k == "theta":
        q = on(s, "different", 2, -0.15)
        lattice(s, 490, 1, q, pct(s, 0.17, 0.61) * 6)
        a = on(s, "functions", 1, -0.24)
        b = on(s, "symmetry", 1.65, -0.52)
        c = on(s, "factors", 1.14, -0.23)
        s.arrow(360, 655, 360, 655 + 69 * a, Y, 3, a)
        eq(s, 803, [("grid", C), ("→", M), ("θ(z)", BRASS)], 53, a)
        for i in range(3):
            t = smooth(b * 3.35 - i)
            x = 190 + i * 170
            s.line(360, 832, *mix((360, 832), (x, 935), t), D, 3, t)
            txt(s, 984, ["θ″", "θ⁽⁴⁾", "θ⁽⁶⁾"][i], 40, BRASS, t, x)
        txt(
            s,
            1054,
            "Prime powers divide combinations",
            30,
            G,
            on(s, "combinations", 1.26, -0.12),
        )
        s.line(139, 1012, 139 + 442 * c, 1012, G, 2, c)
    else:
        a = on(s, "logarithms", 0.95, -0.34)
        b = on(s, "addition", 0.96, -0.6)
        eq(
            s,
            381,
            [("N", W), ("≥", M), ("3", Y), ("×", D), ("5", Y), ("×", D), ("7", Y)],
            53,
        )
        s.arrow(360, 421, 360, 421 + 84 * a, M, 3, a)
        eq(s, 585, [("log N", W), ("≥", M), ("log (3 × 5 × 7)", Y)], 43, a)
        parts = [log(i) for i in (3, 5, 7)]
        shift = on(s, "lower", 1.68, -0.88)
        x = 112
        for j, t in enumerate(parts):
            r = smooth(b * 4 - j)
            w = 496 * t / sum(parts)
            c = (C, BRASS, V)[j]
            s.box(x, 707, w * r - 2 if w * r > 2 else 0, 51, c, 4)
            txt(s, 677, "log " + str([3, 5, 7][j]), 28, c, r, x + w / 2)
            if j:
                txt(s, 677, "+", 24, M, r, x)
            x += w
        s.line(112, 805, 112 + 496 * shift, 805, W, 3)
        for x in (112, 608):
            s.line(x, 793, x, 817, W, 3, shift)
        txt(s, 887, "minimum   log 105", 35, W, shift)
        note(s, 1004, "a sum over primes", on(s, "sum", 0.7, -0.28), C)


def repeat_gain(s):
    title(s)
    if s.id == "obstacle":
        a = on(s, "twice", 1.2, -0.62)
        b = on(s, "repeat", 1.3, -1)
        grid(s, 98, 353, 524, 370)
        s.arrow(79, 602, 656, 602, M, 2)
        s.line(360, 328, 360, 736, M, 2)
        pts = [
            (360 + 230 * j / 100, 602 - 218 * ((1 - a) * j / 100 + a * (j / 100) ** 2))
            for j in range(-100, 101)
        ]
        with aperture(s, 87, 341, 550, 388):
            shine(s, pts, pct(s, 0.015, 0.36), C, 4)
        txt(
            s,
            289,
            "Stepanov’s idea   •   multiplicity",
            26,
            ICE,
            on(s, "stepanoff", 1.6, -0.61),
        )
        jewel(s, 360, 602, 9, BRASS)
        eq(
            s,
            823,
            [("x − a", ICE)] if a < 0.5 else [("(x − a)", Y), ("×", M), ("(x − a)", Y)],
            42,
        )
        txt(s, 665, "a", 28, BRASS, 1, 393)
        note(s, 922, "a double root", a * (1 - b))
        if b:
            for j in range(9):
                s.dot(116 + 61 * j, 922, 7, BRASS, a=smooth(9 * pct(s, 0.66, 0.93) - j))
            txt(s, 1021, "How can integers do this?", 34, W, b)
    else:
        a = on(s, "square", 0.7, -0.21)
        b = on(s, "double", 1, -0.32)
        q = on(s, "double", 1, -0.36, -1)
        eq(s, 344, [("105", Y), ("≤", M), ("N", W)], 55)
        eq(s, 471, [("105²", Y), ("≤", M), ("N²", W)], 55, a)
        for j, (c, name, w, t) in enumerate(
            [(Y, "log 105", 218, b), (C, "log N", 254, q)]
        ):
            y = 612 + 178 * j
            txt(s, y, name, 34, c, 1, 182, 236)
            s.box(106, y + 30, w, 44, c, 6)
            if t:
                s.box(110 + w, y + 30, w * t, 44, c, 6, a=t)
                txt(s, y, "× 2", 34, c, t, 503)
        txt(s, 1006, "Same ratio", 42, R, on(s, "nothing", 0.76, -0.41))


def mesh(s, x, y, r, a, c, skew=0):
    for j in range(5):
        t = j / 4

        def xy(u, v):
            return x + r * (u - v), y + r * (
                0.47 * (u + v - 1) - 0.59 * skew * sin(pi * u) * sin(pi * v)
            )

        for h in (True, False):
            pts = [xy(i / 16, t) if h else xy(t, i / 16) for i in range(17)]
            s.path(pts, c, 2.2, a * 0.78)
    jewel(s, *xy(0.5, 0.5), 5, c, a)


def lift(s):
    seesaw = s.id == "seesaw"
    title(s, sub="Schematic" if seesaw else None)
    if not seesaw:
        p = on(s, "chained", max(0.6, marker(s, "sum") - marker(s, "chained")), -0.43)
        for j in range(4):
            y = 343 + j * 200
            q = smooth(3.7 * p - j + 1)
            if j:
                t = smooth(3.7 * p - j + 0.67)
                s.arrow(252, y - 137, 252, y - 137 + 73 * t, Y, 3, t)
                txt(s, y - 87, "lift " + str(j), 24, Y, t, 388)
                txt(s, y + 8, "+ sum", 32, AQUA, smooth(3.7 * p - j + 0.21), 523)
            mesh(s, 252, y, 112, q, C, j * 0.30 + 0.21 * pct(s, 0.03, 0.28))
        txt(s, 1053, "3 lifts   →   3 contributions", 32, W, on(s, "contributes", 1.35))
        note(
            s,
            1054,
            "from a simpler model",
            on(s, "simpler", 0.65, -0.36) * (1 - on(s, "chained")),
            ICE,
        )
        txt(s, 359, "Alpöge", 31, W, on(s, "alpuh", 0.78) * (1 - on(s, "chained")), 501)
        txt(
            s,
            410,
            "+ Claude",
            31,
            Y,
            on(s, "claude", 0.94, -0.32) * (1 - on(s, "chained")),
            501,
        )
    else:
        a = on(s, "integrals", 1.33, -0.88)
        b = on(s, "seesaw", 1.2, -0.47)
        c = on(s, "finite", 1.25, -0.46)
        for j in range(3):
            x = 147 + j * 212
            mesh(s, x, 365, 82, 1, C, 0.45 + j * 0.62)
            if j:
                s.arrow(x - 123, 365, x - 88, 365, Y, 2.4, a, 9)
        eq(s, 510, [("integrals", C), ("over continuous spaces", ICE)], 35, a)
        for j in range(2):
            x = 166 + 388 * j
            s.arrow(x, 547, x, 547 + b * 114, Y, 2.8, b)
        txt(s, 616, "same up to scale", 26, Y, b)
        for j in range(4):
            for i in range(6):
                t = smooth(c * 10 - j - i * 0.78)
                x = 171 + i * 76
                y = 709 + j * 62
                s.box(x - 28, y - 21, 56, 48, V if (i + j) % 3 else C, 6, a=0.19 * t)
                txt(s, y + 13, "θ″" if (i + j) % 3 else "θ", 28, W, t, x)
        for x, e in [(112, 1), (608, -1)]:
            s.trace(
                [(x + 17 * e, 675), (x, 675), (x, 937), (x + 17 * e, 937)], c, ICE, 3
            )
        txt(s, 1011, "finite sums of derivatives", 33, AQUA, c)
        a = on(s, "prime", 1.36, -0.53)
        s.trace(
            [(131, 943), (131, 670), (590, 670), (590, 943), (131, 943)], a, BRASS, 3
        )


def volume(s):
    gram = s.id == "gram"
    title(s)
    p = pct(s, 0, 0.26) if gram else 0
    q = on(s, "volume", 1.18, -0.98) if gram else 0
    rot = 0.33 * p + 0.45 * q + 0.57 * pct(s, 0.31, 0.81) if gram else 0
    angle = (
        lerp(0.055, 1.25, p) if gram else lerp(1.25, 0.055, on(s, "almost", 2.4, -0.65))
    )

    def project(i, j, k):
        dx = 258 * i + 200 * cos(angle) * j
        dy = 200 * sin(angle) * j
        dz = 177 * k * q
        x = (dx - 160) * cos(rot) - (dy - 95) * sin(rot)
        y = (dx - 160) * sin(rot) + (dy - 95) * cos(rot)
        return 358 + x - 66 * (1 - p), 567 - y * (1 - 0.53 * q) - dz + q * 94

    base = [project(i, j, 0) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]
    top = [project(i, j, 1) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]
    t = 1 if gram else pct(s, 0.065, 0.44)
    if not gram:
        grid(s, 85, 357, 552, 408)
        a = on(s, "area", 0.92, -0.35, 0)
        s.line(*base[3], base[3][0], base[0][1], ICE, 2, a, True)
        s.path(base, C, 0, 0.2 * a, True)
        s.trace([base[1], base[2], base[3]], a, C, 2.5)
        txt(s, 884, "Area = base × height", 34, W, a)
        txt(s, 977, f"{sin(angle) * 100:.0f}% of maximum", 45, BRASS, a)
    else:
        s.path(base, C, 0, 0.14, True)
        s.path(base, C, 2, 1, True)
        for j in range(4):
            face = [base[j - 1], base[j], top[j], top[j - 1]]
            s.path(face, V if j % 2 else C, 0, 0.12 * q, True)
            s.line(*base[j], *top[j], ICE, 2, q)
        for j in range(1, 6):
            u = j / 6
            s.line(*project(0, u, 1), *project(1, u, 1), C, 1.3, 0.6 * q)
            s.line(*project(u, 0, 1), *project(u, 1, 1), C, 1.3, 0.6 * q)
        s.path(top, AQUA, 0, 0.23 * q, True)
        s.path(top, AQUA, 2.4, q, True)
        s.arrow(*base[0], *top[0], V, 5, q)
        eq(
            s,
            929,
            [("Gram determinant", W), ("=", M), ("volume²", AQUA)],
            43,
            on(s, "square", 1.15, -0.32),
        )
        b = on(s, "squeeze", 1.05, -0.27)
        for y, dy in ((255, 96), (870, -68)):
            s.arrow(360, y, 360, y + dy * b, BRASS, 4, b)
    for i, (v, c) in enumerate([(base[1], BRASS), (base[3], C)]):
        f = smooth(t * 2 - i)
        s.arrow(*base[0], *mix(base[0], v, f), c, 5, f)
    jewel(s, *base[0], 7, W)


def limit(s):
    upper = s.id == "upper"
    title(s, sub="Corrected log of squared volume   •   schematic")
    if upper:
        q = on(s, "independent", 4.13, -1.26)
        a = on(s, "lengths", 2.3, -0.26)
        b = on(s, "excess", max(0.6, marker(s, "down") - marker(s, "excess")), -0.11)
        for j in range(11):
            theta = 0.17 + j * 0.274
            p = smooth(q * 12 - j)
            x = 360 - 217 * cos(theta) * p
            y = 581 - 217 * sin(theta) * p
            s.arrow(360, 581, x, y, C if j % 2 else V, 3, p)
        arc(s, 360, 581, 217, 180, 180 * a, BRASS, 3)
        txt(s, 642, "independent directions", 30, W, q)
        txt(s, 707, "remove guaranteed factors", 28, Y, on(s, "removing", 1.16, -0.28))
        y = lerp(803, 916, b)
        shine(s, [(116, y), (604, y)], a, BRASS, 4)
        if a:
            for x in [158, 360, 562]:
                s.arrow(x, y + 12, x, y + 66, BRASS, 2.6, a)
        txt(s, y - 28, "ceiling", 33, BRASS, a, 360, 398, 2)
    else:
        a = on(s, "compare", 1, -0.13)
        b = on(s, "twists", 3.6, -1.37)
        c = on(s, "formula", 2.4, -1.36)
        d = on(s, "denominators", 2.83, -0.34)
        mesh(s, 360, 367, 95, 1, C, 1)
        for j, word in enumerate(["p", "q", "r"]):
            t = smooth(b * 3.45 - j)
            x = 166 + 194 * j
            s.line(360, 422, *mix((360, 422), (x, 528), a), D, 2.6, a)
            mesh(s, x, 578, 77, t, V, 1.7 - j * 0.6)
            txt(s, 671, "twist at " + word, 25, V, t, x, 161)
            s.line(x, 695, *mix((x, 695), (360, 752), c), ICE, 2, c)
        txt(s, 797, "product formula", 35, W, c)
        shine(s, [(97, 887), (623, 887)], 1, BRASS, 4)
        txt(s, 862, "ceiling", 27, BRASS, 1, 159, 166, 2)
        y = 1046 - 66 * d
        shine(s, [(97, y), (623, y)], d, AQUA, 4)
        for x in (154, 360, 566):
            s.arrow(x, y - 10, x, y - 58, AQUA, 2.6, d)
        txt(s, y + 48, "floor", 27, AQUA, d, 141, 120, 2)


def cancel(s):
    title(s, sub="Structure of the comparison   •   simplified")
    a = on(s, "baseline", 0.7, -0.61)
    b = on(s, "cancel", 0.9, -0.1)
    c = on(s, "left", 1.22, -0.51)
    f = on(s, "multiplied", 1, -0.43)
    for j, (col, name, tail) in enumerate(
        [(BRASS, "ceiling", "− gain + costs"), (AQUA, "floor", "− costs")]
    ):
        y = 393 + 267 * j
        txt(s, y, name, 30, col, 1, 166, 197, 2)
        txt(s, y + 98, "H", 68, W, 1 - 0.76 * b, 185)
        txt(s, y + 92, tail, 43, col, 1, 442, 340)
        arc(s, 185, y + 74, 54, 160, 360 * a, ICE, 1.6, a * (1 - b))
        s.line(135, y + 114, 135 + 102 * b, y + 114 - 91 * b, R, 5, b)
    txt(s, 890, "floor ≤ ceiling", 39, ICE, (1 - c))
    if c:
        eq(s, 911, [("gain", AQUA), ("≤", M), ("total allowance", W)], 43, c)
    txt(s, 1024, "gain = lifts × combined excess", 32, BRASS, f)


def chain(s):
    title(s)
    a = on(s, "credits", 0.77, -0.4)
    b = on(s, "claude", 1.1, -0.12)
    q = on(s, "square", 1.8, -0.46)
    txt(s, 323, "Alpöge’s account", 30, M, a)
    txt(s, 399, "Claude’s suggestion", 43, W, b)
    for j in range(8):
        t = smooth(q * 9 - j)
        x = 109 + 72 * j
        s.dot(x, 597, 17, D, 2)
        if j:
            s.line(x - 54, 597, x - 18, 597, D, 2)
        jewel(s, x, 597, 10, Y, t)
    for j in range(3):
        mesh(s, 166 + j * 195, 801, 85, 1, C, 0.7 + j * 0.7)
        if j:
            x = 166 + j * 195
            s.arrow(x - 104, 802, x - 76, 802, BRASS, 3, 1, 10)
    if q < 0.2:
        txt(s, 1017, "m = ?", 60, BRASS)
    else:
        eq(s, 1015, [("m", Y), ("about", M), ("√x", G)], 53, q)
    txt(s, 512, "m lifts", 30, Y)
    txt(s, 1070, "x is the cutoff", 25, ICE, q)


def budget(s):
    title(s, sub="Scale model   •   other factors omitted")
    q = on(s, "doubles", 1.08, -0.78)
    r = q
    a = on(s, "budget", 1.14, -0.13)
    n = 4 + round(q * 4)
    u = 4 + round(r * 4)
    txt(s, 341, "gain grows like m", 31, BRASS)
    for j in range(8):
        x = 185 + 50 * j
        s.dot(x, 413, 19, BRASS if j < n else D, 2)
        if j < n:
            s.dot(x, 413, 12, BRASS)
    txt(s, 492, f"m = {n}", 35, W)
    txt(s, 576, "cost grows like m²", 31, C)
    txt(s, 780, "×4", 36, Y, on(s, "factor", 0.54, -0.15) * (1 - on(s, "model")), 591)
    for j in range(8):
        for i in range(8):
            x = 220 + i * 40
            y = 637 + j * 40
            active = i < u and j < u
            s.box(
                x - 16,
                y - 16,
                32,
                32,
                C if active else GRID,
                5,
                a=0.86 if active else 0.66,
            )
    s.box(193, 610, 334, 334, None, 12, BRASS, 3, a)
    txt(s, 1008, f"{u} × {u} = {u * u}", 43, C)
    note(s, 1065, "budget of 64", a)
    s.trace(
        [(189, 610), (189, 944), (528, 944), (528, 610), (189, 610)],
        on(s, "eight", 1.82, -0.31),
        BRASS,
        4,
    )


def divide(s):
    title(s, sub="R(x) = filtered sum minus its expected trend")
    a = on(s, "divide", 1.4, -0.41)
    b = on(s, "classical", 2.53, -0.23)
    c = on(s, "larger", 2.06, -0.72)
    d = on(s, "scaled", 1.46, -0.41)
    e = on(s, "half", 1, -0.52)
    f = on(s, "positive", 1.06, -0.64)
    eq(s, 359, [("m", BRASS), ("about", M), ("√x", G)], 45)
    s.arrow(360, 396, 360, 396 + 58 * a, ICE, 3, a)
    eq(s, 527, [("R(x)", W), ("≤", M), ("A / m", BRASS), ("+", M), ("tail", V)], 51, a)
    txt(s, 592, "A grows slowly", 27, BRASS, a, 235, 250)
    if b:
        s.line(135, 711, 574, 711, D, 3, b)
        s.dot(156, 711, 7, Y, a=b)
        txt(s, 756, "x", 25, BRASS, b, 156)
        x = lerp(238, 563, c)
        jewel(s, x, 711, 7, V, b)
        txt(s, 757, "x₁", 28, V, b, x)
        txt(s, 668, "tail becomes negligible", 29, V, c)
    txt(s, 850, "For every ε > 0, eventually", 29, ICE, on(s, "large", 1.68, -0.26))
    if d:
        txt(s, 962, "x R(x)", 54, AQUA, d, 216, 214)
        txt(s, 960, "≤", 48, W, on(s, "bounded", 0.98, -0.32), 350)
        txt(s, 960, "x", 52, Y, on(s, "raised", 0.86, -0.56), 418)
        txt(s, 921, "½", 34, Y, e, 459)
        txt(s, 921, "+ ε", 33, Y, f, 514)
    note(s, 1056, "as close to ½ as we want", f, G)


def competing(s):
    k = s.id
    title(s, sub="Hypothetical zeros   •   schematic")
    end = k == "exclude"
    y0, y1 = 360, 831
    strip(s, y0, y1)
    a = on(s, "right", 0.76, -0.21) if end else 0
    b = on(s, "left", 0.78, -0.21) if end else 0
    f = on(s, "only", 0.97, -0.16) if end else 0
    for x, r in [(272, b), (448, a)]:
        s.dot(x, 589, 13, R, 4, 1 - r)
        txt(s, 551, "0.3" if x < 360 else "0.7", 26, R, 1 - r, x)
        if r:
            s.line(x - 21, 568, x + 21, 610, R, 4, r * (1 - f))
            s.line(x + 21, 568, x - 21, 610, R, 4, r * (1 - f))
    if not end:
        density = k == "density"
        box = 1 if density else on(s, "filtering", 1)
        s.box(394, 419, 184, 330, V, 8, a=0.07 * box)
        s.box(394, 419, 184, 330, None, 8, V, 2.5, box, True)
        q = on(s, "choose", 1.61, -0.52) if density else 0
        z = 1 if density else on(s, "other", 1.73, -0.22)
        if density:
            for j in range(10):
                x = 144 + j * 48
                t = smooth(pct(s, 0.04, 0.66) * 11 - j)
                s.dot(x, 321, 14, V if j < 2 else G, 2, t)
                if 0 < t < 1:
                    s.dot(x, 321, 13 + 10 * t, W, 3, 1 - t)
                if j < 2:
                    s.dot(x, 321, 6, R, a=t)
                if j == 7:
                    s.dot(x, 321, 19, G, 2.2, q)
        h = 1 - q
        for i, (x, y) in enumerate([(448, 589), (343, 461), (298, 701), (377, 792)]):
            if not density:
                x, y = mix((353, 412 + i * 106), (x, y), z)
            else:
                x, y = mix(
                    (x, y), [(352, 619), (339, 490), (320, 731), (380, 761)][i], q
                )
            s.dot(x, y, 20 if i == 0 else 8, V, 2.5, z)
        if not density:
            txt(s, 1013, "opposite contributions", 33, V, on(s, "cancel", 0.7, -0.32))
            s.line(472, 589, 543, 589, V, 2, on(s, "cancel"))
        else:
            txt(s, 1019, "possible cancellation", 32, V, h)
            txt(s, 1019, "clear of competing zeros", 32, G, q)
    else:
        t = on(s, "swing", 2.6, -1.91)
        z = on(s, "contradiction", 0.75, -0.2)
        plot = on(s, "choose", 0.73, -0.38) * (1 - on(s, "right", 0.61, -0.11))
        if plot:
            s.box(80, 634, 560, 316, BG, 0, a=plot)
            s.arrow(115, 832, 609, 832, ICE, 2, plot)
            txt(s, 931, "scaled excess as x grows", 25, ICE, plot)
            pts = [
                (119 + 4.3 * j, 832 - 13 * exp(0.021 * j) * sin(0.137 * j))
                for j in range(110)
            ]
            s.line(103, 754, 601, 754, BRASS, 2, plot, True)
            txt(s, 726, "limit", 25, BRASS, plot, 177)
            shine(s, pts, t, R, 3.4, plot)
        txt(s, 1010, "0.7 > 0.5 + 0.1", 37, R, on(s, "six", 1, -0.65) * (1 - f))
        txt(s, 317, "bound exceeded", 30, BRASS, z * (1 - f))
        if f:
            shine(s, [(360, 831), (360, 360)], f, AQUA, 4)
            for j in range(6):
                jewel(s, 360, 776 - 69 * j, 7, Y, smooth(8 * f - j))
            txt(s, 1022, "Re(s) = ½", 52, G, f)


def proof(s):
    title(s)
    if s.id == "lean":
        txt(s, 279, "20 November 2026", 31, M)
        a = on(s, "released", 1.1, -0.6)
        b = on(s, "lean", 0.89, -0.23)
        c = on(s, "kernel", 3.15, -0.08)
        eq(s, 389, [("17,374,215", BRASS), ("lines", ICE)], 49, a)
        txt(s, 448, "original Lean source, including blanks", 24, M, b)
        nodes = [
            (147, 556),
            (284, 556),
            (424, 556),
            (568, 556),
            (216, 703),
            (494, 703),
            (360, 839),
        ]
        edges = [(0, 4), (1, 4), (2, 5), (3, 5), (4, 6), (5, 6)]
        for i, j in edges:
            s.line(*nodes[i], *nodes[j], D, 2, b)
            t = smooth(c * 3 - (1 if j == 6 else 0.32))
            if t:
                shine(s, [nodes[i], nodes[j]], t, AQUA, 3)
        for j, (x, y) in enumerate(nodes):
            t = smooth(c * 3 - (0 if j < 4 else 1 if j < 6 else 2))
            s.dot(x, y, 23, BG, a=b)
            s.dot(x, y, 23, AQUA if t else ICE, 2.5, b)
            s.trace([(x - 10, y), (x - 3, y + 8), (x + 12, y - 9)], t, AQUA, 3.5)
        txt(s, 935, "Lean kernel", 39, G, on(s, "kernel"))
        txt(s, 1008, "logical dependencies   •   schematic", 25, M, b)
    elif s.id == "checks":
        a = on(s, "matched", 2, -0.19)
        b = on(s, "statement", 1.83, -0.29)
        c = on(s, "standard", 0.96, -0.43)
        d = on(s, "independent", 1.82, -0.31)
        txt(s, 326, "proved conclusion", 30, M)
        txt(s, 402, "RiemannHypothesis", 39, BRASS)
        txt(s, 497, "=", 62, G, b)
        txt(s, 589, "RiemannHypothesis", 39, AQUA, a)
        txt(s, 645, "Mathlib statement", 30, M, a)
        txt(s, 760, "3 standard axioms", 37, W, c)
        for j, k in enumerate(("Lean", "nanoda", "con-leche")):
            x = 154 + 206 * j
            t = smooth(d * 3.45 - j)
            s.line(360, 800, *mix((360, 800), (x, 884), t), D, 2, t)
            s.dot(x, 918, 30, AQUA, 2.8, t)
            s.trace([(x - 14, 919), (x - 4, 929), (x + 15, 906)], t, G, 4)
            txt(s, 1008, k, 27, W, t, x, 184)
    else:
        txt(s, 265, "As of 14 December 2026", 30, M)
        nodes = [
            (
                "21 NOV",
                "Lean FRO + Mathlib",
                "Statement and proof certified",
                G,
                "certified",
            ),
            (
                "04 DEC",
                "Clay Mathematics Institute",
                "Prize evaluation is separate",
                Y,
                "december",
            ),
            (
                "11 DEC",
                "Rubinstein’s study guide",
                "Human exposition in progress",
                C,
                "understanding",
            ),
        ]
        for j, (date, label, body, col, key) in enumerate(nodes):
            x, y = 115, 383 + 220 * j
            a = on(s, key, 1.36, -0.77)
            if j:
                s.line(x, y - 195, x, y - 195 + 165 * a, D, 3)
            s.dot(x, y, 21, col, 2, a)
            jewel(s, x, y, 7, col, a)
            txt(s, y + 8, date, 27, col, a, 219)
            s.txt(162, y + 67, label, 33, W, 1, 476, a, 0)
            s.txt(162, y + 115, body, 26, ICE, 0, 493, a, 0)
        txt(s, 1055, "Prize still pending", 34, Y, on(s, "award", 0.85, -0.49))


def reach(s):
    title(s)
    a = on(s, "family", 1.45, -0.5)
    b = on(s, "control", 2, -0.14)
    c = on(s, "progressions", 2.3, -1.37)
    q = on(s, "remainder", 1.15, -0.36)
    eq(s, 328, [("ζ(s)", Y), ("→", M), ("Dirichlet L-functions", C)], 42, a)
    txt(s, 411, "GRH for Dirichlet characters", 28, ICE, on(s, "dirishlay", 1.4, -0.31))
    for j in range(10):
        x = 103 + 57 * j
        y = 705
        n = PRIMES[j + 1]
        row = n % 4 == 1
        i = sum(t % 4 == n % 4 for t in PRIMES[1 : j + 1])
        t = smooth(c * 1.24 - 0.022 * j)
        x, y = mix(
            (x, y), (198 + 108 * i if row else 120 + 96 * i, 627 if row else 892), t
        )
        token(
            s,
            x,
            y,
            n,
            BRASS if row else C,
            23 + 10 * t,
            smooth(b * 11 - j) * (1 if row else 1 - 0.64 * q),
        )
    txt(s, 541, "remainder 1", 28, BRASS, c)
    txt(s, 804, "remainder 3", 28, C, c)
    txt(s, 1038, "Divide each odd prime by 4", 33, W, q)


# Direct the small transitions between a whole construction and its working detail.
# The two views of a repeated experiment share the same framing at the cut.
FOCUS = {
    "series": ("squares", 422, 0.082),
    "recipe": ("twelve", 750, 0.086),
    "plane": ("vertical", 602, 0.064),
    "critical": ("half", 726, 0.072),
    "mirror": ("trillions", 726, -0.072),
    "wave": ("wave", 790, 0.075),
    "ceiling": ("upward", 544, 0.078),
    "filter": ("cutoff", 795, 0.08),
    "model": ("ninth", 817, 0.086),
    "factors": ("three", 448, 0.07),
    "theta": ("derivatives", 775, 0.079),
    "logsum": ("lower", 698, 0.081),
    "obstacle": ("twice", 584, 0.072),
    "power": ("double", 680, 0.079),
    "seesaw": ("derivatives", 782, 0.075),
    "upper": ("lengths", 515, 0.066),
    "lower": ("formula", 690, 0.079),
    "cancel": ("cancel", 586, 0.091),
    "claude": ("square", 751, 0.084),
    "budget": ("four", 788, 0.084),
    "divide": ("scaled", 796, 0.082),
    "density": ("rare", 508, 0.075),
    "lean": ("kernel", 707, 0.074),
    "checks": ("standard", 673, 0.082),
    "status": ("understanding", 754, 0.064),
    "reach": ("one", 689, 0.069),
    "return": ("root", 756, 0.058),
    "close": ("fit", 745, 0.089),
}


def shot(s):
    if s.id not in FOCUS:
        return paint_scene(s)
    word, y, amount = FOCUS[s.id]
    p = on(s, word, 2.14, -1.05, -1)
    zoom = 1 + amount * p if amount > 0 else 1 - amount * (1 - p)
    if s.id == "close":
        zoom = lerp(zoom, 1, pct(s, 0.45, 0.81))
    with layer(s, 360, y, zoom), layer(s, -360, -y):
        paint_scene(s)


def paint_scene(s):
    k = s.id
    if k in ("hook", "challenge", "product", "reveal", "close"):
        puzzle(s)
    elif k == "prime":
        prime(s)
    elif k in ("stairs", "return"):
        stairs(s)
    elif k in ("series", "recipe"):
        series(s)
    elif k in ("plane", "extend", "orbit"):
        plane(s)
    elif k in ("critical", "mirror"):
        critical(s)
    elif k in ("weigh", "wave", "growth", "ceiling"):
        weighted(s)
    elif k == "filter":
        sieve(s)
    elif k in ("inert", "model", "factors", "theta", "logsum"):
        arithmetic(s)
    elif k in ("obstacle", "power"):
        repeat_gain(s)
    elif k in ("lift", "seesaw"):
        lift(s)
    elif k in ("volume", "gram"):
        volume(s)
    elif k in ("upper", "lower"):
        limit(s)
    elif k == "cancel":
        cancel(s)
    elif k == "claude":
        chain(s)
    elif k == "budget":
        budget(s)
    elif k == "divide":
        divide(s)
    elif k in ("twist", "density", "exclude"):
        competing(s)
    elif k in ("lean", "checks", "status"):
        proof(s)
    elif k == "reach":
        reach(s)
    else:
        raise ValueError("Unexpected beat")


def draw(s):
    # Hold the previous picture and let the new one open out from its main axis.
    # Keep same-view replays and the two dot transformations uninterrupted.
    span = (
        0.66
        if s.id in ("plane", "filter", "model", "lift", "volume", "lean", "close")
        else 0.38
    )
    t = s.t - s.at(s.id, "start")
    if (
        not s.index
        or t >= span
        or s.id
        in ("challenge", "product", "reveal", "mirror", "ceiling", "density", "gram")
    ):
        shot(s)
        return
    old = copy(s)
    old.index -= 1
    old.beat = s.plan["beats"][old.index]
    old.id = old.beat["id"]
    old.t = old.tl[old.index]["end"]
    old.audit = False
    shot(old)
    amount = smooth(t / span)
    # For chapter changes, the vertical critical line acts as the cut.
    w = 365 * amount
    with aperture(s, 360 - w, 0, 2 * w, 1280):
        s.box(0, 0, 720, 1280, BG, 0)
        shot(s)
    if span > 0.5:
        for x in (360 - w, 360 + w):
            s.line(x, 100, x, 1093, AQUA, 2, sin(pi * amount) * 0.63)
