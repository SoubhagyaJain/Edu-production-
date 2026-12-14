"""Domain-specific instruments. Each uses one mathematical state for picture and labels."""

from math import cos, pi, sin, sqrt

from .art import BG, C, D, G, M, P, R, V, W, Y, clamp, lerp, mix, motion_path, smooth


def riemann(s):
    from .riemann import draw

    draw(s)


def shutter(s):
    from .shutter import draw

    draw(s)


def geometry(s):
    s.heading(Y)
    i = s.index
    # Each tile has ordered legs 3 and 4, related by a rigid quarter turn.
    q = s.p("move", 2.55) - s.p("back", 2.35)
    z = s.since("legs", 0, 1) - s.since("edge", 0, 0.9)
    s.c.save()
    s.camera(360 - z * 28, 620 - 35 * z, 1 + 0.09 * z)

    def point(x, y):
        return (360 + (x - 3.5) * 69, 573 + (y - 3.5) * 69)

    diamond = [point(*a) for a in [(3, 0), (7, 3), (4, 7), (0, 4), (3, 0)]]
    s.box(*point(0, 0), 483, 483, P, 2, M, 3)
    if q == 0:
        s.path(diamond, Y, 0, 0.135, True)
    elif q == 1:
        for x, y, n, c in [(0, 0, 3, Y), (3, 3, 4, G)]:
            s.box(*point(x, y), 69 * n, 69 * n, c, 0, a=0.16)
            for j in range(1, n):
                p = s.p("count", 1.4, what="nine" if n == 3 else "sixteen")
                s.line(*point(x + j, y), *point(x + j, y + n * p), c, 2, 0.65)
                s.line(*point(x, y + j), *point(x + n * p, y + j), c, 2, 0.65)
    configs = [
        ((0, 0), (3, 3), 0, -1),
        ((7, 0), (7, 0), 1, 1),
        ((7, 7), (3, 7), 2, 2),
        ((0, 7), (0, 3), 3, 4),
    ]
    for j, (old, new, r, turn) in enumerate(configs):
        angle = lerp(r, turn, q) * pi / 2

        def center(coord, angle):
            x, y = point(*coord)
            return x + 69 * cos(angle) - 92 * sin(angle), y + 69 * sin(
                angle
            ) + 92 * cos(angle)

        cx, cy = mix(center(old, r * pi / 2), center(new, turn * pi / 2), q)
        x = cx - 69 * cos(angle) + 92 * sin(angle)
        y = cy - 69 * sin(angle) - 92 * cos(angle)

        def rotate(u, v, angle=angle):
            return u * cos(angle) - v * sin(angle), u * sin(angle) + v * cos(angle)

        triangle = [
            (x, y),
            (x + rotate(207, 0)[0], y + rotate(207, 0)[1]),
            (x + rotate(0, 276)[0], y + rotate(0, 276)[1]),
        ]
        # Keep every vertex inside the frame throughout each rigid turn.
        xs, ys = zip(*triangle)
        x += max(0, point(0, 0)[0] - min(xs)) + min(0, point(7, 7)[0] - max(xs))
        y += max(0, point(0, 0)[1] - min(ys)) + min(0, point(7, 7)[1] - max(ys))

        def local(u, v, x=x, y=y, rotate=rotate):
            dx, dy = rotate(u, v)
            return x + dx, y + dy

        triangle = [(x, y), local(207, 0), local(0, 276)]
        highlight = (
            clamp(1 - abs(s.prog() * 4 - j - 0.4)) if i in (1, 6) else z * (j == 0)
        )
        s.path(triangle, BG, 0, 1, True)
        s.path(triangle, C, 0, 0.25 + 0.4 * highlight, True)
        s.path(triangle, C, 3, 1, True)
        s.path(
            [local(19, 0), local(19, 19), local(0, 19)],
            Y if j == 0 and i == 13 else W,
            3,
        )
        if i == 13 and j == 0:
            s.dot(x + 13, y + 13, 23 + s.pulse("insight") * 9, Y, 3)
        if i == 1:
            s.txt(
                *local(63, 86), str(j + 1), 32, W, 1, a=s.since("tiles", j * 0.78, 0.32)
            )
    if q == 0:
        s.trace(diamond, s.since("hook", 0, 1.4), Y, 5)
        if i in (0, 3, 4, 5):
            for j, xy in enumerate(diamond[:4]):
                s.dot(*xy, 7 + 4 * smooth(s.prog() * 4 - j), Y)
                if i in (4, 5):
                    a = mix(xy, diamond[(j - 1) % 4], 0.068)
                    b = mix(xy, diamond[j + 1], 0.068)
                    s.path(
                        [a, (a[0] + b[0] - xy[0], a[1] + b[1] - xy[1]), b],
                        W,
                        3,
                        s.p("angles") if j == 0 else s.since("corner", j * 0.7),
                    )
        if i in (2, 13):
            s.txt(224, 312, "3", 36, Y, 1, a=s.p("legs", 0.5, what="three"))
            s.txt(87, 488, "4", 36, Y, 1, a=s.p("legs", 0.5))
        if i >= 9:
            for j in range(1, 5):
                x, y = mix(diamond[0], diamond[1], j / 5)
                s.line(x - 6, y + 8, x + 6, y - 8, W, 3, s.since("root", 0.3 * j))
            s.txt(548, 419, "5", 40, Y, 1, a=s.since("root"))
        s.txt(360, 596, "25" if i >= 9 else "90°" if i in (4, 5) else "?", 64, Y, 1)
    elif q == 1:
        for x, y, key, c, word in [
            (1.5, 1.5, "9", Y, "nine"),
            (5, 5, "16", G, "sixteen"),
        ]:
            a = s.p("count", 0.45, what=word)
            u, v = point(x, y)
            if a:
                s.box(u - 45, v - 37, 90, 74, BG, 18, a=a)
            s.txt(u, v + 18, key, 52, c, 1, a=a)
    if q == 0 and i in (3, 4, 5, 11, 12, 13):
        # Trace the actual boundary behind each spoken area or edge.
        progress = s.prog()
        if i == 12:
            pts = [point(3, 0), point(0, 0), point(0, 4)]
            if progress > 0.53:
                pts = diamond
            f = progress / 0.53 if progress <= 0.53 else (progress - 0.53) / 0.47
        elif i == 13:
            pts = [point(3, 0), point(0, 0), point(0, 4)]
            f = progress
        else:
            pts = diamond
            f = progress
        s.trace(pts, f, Y if i != 12 or progress > 0.53 else C, 7)
        s.dot(*motion_path(pts, f), 12, W)
        if i == 4:
            for start, end, col in [(0, 0.6435, G), (2.2143, pi, C)]:
                s.trace(
                    [
                        (
                            diamond[0][0] + 57 * cos(lerp(start, end, j / 32)),
                            diamond[0][1] + 57 * sin(lerp(start, end, j / 32)),
                        )
                        for j in range(33)
                    ],
                    smooth(progress * 2),
                    col,
                    8,
                )
    if i == 9:
        # Scan exactly the 9 and 16 unit squares once; the tile outlines never drift.
        for j in range(25):
            a = smooth(s.prog() * 29 - j)
            n, o, k = (3, 0, j) if j < 9 else (4, 3, j - 9)
            x, y = point(o + k % n, o + k // n)
            s.box(x + 4, y + 4, 61, 61, Y if j < 9 else G, 5, a=0.30 * a)
    s.c.restore()
    if i <= 3:
        s.equation([("3²", C), ("+", M), ("4²", C), ("=", M), ("?", Y)])
    elif i in (4, 5):
        s.equation([("180°", W), ("−", M), ("90°", C), ("=", M), ("90°", Y)])
    elif i < 8:
        s.txt(360, 968, "Same frame  ·  Same four tiles", 33, W, 1)
    elif i <= 10:
        s.equation(
            [
                ("9", Y),
                ("+", M),
                ("16", G),
                ("=", M),
                ("25" if s.p("sum") == 1 else "?", W),
            ]
        )
    else:
        s.equation([("3²", C), ("+", M), ("4²", C), ("=", M), ("5²", Y)])


def descent(s):
    s.heading(C)
    i = s.index

    def xy(x, loss=None):
        return 360 + 45 * x, 788 - 12 * (loss if loss is not None else x * x)

    # Motion on a curve is explanatory interpolation, never a second loss function.
    x = (
        4
        - 2 * s.p("step", 1.7)
        - s.p("repeat", 1.65)
        - 0.5 * s.p("half", 1.4)
        + 3.5 * s.since("question", 0, 1.1)
        - 10 * s.p("jump", 2.55)
        + 10 * s.since("insight", 0.3, 1.1)
        - 2 * s.p("insight", 1.45, 1.1)
    )
    s.txt(86, 305, "LOSS", 23, M, 1)
    for n in (0, 4, 16, 25, 36):
        y = xy(0, n)[1]
        s.line(87, y, 646, y, D, 2, 0.74, n != 0)
        s.txt(59, y + 8, str(n), 23, W if n in (16, 36) else M, 0)
    s.arrow(86, 788, 660, 788, M, 2)
    s.line(360, 786, 360, 312, D, 2)
    for n in (-6, -4, -2, 0, 2, 4, 6):
        u, v = xy(n, 0)
        s.line(u, v - 6, u, v + 7, M, 2)
        s.txt(u, 827, str(n).replace("-", "−"), 24, C if n == 0 else M, 1)
    s.txt(608, 871, "Guess", 26, M)
    right = [xy(j / 16) for j in range(101)]
    left = [xy(-j / 16) for j in range(101)]
    s.trace(right, 0.65 + 0.35 * s.since("hook", 0, 1), C, 5)
    s.trace(left, s.since("bowl", 0, 1.55), C, 5)
    if i >= 3:
        s.dot(360, 788, 8, G)
    if i == 1:
        s.ring(360, 788, 13, "target", G)
    if i in (4, 5, 6, 8, 9, 10, 11, 13):
        p = s.since("slope", 0.1, 0.8)
        slope = 2 * x
        u = min(1.55, 6.72 - abs(x)) * p
        s.line(*xy(x - u, x * x - slope * u), *xy(x + u, x * x + slope * u), Y, 4)
    if i >= 6:
        ghosts = [4] + ([2] if i >= 8 else []) + ([1] if i >= 9 else [])
        for v in ghosts if i < 10 else [4]:
            s.dot(*xy(v), 10, M, 2, 0.88)
    u, v = xy(x)
    c = R if x < 0 else Y
    s.line(u, 788, u, v, c, 2, 0.82, True)
    if i >= 2:
        s.line(u, v, lerp(u, 88, s.p("loss", 1.2)), v, c, 2, 0.87, True)
    s.dot(u, v, 25, c, 0, 0.18)
    s.dot(u, v, 13, c)
    s.dot(u, v, 6, BG)
    s.ring(u, v, 15, s.id, c)
    label = f"{x:.2f}".rstrip("0").rstrip(".").replace("-", "−")
    lx = lerp(u + 92, u - 92, smooth((x + 1.5) / 3))
    s.box(lx - 73, v - 74, 146, 42, BG, 11, a=0.9)
    s.txt(lx, v - 44, "w = " + label, 30, c, 1)
    if i in (5, 6, 8, 9, 11, 13):
        begin, end = {
            5: (4, 2),
            6: (4, 2),
            8: (2, 1),
            9: (1, 0.5),
            11: (4, -6),
            13: (4, 2),
        }[i]
        p = s.since(s.id, 0, 0.65)
        s.arrow(
            *xy(begin, -6.6), *xy(lerp(begin, end, p), -6.6), R if i == 11 else Y, 3
        )
    formula = [
        "Which step wins?",
        "Target = 0",
        "4 × 4 = 16",
        "Loss = w²",
        "Slope = 2 × 4 = 8",
        "0.25 × 8 = 2",
        "4 − 2 = 2",
        "2 × 2 = 4",
        "2 − 0.25 × 4 = 1",
        "1 − 0.25 × 2 = 0.5",
        "0.25 × 5 = 1.25",
        "4 − 1.25 × 8 = −6",
        "(−6)² = 36",
        "4 − 0.25 × 8 = 2",
    ][i]
    reveal = s.p(s.id, 0.42, 0.12)
    if i in (2, 4, 6, 7, 8, 9, 10, 11, 12, 13) and reveal < 0.5:
        formula = formula.split("=")[0] + "= ?"
    s.txt(360, 974, formula, 44, W, 1, a=s.since(s.id, 0, 0.45) if i else 1)
    if i >= 6:
        s.txt(
            360,
            1043,
            f"Loss  {x * x:.2f}".rstrip("0").rstrip("."),
            31,
            G if x * x < 16 else c,
            1,
        )


def retry(s):
    i = s.index
    s.heading(Y if i < 7 else G)
    t = s.t

    def arrived(k):
        return t >= s.at(k)

    tagged = i >= 7
    booked = i == 0 or (arrived("save") and i < 7) or arrived("atomic")
    duplicate = (i == 0 and arrived("hook")) or (
        6 == i and t >= s.at("double", "reserves")
    )
    confirmed = arrived("return")
    # The phone and booking ledger keep their coordinates even during replay.
    s.box(61, 323, 178, 319, P, 24, M, 3)
    s.box(119, 335, 62, 8, D, 4)
    s.txt(150, 392, "CINEMA", 23, M, 1)
    s.box(75, 414, 150, 112, BG, 12)
    s.path([(85, 465), (115, 442), (158, 485), (182, 459), (215, 491)], D, 4)
    s.dot(177, 440, 10, Y)
    if i in (3, 4, 5, 6, 9, 10):
        s.txt(150, 574, "Waiting", 26, Y, 1)
        p = clamp((t - s.at("drop" if i < 7 else "lost")) / 4)
        s.line(96, 599, 204, 599, D, 6)
        s.line(96, 599, 96 + 108 * p, 599, Y, 6)
    else:
        s.box(82, 547, 136, 53, G if confirmed else C, 12)
        s.txt(150, 582, "Seat A1" if confirmed else "Book 1", 26, "#101520", 1)
        if i in (0, 1, 7):
            s.ring(150, 573, 51, s.id)
    s.txt(150, 693, "Your phone", 29, W, 1)
    s.box(462, 343, 201, 279, P, 19, D)
    s.txt(562, 389, "SERVER", 24, M, 1)
    for j in range(3):
        y = 415 + 58 * j
        s.box(481, y, 163, 46, BG, 9, D)
        for f in range(4):
            s.line(502 + f * 9, y + 14, 502 + f * 9, y + 32, D, 3)
        s.dot(620, y + 23, 6, G if booked and j < 1 + duplicate else M)
    s.txt(562, 693, "Bookings", 29, W, 1)
    s.arrow(244, 430, 455, 430, D, 3)
    s.arrow(455, 538, 244, 538, D, 3)

    def packet(x, y, txt, c):
        s.box(x - 56, y - 25, 112, 50, c, 12)
        s.txt(x, y + 9, txt, 26, "#111521", 1, 99)

    if i in (1, 5, 8, 10):
        p = s.p(s.id, 2.4) if i != 10 else smooth((t - s.at("match")) / 1.7)
        if 0.001 < p < 0.999:
            packet(
                lerp(241, 462, p), 430, "K7" if tagged else "+ 1", G if tagged else C
            )
        if p >= 0.999:
            s.dot(459, 430, 10, G if tagged else C, 3)
    if i in (2, 3, 4, 8, 9):
        b = "lost" if tagged else "drop"
        p = smooth((t - s.at(b) + 1.55) / 1.55)
        if 0.01 < p < 1:
            packet(lerp(462, 346, p), 538, "A1", Y)
        if p == 1:
            r = 18 + 9 * s.pulse(b)
            s.line(348 - r, 538 - r, 348 + r, 538 + r, R, 6)
            s.line(348 + r, 538 - r, 348 - r, 538 + r, R, 6)
            s.txt(348, 600, "Lost", 27, R, 1)
    if i == 11:
        p = s.p("return", 1.25)
        if p < 1:
            packet(lerp(465, 233, p), 538, "A1", G)
        s.ring(150, 573, 62, "return", G)
    if tagged:
        s.box(83, 736, 132, 54, P, 12, G, 2, a=s.p("key"))
        s.txt(149, 773, "K7", 31, G, 1, a=s.p("key"))
        if booked:
            s.box(377, 734, 276, 57, P, 12, G, 2)
            s.txt(515, 772, "K7   →   Seat A1", 29, G, 1)
            s.line(562, 707, 562, 733, G, 2)
            s.ring(438, 759, 28, "atomic", G)
            if i == 10:
                s.box(
                    373, 730, 284, 65, None, 16, Y, 3, s.since("match", 1.65, 0.4), True
                )
    else:
        s.txt(
            360,
            777,
            "1 tap    /    " + str(int(booked) + int(duplicate)) + " booked",
            34,
            R if duplicate else W,
            1,
        )
    for j in range(4):
        x = 144 + 144 * j
        filled = (booked and j == 0) or (duplicate and j == 1)
        c = (R if duplicate and j else G) if filled else D
        s.box(x - 43, 857, 86, 78, c, 20)
        for side in [-1, 1]:
            s.box(x + side * 43 - 9, 894, 18, 56, BG, 8, c, 4)
            s.line(x + side * 31, 949, x + side * 31, 964, c, 6)
        s.box(x - 36, 918, 72, 29, BG, 9, c, 4)
        s.txt(x, 901, "A" + str(j + 1), 25, "#111521" if filled else W, 1)
        if j == 0:
            for k in ["save", "atomic", "return"]:
                s.ring(x, 911, 64, k, G)
        if j == 1:
            s.ring(x, 911, 62, "double", R)
    if i >= 12:
        s.txt(
            360,
            1036,
            "Retry   K7      /      New   K8"
            if i == 13 and arrived("insight")
            else "2 requests   /   1 seat",
            32,
            G,
            1,
        )


def pendulum(s):
    s.heading(Y)
    i = s.index
    t = s.t
    period = 2 * pi / sqrt(9.81)
    start = s.at("go")
    stop = start + period * int((s.at("length", "start") - start) / period)
    race = s.at("race")
    short = 1 - 0.75 * s.p("length", 2.1)
    clock = min(max(t - start, 0), stop - start) if t < race else min(t - race, period)
    s.box(68, 310, 584, 16, D, 8)
    for j, (x, c, L) in enumerate([(211, C, short), (508, Y, 1)]):
        T = period * sqrt(L)
        length = 338 * L

        def pos(angle, x=x, length=length):
            return x + length * sin(angle), 333 + length * cos(angle)

        amp = pi / 15
        angle = amp * cos(clock * 2 * pi / T)
        u, v = pos(angle)
        s.line(x, 336, x, 714, D, 2, 0.8, True)
        s.path([pos(amp * (a - 50) / 50) for a in range(101)], c, 3, 0.5)
        s.line(x, 333, u, v, M, 3)
        s.dot(x, 333, 10, M)
        s.dot(x, 333, 4, BG)
        s.orb(u, v, 25, c)
        s.txt(x, 290, "100 g" if j == 0 else "200 g", 31, c, 1)
        if i not in (4, 5):
            s.txt(x, 767, f"{L:.2f} m", 28, c, 1)
        if i in (4, 5):
            a = s.p("why")
            s.arrow(u, v + 28, u, v + 28 + (28 + 28 * j) * a, c, 4, a)
        if i >= 8:
            count = int(clock / T + 1e-6)
            s.txt(
                x, 828, str(count) + " returns" if count != 1 else "1 return", 27, W, 1
            )
            if clock > 0 and (clock % T) < 0.24 and clock < period:
                s.dot(u, v, 28 + 80 * (clock % T), c, 3, 1 - (clock % T) / 0.24)
        if i in (2, 3) or i >= 8:
            # Vertical offsets separate traces while preserving a common time axis.
            baseline = 893 + 82 * j
            s.line(85, baseline, 635, baseline, D, 2)
            s.txt(53, baseline + 8, "A" if j == 0 else "B", 23, c, 1)
            window = period if i >= 8 else 4 * period
            end = min(window, clock)
            pts = [
                (85 + 550 * p / window, baseline - 29 * cos(2 * pi * p / T))
                for p in [end * k / 240 for k in range(241)]
            ]
            s.path(pts, c, 3)
            s.dot(*pts[-1], 5, c)
            if i in (9, 11, 12):
                phase = s.p(s.id, 3.5, 0.65)
                xx = 85 + phase * 550
                yy = baseline - 29 * cos(phase * 2 * pi * period / T)
                s.dot(xx, yy, 7, c)
                s.line(xx, baseline - 34, xx, baseline + 34, c, 2, 0.85, True)
                s.dot(*pos(amp * cos(phase * 2 * pi * period / T)), 32, c, 2, 0.8)
            if i == 10:
                length = 550 * T / period
                s.line(
                    85, baseline - 36, 85 + length * s.p("period"), baseline - 36, W, 3
                )
    if i < 2:
        s.equation([("Equal lengths", W), ("·", D), ("12°", Y)], 930, 36)
    elif i in (4, 5):
        s.equation([("F / m", C), ("=", W), ("2F / 2m", Y)], 944, 43)
    elif i in (6, 7):
        s.equation([("¼ length", C), ("→", M), ("? swings", W)], 944, 39)
    elif i >= 11:
        s.txt(360, 1066, "¼ length    →    ½ period", 34, W, 1)


def attention(s):
    i = s.index
    s.heading(V if i >= 3 else C)
    if i < 4:
        s.txt(360, 586, "bank", 76, W, 1)
        for x, c, label in [(165, C, "river"), (555, Y, "money")]:
            if x == 165:
                for j in range(4):
                    s.path(
                        [
                            (
                                x - 90 + k * 3,
                                408 + j * 16 + 7 * sin((k - 10 * min(s.t, 4)) * 0.22),
                            )
                            for k in range(61)
                        ],
                        C,
                        5,
                    )
            else:
                for d in range(3):
                    s.box(x - 62, 443 - 21 * d, 124, 25, Y, 11, BG, 3)
                s.dot(x, 369, 45, Y)
                s.dot(x, 369, 36, BG, 3)
                s.txt(x, 383, "$", 37, "#101520", 1)
            s.txt(x, 550, label, 32, c, 1)
            p = s.since("question", 0.2 if x == 165 else 1, 0.9)
            s.trace([(360, 614), (360, 694), (x, 694), (x, 589)], p, c, 4)
        for j, label in enumerate(["the", "river", "bank", "flooded"]):
            x = 129 + j * 154
            s.txt(x, 888, label, 32, [M, C, W, M][j], 1, 144, a=s.since("question"))
            if i == 2:
                p = s.prog() * 3
                s.dot(129 + 154 * p, 825, 10, Y)
                if j < 3:
                    s.line(x, 825, x + 154, 825, D, 3)
            if i == 3:
                for k in range(4):
                    s.trace(
                        [(x, 915), (129 + 154 * k, 1018)],
                        s.p("paper", 4.3),
                        C if j == 2 else M,
                        3,
                        0.9 if j == 2 else 0.32,
                    )
                s.dot(x, 1018, 9, V)
                k = s.p("paper", 4.3)
                for target in range(4):
                    s.dot(
                        *mix((x, 915), (129 + 154 * target, 1018), k),
                        9,
                        C if j == 2 else V,
                    )
        return
    if i in (12, 13):
        s.txt(360, 326, "WMT 2014", 32, M, 1)
        s.txt(360, 391, "English  →  German", 42, W, 1)
        for col in range(4):
            for row in range(3):
                x, y = 180 + 120 * col, 504 + 68 * row
                if row < 2:
                    s.line(x, y, x, y + 68, D)
                s.box(
                    x - 48, y - 20, 96, 40, P, 10, C if col == 0 and row == 0 else V, 2
                )
                for k in range(4):
                    s.dot(x - 27 + k * 18, y, 5, V if row + col > 0 else C)
                if i == 12:
                    s.box(
                        x - 48,
                        y - 20,
                        96,
                        40,
                        V,
                        10,
                        a=0.7 * clamp(1 - abs(s.prog() * 14 - row * 4 - col)),
                    )
        s.box(92, 447, 536, 250, None, 20, Y, 3, s.p("limit", 1.5), True)
        s.txt(360, 768, "Transformer  (big)", 35, W, 1)
        s.txt(360, 1067, "Schematic only", 23, M)
        s.txt(360, 918, "28.4", 99, Y, 1, a=s.p("result", 0.6))
        s.txt(360, 990, "BLEU   ·   Table 2", 29, M, 1, a=s.p("result", 0.6))
        return
    equal = s.p("guess", 1.5) - s.since("insight", 0, 1.6)
    # softmax(ln(3),0). Linear interpolation acts on the logit before normalization.
    exp0 = 3 ** (1 - equal)
    weights = (exp0 / (exp0 + 1), 1 / (1 + exp0))
    s.txt(360, 304, "Illustrative head", 26, M)
    s.box(264, 340, 192, 68, P, 14, V, 3)
    s.txt(360, 386, "Query", 33, V, 1)
    for j, (x, c, w, val) in enumerate(zip([190, 530], [C, Y], weights, [8, 4])):
        p = s.p("query", 2.5 - j * 0.7)
        s.trace([(360, 409), (360, 451), (x, 451), (x, 508)], p, c, 4)
        s.box(x - 122, 509, 244, 74, P, 13, c, 3)
        s.txt(x, 556, "Key " + ("A" if not j else "B"), 34, c, 1)
        if i >= 5 and i < 7:
            s.txt(
                x,
                684,
                "q · k" + ("A" if not j else "B"),
                40,
                W,
                1,
                a=s.since("scores", 0.55 * j, 0.7),
            )
            if i == 6:
                s.line(x - 76, 700, x + 76, 700, c, 3, s.p("scale"))
                s.txt(x, 749, "√d", 38, W, 1, a=s.p("scale"))
        if i >= 7:
            s.box(x - 120, 631, 240, 19, D, 9)
            f = s.p("softmax", 2.1)
            s.box(x - 120, 631, 240 * w * f, 19, c, 9)
            s.txt(x, 706, f"{w:.0%}", 38, c, 1, a=f)
            if i >= 8:
                s.txt(
                    x,
                    782,
                    f"Value   {val}",
                    31,
                    W,
                    1,
                    a=s.p("values", 1, what="eight" if not j else "four"),
                )
            if i in (9, 11, 14):
                p = s.p(s.id, 1.7 + j * 0.55)
                path = [(x, 807), (x, 883), (360, 883), (360, 926)]
                s.trace(path, p, c, 3 + 7 * w)
                if i == 14 and p == 1:
                    q = smooth((s.t - s.at("insight") - 0.25) / 4.4)
                    if q < 1:
                        u, v = motion_path(path, q)
                        s.dot(u, v, 12 + 21 * w, c)
                        s.txt(u, v + 9, "6" if j == 0 else "1", 24, "#0b0d12", 1)
                if p < 1 and p > 0:
                    u, v = motion_path(path, p)
                    s.dot(u, v, 10 + w * 12, c)
    if 4 <= i <= 8:
        for j, x in enumerate([190, 530]):
            p = smooth((s.prog() - 0.08 * j) * 1.15)
            s.dot(
                *motion_path([(360, 409), (360, 451), (x, 451), (x, 504)], p),
                14,
                C if j == 0 else Y,
            )
    if 4 <= i < 7:
        s.txt(
            360,
            922,
            ["Which key fits?", "Dot product", "d = key dimension"][i - 4],
            35,
            W,
            1,
        )
    if i == 7:
        s.equation([("0.75", C), ("+", M), ("0.25", Y), ("=", M), ("1", G)])
    if i == 10:
        s.txt(360, 961, "Same values. New weights.", 32, W, 1)
    if i in (9, 11, 14):
        vals = [w * v for w, v in zip(weights, [8, 4])]
        result = f"{sum(vals):g}" if s.p(s.id) >= 1 else "?"
        if s.p(s.id) >= 1:
            s.ring(360, 985, 70, s.id, G)
        if i != 14 or equal <= 0:
            s.equation(
                [
                    (f"{vals[0]:g}", C),
                    ("+", M),
                    (f"{vals[1]:g}", Y),
                    ("=", M),
                    (result, G),
                ],
                1001,
            )
