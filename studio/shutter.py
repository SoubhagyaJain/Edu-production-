"""A seaplane at dusk, a row-timed camera, and the image they create."""

from functools import lru_cache
from itertools import pairwise
from math import ceil, hypot, radians, sin
from random import Random

import numpy as np

from .art import lerp, smooth
from .cinema import (
    aperture,
    arc,
    iris,
    layer,
    leader,
    phrase,
    polar,
    spin_exposure,
    wash,
)

PAPER = "#fff4d8"
GOLD = "#ffcc57"
MINT = "#66f5dc"
INK = "#102033"
STEEL = "#9cb7c2"
RED = "#e74529"


def fill(s, ink, *points, a=1):
    s.path(points, ink, 0, a, True)


def lake(s):
    """Copper light on the ridge, deep shadows at the water line."""
    rng = Random(48)
    wash(s, (-300, -300, 600, 411), ["#34587b", "#e5806b", "#ffba70", "#ffe599"])
    for radius, alpha in [(139, 0.07), (103, 0.11), (82, 0.15), (65, 1)]:
        s.dot(135, -121, radius, "#fff6b4", a=alpha)
    for x, y, w in [
        (-224, -196, 142),
        (-130, -178, 70),
        (178, -167, 100),
        (197, -84, 140),
        (-24, -102, 70),
        (-241, -79, 146),
        (-40, -247, 54),
    ]:
        fill(
            s,
            "#ffd587",
            (x - w, y),
            (x - w * 0.48, y - 5),
            (x - w * 0.27, y - 11),
            (x + w * 0.14, y - 10),
            (x + w * 0.29, y - 6),
            (x + w * 0.54, y - 6),
            (x + w * 0.73, y - 2),
            (x + w, y),
            a=0.6,
        )
        s.line(x - 5, y + 7, x + w * 0.65, y + 7, PAPER, 1.6, 0.48)
    peaks = [
        (-360, 9),
        (-251, -128),
        (-202, -68),
        (-166, -94),
        (-125, -51),
        (-51, -115),
        (41, -14),
        (86, -79),
        (142, -37),
        (229, -134),
        (316, -33),
    ]
    fill(s, "#996372", *peaks, (306, 91), (-310, 91))
    for (x, y), (u, v), (z, t) in zip(peaks[::2], peaks[1::2], peaks[2::2]):
        w = (z - u) * 0.6
        fill(
            s,
            "#6c5070",
            (u, v),
            (z, t),
            (z, 77),
            (u - w * 0.52, 63),
            (u + w * 0.17, v + 46),
            (u - w * 0.13, v + 26),
        )
        fill(
            s,
            "#ffd498",
            (lerp(u, x, 0.32), lerp(v, y, 0.32)),
            (u, v),
            (lerp(u, z, 0.47), lerp(v, t, 0.47)),
            (u + w * 0.15, v + 22),
            (u + w * 0.21, v + 37),
            (u - w * 0.14, v + 18),
            (u - w * 0.4, v + 41),
            (u - w * 0.39, v + 29),
        )
    fill(
        s,
        "#4b4964",
        (-310, -30),
        (-261, -54),
        (-186, 2),
        (-124, -25),
        (-5, 45),
        (94, -17),
        (158, 12),
        (310, -73),
        (310, 120),
        (-310, 120),
    )
    for level, ink in [(0, "#33405a"), (1, "#1b3145")]:
        ridge = []
        for x in range(-315, 321, 9):
            y = 92 - abs(x) * 0.29 + 12 * sin(x / 49 + level) + level * 28
            h = rng.uniform(9, 48)
            ridge.extend([(x - 9, y), (x, y - h), (x + 9, y)])
        fill(s, ink, *ridge, (315, 116), (-315, 116))
    wash(s, (-300, 100, 600, 202), ["#ffaf78", "#499596", "#246478", "#102d46"])
    for i in range(157):
        y = rng.uniform(101, 296)
        glint = i % 3 == 0
        x = rng.gauss(135, 34) if glint else rng.uniform(-300, 300)
        w = rng.uniform(2, 30)
        s.line(
            x - w,
            y,
            x + w,
            y,
            "#fff5ad" if glint else "#95ddd1",
            1 + (i % 4) * 0.42,
            rng.uniform(0.15, 0.83),
        )
    for x in (-108, 108):
        for i in range(15):
            y = 205 + 6 * i
            dx = rng.uniform(-14, 14)
            s.line(
                x - 41 + dx, y, x + 41 + dx, y, INK, rng.uniform(2, 7), 0.84 - i * 0.049
            )


def seaplane(s):
    """Mirror structural members, then paint the glazing and engine over them."""
    for side in [-1, 1]:
        s.c.save()
        s.c.scale(side, 1)
        fill(s, "#7e292b", (5, 40), (160, 23), (158, 35), (24, 63))
        s.line(17, 45, 157, 25, PAPER, 3)
        for a, b, c, d in [
            (26, 53, 110, 168),
            (44, 24, 90, 172),
            (111, 169, 185, -60),
            (35, 34, 219, -60),
        ]:
            s.line(a, b, c, d, INK, 9)
            s.line(a - 1, b, c - 1, d, "#b67955", 2)
        s.line(0, 150, 105, 150, INK, 7)
        s.line(0, 148, 105, 148, STEEL, 2)
        s.line(0, 153, 94, 177, INK, 2)
        s.box(66, 155, 85, 53, "#151d2d", 24)
        s.box(66, 151, 85, 44, "#b12e21", 20)
        fill(
            s, RED, (66, 179), (76, 154), (114, 149), (133, 153), (151, 172), (108, 184)
        )
        arc(s, 109, 185, 34, 211, 118, "#ff9a51", 3)
        fill(
            s,
            PAPER,
            (66, 171),
            (112, 175),
            (151, 168),
            (151, 177),
            (111, 185),
            (67, 179),
        )
        fill(s, "#7a2a2c", (112, 175), (151, 168), (146, 161), (113, 151), a=0.48)
        s.line(65, 204, 144, 204, "#99e0d0", 2.3)
        fill(s, "#75262b", (22, -86), (266, -76), (286, -68), (275, -54), (25, -38))
        fill(s, RED, (18, -98), (265, -79), (286, -69), (273, -63), (11, -57))
        fill(s, "#ff8250", (15, -98), (263, -80), (284, -70), (256, -75), (21, -90))
        for x, w in [(221, 18), (246, 5)]:
            fill(
                s,
                PAPER,
                (x, -96 + x * 0.064),
                (x + w, -96 + (x + w) * 0.064),
                (x + w - 5, -56 - (x + w) * 0.026),
                (x - 6, -56 - x * 0.026),
            )
        for x in range(74, 218, 23):
            s.line(x, -95 + x * 0.064, x - 5, -59 - x * 0.018, "#7b2425", 1, 0.6)
        s.dot(283, -67, 5, MINT if side < 0 else "#ff6650")
        s.c.restore()
    s.box(-65, -106, 130, 197, "#832a25", 53)
    s.box(-68, -99, 136, 155, RED, 44)
    s.box(-60, -100, 120, 78, INK, 23, PAPER, 4)
    with aperture(s, -55, -95, 110, 67, 17):
        wash(s, (-55, -95, 110, 67), ["#16344f", "#699997"])
        fill(s, "#d5f7df", (-35, -97), (-7, -97), (-60, -35), (-60, -67), a=0.35)
        fill(s, PAPER, (38, -96), (46, -96), (-2, -38), (-10, -38), a=0.5)
    s.line(0, -99, 0, -52, PAPER, 5)
    s.line(-1, -119, -1, -108, INK, 4)
    s.dot(-1, -119, 4, RED)
    for r, c in [(72, "#7f2526"), (65, "#ff622d"), (56, PAPER), (51, INK)]:
        s.dot(0, 0, r, c)
    arc(s, 0, 0, 68, 193, 117, "#ffb94f", 3)
    arc(s, 0, 0, 61, 11, 132, "#ba3224", 5)
    for i in range(12):
        a = i * 30
        s.line(*polar(26, a), *polar(41, a), "#47536a", 11)
        s.line(*polar(29, a - 5), *polar(43, a - 5), STEEL, 2)
        s.dot(*polar(60, a), 1.8, PAPER)


def project(points, mid, sweep):
    """At each image row, rotate by the angle at that row's exposure midpoint.

    Solve theta = mid + k*y(theta). The derivative is 1 - k*x(theta).
    For this rotor (r < 260) and |sweep| <= 120 degrees it stays positive.
    """
    x, y = np.asarray(points, dtype=float).T
    m, k = radians(mid), radians(sweep) / 600
    if abs(k) * np.hypot(x, y).max() >= 1:
        raise ValueError("Row projection needs a single-valued outline")
    theta = m + k * y
    if k:
        for _ in range(9):
            sn, cs = np.sin(theta), np.cos(theta)
            u, v = x * cs - y * sn, x * sn + y * cs
            theta -= (theta - m - k * v) / (1 - k * u)
    sn, cs = np.sin(theta), np.cos(theta)
    return np.column_stack((x * cs - y * sn, x * sn + y * cs))


def subdivide(points):
    for (x, y), (u, v) in pairwise((*points, points[0])):
        steps = max(1, ceil(hypot(u - x, v - y) / 4))
        for i in range(steps):
            yield (lerp(x, u, i / steps), lerp(y, v, i / steps))


@lru_cache(64)
def rotor(mid, sweep):
    # Every painted surface follows the same row clock, including the brass edge.
    parts = [
        (
            "#0b1425",
            [
                (-12, -12),
                (-20, -99),
                (-22, -184),
                (-18, -242),
                (-13, -251),
                (11, -251),
                (17, -245),
                (22, -176),
                (18, -87),
                (12, -12),
            ],
        ),
        (
            "#243755",
            [(1, -33), (0, -249), (13, -247), (19, -176), (16, -89), (10, -32)],
        ),
        (
            "#ad7959",
            [
                (-10, -33),
                (-18, -100),
                (-19, -190),
                (-16, -238),
                (-14, -180),
                (-15, -104),
            ],
        ),
        (
            "#ffb619",
            [(-19, -224), (-17, -242), (-12, -250), (10, -250), (16, -244), (18, -224)],
        ),
        ("#fff29a", [(-17, -235), (-16, -242), (-11, -249), (10, -249), (15, -244)]),
        (PAPER, [(-20, -207), (-20, -214), (18, -214), (19, -207)]),
        ("#d7aa69", [(-14, -47), (-14, -54), (14, -54), (14, -47)]),
    ]
    strokes, vertices = [], []
    for side in (-1, 1):
        for ink, p in parts:
            start = len(vertices)
            vertices.extend((side * x, side * y) for x, y in subdivide(p))
            strokes.append((ink, start, len(vertices)))
    xy = project(vertices, mid, sweep).tolist()
    return [(ink, xy[i:j]) for ink, i, j in strokes]


def blades(s, mid=0, sweep=0):
    for ink, p in rotor(mid, sweep):
        s.path(p, ink, 0, 1, True)


def hub(s):
    s.dot(0, 0, 30, INK)
    s.orb(0, 0, 25, "#e48e39")
    s.dot(0, 0, 18, PAPER, 1, 0.8)
    s.dot(0, 0, 10, INK)
    s.dot(-1, -1, 7, "#c28a54")
    s.dot(-3, -3, 3, PAPER)


def photograph(s, mid=0, sweep=0, scan=None, blur=0, shade=0, flash=0):
    """The live blade meets its recorded silhouette exactly on the read line."""
    with aperture(s, -300, -300, 600, 600, 18):
        lake(s)
        seaplane(s)
        s.box(-300, -300, 600, 600, INK, 0, a=shade)
        if scan is not None:
            boundary = 600 * scan - 300
            with aperture(s, -300, -300, 600, 600 * scan):
                blades(s, mid, sweep)
            with aperture(s, -300, boundary, 600, 600 * (1 - scan)):
                s.box(-300, -300, 600, 600, INK, 0, a=0.33)
                blades(s, mid + sweep * (scan - 0.5), 0)
        elif blur > 0:
            spin_exposure(s, blades, mid, blur, 256)
        else:
            blades(s, mid, sweep)
        hub(s)
        if flash:
            s.box(-300, -300, 600, 600, PAPER, 0, a=flash)
    s.box(-300, -300, 600, 600, None, 18, "#b8cccf", 2, 0.76)
    if scan is not None:
        scanline(s, 600 * scan - 300, 300)


def scanline(s, y, r):
    s.line(-r, y, r, y, MINT, 15, 0.26)
    s.line(-r, y, r, y, MINT, 5)
    s.line(-r, y, r, y, PAPER, 1.3)
    for sign in (-1, 1):
        x = (r + 8) * sign
        fill(s, MINT, (x, y), (x + sign * 13, y - 11), (x + sign * 13, y + 11))


def rangefinder(s, extent, opacity):
    for i in (-1, 1):
        for j in (-1, 1):
            x, y = i * extent, j * extent
            s.path([(x - 32 * i, y), (x, y), (x, y - 32 * j)], PAPER, 3, opacity)


def opening(s):
    pull = smooth(s.t / 1.28)
    cut = s.since("real", 0, 0.78)
    straighten = s.p("real", 0.54, -0.14)
    spin = s.since("real", 0.08, 3.15)
    with layer(s, 360, 607, 1.02 + 0.62 * (1 - pull), angle=-5 * (1 - pull)):
        if cut:
            photograph(s, mid=-40 + 580 * spin)
            rangefinder(s, 315, cut)
        if cut < 1:
            with layer(s, -930 * cut, 80 * cut, angle=-13 * cut):
                s.box(-311, -311, 622, 622, PAPER, 26)
                photograph(s, sweep=120)
        if straighten:
            s.line(0, -270, 0, 270, PAPER, 2, straighten, True)
            for y in (-238, 238):
                s.dot(0, y, 31, GOLD, 3, straighten)
    if not cut:
        phrase(
            s, 205, [("Why is it", PAPER), ("bent?", GOLD)], 75, s.p("hook", 0.94, 0.14)
        )
        leader(
            s, [(478, 234), (539, 290), (405, 375), (300, 448)], s.p("hook", 0.71, 0.49)
        )
    else:
        phrase(
            s,
            227,
            [("Perfectly", PAPER), ("straight.", MINT)],
            62,
            s.p("real", 0.92, -0.14),
        )


def camera(s, open_lens):
    """The lens pulls clear of the camera body to expose its square sensor."""
    s.box(-288, -155, 576, 330, "#1c293b", 39, STEEL, 3)
    s.box(-285, -109, 570, 260, "#122031", 26)
    s.box(-254, -191, 88, 36, "#35435a", 9, STEEL, 2)
    for x in range(-246, -169, 8):
        s.line(x, -184, x, -159, INK, 3)
    s.box(180, -176, 64, 20, RED, 7)
    fill(s, "#3e4b5d", (-129, -142), (-85, -214), (78, -214), (128, -142))
    s.box(-56, -204, 112, 34, INK, 7, STEEL, 1.4)
    s.box(-40, -196, 80, 18, "#88bbbe", 4)
    s.box(-279, -106, 78, 243, "#253248", 22)
    for y in range(-82, 122, 14):
        s.line(-268, y, -214, y - 10, INK, 4)
    s.dot(226, -56, 22, INK, 2)
    s.dot(226, -56, 14, "#e8a367")
    for r, c in [(180, "#354256"), (169, STEEL), (160, INK), (140, "#060b13")]:
        s.dot(0, 0, r, c)
    for i in range(8):
        s.dot(*polar(165, 22.5 + 45 * i), 4, INK)
    with layer(s, scale=0.39):
        chip(s, 0, 12, (0, 0))
    if open_lens < 1:
        with layer(
            s,
            660 * open_lens,
            -90 * open_lens,
            1 + open_lens * 0.45,
            angle=60 * open_lens,
        ):
            for r, c in [
                (173, INK),
                (162, "#3b4857"),
                (155, INK),
                (143, "#090f18"),
                (114, "#3c5b74"),
                (94, "#254156"),
                (62, "#151933"),
                (49, "#06091a"),
            ]:
                s.dot(0, 0, r, c)
            for i in range(60):
                s.line(*polar(148, i * 6), *polar(158, i * 6), STEEL, 2)
            arc(s, 0, 0, 99, 202, 79, MINT, 4, 0.56)
            s.dot(-45, -51, 25, PAPER, a=0.48)
            s.dot(-11, -28, 10, PAPER, a=0.3)
            arc(s, 0, 0, 92, 48, 55, "#868bf2", 7, 0.67)


def chip(s, zoom, count, progress):
    """A die with bonded contacts. The first two row colors match the timing plot."""
    r = 180
    if zoom < 0.995:
        with layer(s, opacity=1 - zoom):
            s.box(-226, -226, 452, 452, "#253a48", 20, STEEL, 2)
            for _ in range(4):
                for i in range(24):
                    x = -184 + 16 * i
                    s.box(x, -236, 9, 26, "#b78147", 3)
                    s.line(x + 3, -234, x + 3, -220, GOLD, 3)
                    s.line(x + 4, -210, (x + 4) * 0.9, -184, "#c68d50", 2)
                s.c.rotate(90)
    s.box(-187, -187, 374, 374, INK, 6, "#7897a2", 3)
    wash(s, (-r, -r, 360, 360), ["#26496c", "#464676", "#266778"])
    fill(s, "#76ccd2", (-180, 53), (21, -180), (101, -180), (-180, 137), a=0.28)
    pitch = 360 / count
    for row in range(count):
        y = -r + row * pitch
        if row < 2 and progress[row]:
            s.box(-r, y, 360, pitch, (MINT, GOLD)[row], 0, a=progress[row])
        s.line(-r, y, r, y, INK, 2)
    for i in range(count):
        x = -r + pitch * i
        s.line(x, -r, x, r, INK, 2)
        s.line(x + 2, -r, x + 2, r, PAPER, 0.8, 0.28)


def inside(s):
    opened = s.since("sensor", 1.46, 0.66)
    push = s.p("sensor", 1.23, 0.52)
    macro = s.since("rows", 0.42, 0.88)
    back = s.since("roll", 0, 0.88)
    focus = macro * (1 - back)
    a = s.p("rows", 1.42, 0.16, "light")
    b = s.p("rows", 1.57, 0.27, "later")
    q = s.p("roll", 1.76, 0.62, "picture")
    y = lerp(610, 560, focus) - 10 * q
    scale = 0.39 + 0.72 * push + 0.48 * macro + 0.08 * q
    if push < 1:
        with layer(s, 360, y, 1 + push * 2, opacity=1 - push):
            camera(s, opened)
    if opened == 1 and q < 1:
        with layer(s, 360, y, scale, angle=-8 * push * (1 - macro)):
            chip(s, macro, 12, (a * (1 - back), b * (1 - back)))
    if q:
        with layer(s, 360, y, scale * 0.6):
            with aperture(s, -304, -304, 608, 4 + q * 600):
                photograph(s, sweep=120)
            if q < 1:
                scanline(s, -300 + q * 600, 300)
    if push and macro < 1:
        s.txt(360, 233, "Image sensor", 54, PAPER, 2, a=push * (1 - macro))
    if focus:
        phrase(s, 186, [("When does each row start?", PAPER)], 42, focus)
        for i, (ink, p) in enumerate([(MINT, a), (GOLD, b)]):
            base = 936 + i * 70
            x = 202 + 128 * i
            s.txt(127, base + 8, "Row " + str(i + 1), 28, ink, 1, a=p * focus)
            s.line(202, base, 629, base, STEEL, 1, focus * 0.54)
            s.line(x, base - 16, x, base + 16, ink, 3, focus * p)
            s.line(x, base, x + 260 * p, base, ink, 12, focus * p)
        if b:
            delay = s.p("rows", 0.87, 0.37)
            s.arrow(202, 971, 202 + 124 * delay, 971, PAPER, 2.5, focus * delay)
            s.txt(425, 977, "a tiny delay", 25, PAPER, 2, a=focus * delay)
    if back:
        phrase(
            s, 225, [("Rolling", MINT), ("shutter", PAPER)], 66, s.p("roll", 1.04, 0.7)
        )


def measure_turn(s):
    pull = s.since("period", 0, 1.35)
    run = s.p("period", 2.92, 0.5, linear=True)
    window = s.p("scan", 1.29, 0.42)
    down = s.p("scan", 1.68, 0.47, "last")
    sector = s.p("turn", 1.18, 0.33, "turn")
    replay = s.p("turn", 0.74, 0.1, "end")
    angle = -60 + 360 * run + 120 * sector * (1 - replay)
    z = 1.002 - 0.154 * pull
    with layer(s, 360, 595 + 5 * (1 - pull), z):
        photograph(s, mid=angle * pull, sweep=120 * (1 - pull), shade=0.34 * pull)
        if down and down < 1:
            scanline(s, down * 600 - 300, 300)
    if not pull:
        return
    # A calibrated ring stays in the same coordinates as the illustration.
    with layer(s, 360, 595, opacity=pull):
        for i in range(60):
            a = i * 6 - 150
            s.line(*polar(282 if i % 5 else 275, a), *polar(289, a), STEEL, 2)
        arc(s, 0, 0, 267, -150, 360 * run, GOLD, 5, 1 - 0.78 * window)
        arc(s, 0, 0, 267, -150, 120 * window, MINT, 9)
        s.dot(*polar(267, -150), 6, PAPER)
        s.dot(*polar(267, angle - 90), 10, PAPER)
        if sector:
            for a in (-150, -30):
                s.line(0, 0, *polar(255, a), PAPER, 2.5, sector, True)
            arc(s, 0, 0, 128, -150, 120 * sector, MINT, 6)
    if not window:
        phrase(s, 222, [("One", PAPER), ("full turn", GOLD)], 67, pull)
    elif not sector:
        phrase(s, 222, [("One", PAPER), ("scan", MINT)], 67, window)
    else:
        phrase(s, 222, [("⅓ turn", PAPER), ("=", STEEL), ("120°", MINT)], 71, sector)
    s.line(90, 953, 630, 953, "#344657", 8, pull)
    s.line(90, 953, 90 + 540 * run, 953, GOLD, 8, pull)
    s.line(90, 953, 90 + 180 * window, 953, MINT, 10, window)
    for i in range(4):
        s.line(90 + 180 * i, 941, 90 + 180 * i, 965, PAPER, 3, pull)
    if window:
        s.txt(180, 1019, "20 ms", 39, MINT, 1, a=window)
    s.txt(622, 1019, f"{round(60 * run)} ms", 39, GOLD, 1, anchor=1, a=pull)


def annotate(s, q):
    for i, sign in enumerate([-1, 1]):
        tip = project([(0, sign * 236)], 0, 120)[0]
        x, y = tip + np.array([360, 600])
        p = smooth(2 * q - i * 0.75)
        if p:
            s.dot(x, y, 34, GOLD, 3, p)
            leader(
                s,
                [
                    (200, 600 + sign * 355),
                    (119, 600 + sign * 331),
                    (113, 600 + sign * 252),
                    (x - 36, y + sign * 6),
                ],
                p,
                GOLD,
            )
            s.txt(260, 618 + sign * 370, ["Earlier", "Later"][i], 45, GOLD, 2, a=p)


def capture(s):
    """Show the entire live rotor above the growing photograph at the same time."""
    focus = s.since("early", 0, 0.85)
    tip = s.p("early", 1.49, 0.12, "here")
    middle = s.p("middle", 1.72, 0.26)
    end = s.p("late", 1.91, 0.27)
    join = s.since("join", 0, 1.06)
    q = 0.237 * tip + 0.263 * middle + 0.5 * end
    live = focus * (1 - join)
    caught = smooth((q - 0.177) / 0.056)
    z = 0.848 + 0.152 * join
    x, y = project([(0, -236)], 0, 120)[0]
    if live:
        # The same row crosses both views. The upper view never deforms.
        with layer(s, 224, lerp(154, 292, live), 0.55, opacity=live):
            with aperture(s, -300, -300, 600, 600, 300):
                lake(s)
                seaplane(s)
                s.box(-300, -300, 600, 600, INK, 0, a=0.27)
                blades(s, 120 * (q - 0.5), 0)
                hub(s)
                s.line(-300, 600 * q - 300, 300, 600 * q - 300, MINT, 6)
            s.dot(0, 0, 300, STEEL, 3)
            if not middle:
                u, v = polar(236, 120 * (q - 0.5) - 90)
                s.dot(u, v, 44, GOLD, 6, 1 - caught)
        s.txt(515, 222, "Live", 39, GOLD, 2, a=live)
        s.txt(515, 312, f"{q * 20:.1f} ms", 57, PAPER, 1, a=live)
        s.line(405, 352, 625, 352, STEEL, 4, live * 0.6)
        s.line(405, 352, 405 + 220 * q, 352, MINT, 6, live)
        s.dot(405 + 220 * q, 352, 8, MINT, a=live)
        s.txt(360, 505, "Recorded rows", 32, MINT, 1, a=live)
    with layer(s, 360, 600 + 196 * live, z):
        if end == 1:
            photograph(s, sweep=120)
        else:
            with aperture(s, -300, -300, 600, 600, 18):
                s.box(-300, -300, 600, 600, "#12202e", 0)
                for row in range(24):
                    v = row * 25 - 300
                    s.line(-300, v, 300, v, "#273345", 1.5)
                if focus < 1:
                    with layer(s, opacity=1 - focus):
                        photograph(s, mid=-60, shade=0.34)
                if q:
                    with aperture(s, -300, -300, 600, q * 600):
                        photograph(s, sweep=120)
            s.box(-300, -300, 600, 600, None, 18, STEEL, 2)
            scanline(s, q * 600 - 300, 300)
        if tip and end < 1:
            s.dot(x, y, 34, GOLD, 3, caught * (1 - end))
    if join:
        annotate(s, s.p("join", 2.55, 0.87))
        p = s.p("join", 2.33, 0.34, "blade")
        if p:
            guide = project([(0, y) for y in range(-236, 237, 4)], 0, 120)
            s.trace([(360 + x, 600 + y) for x, y in guide], p, GOLD, 5)


def compare(s):
    split = s.since("predict", 0.8, 1.44)
    ask = s.p("predict", 1.53, 0.3)
    scan = s.p("faster", 2.45, 0.44, "degrees")
    answer = s.p("faster", 1.1, 0.21)
    expand = s.since("global", 0, 1.15)
    global_shot = s.p("global", 1.48, 0.03, "together")
    sync = s.p("global", 1.95, 0.06)
    shutter = s.p("global", 0.45, 0.21)
    blur = s.p("blur", 2.34, 0.19)
    y = 600 - 56 * split * (1 - expand)
    scale = 1 - 0.49 * split
    if expand < 1:
        with layer(s, 360 - 176 * split - 405 * expand, y, scale):
            photograph(s, sweep=120)
    if not split:
        annotate(s, 1)
        return
    right = 360 + 176 * split * (1 - expand)
    with layer(s, right, y, scale + 0.49 * expand):
        if scan or expand:
            photograph(
                s,
                sweep=60 * (1 - global_shot),
                scan=scan if scan < 1 else None,
                flash=sin(shutter * 3.14159265) * 0.72,
                blur=42 * blur,
            )
        else:
            s.box(
                -300,
                -300,
                600,
                600,
                "#162331",
                18,
                STEEL,
                4,
                smooth((split - 0.90) * 10),
                True,
            )
    if not expand:
        for x, label, c, p in [(184, "20 ms", GOLD, split), (536, "10 ms", MINT, ask)]:
            s.txt(x, 777, label, 46, c, 1, a=smooth((p - 0.78) / 0.22))
        if not scan:
            s.txt(536, 590, "?", 120, MINT, 1, a=ask)
            phrase(s, 250, [("Half the", PAPER), ("scan time", MINT)], 54, ask)
            s.txt(360, 940, "What changes?", 42, PAPER, 2, a=ask)
        else:
            phrase(s, 250, [("Same", PAPER), ("spin speed", GOLD)], 54, scan)
            s.txt(184, 838, "120°", 38, PAPER, 1, a=scan)
            s.txt(536, 838, f"{round(scan * 60)}°", 38, PAPER, 1, a=scan)
            for x, travel, ink in [(184, 120, GOLD), (536, 60, MINT)]:
                with layer(s, x, y, 0.51):
                    points = project([(0, v) for v in range(-236, 237, 4)], 0, travel)
                    s.trace(points.tolist(), answer, ink, 7)
            s.txt(360, 976, "Less bend", 48, MINT, 2, a=answer)
            leader(s, [(491, 934), (658, 924), (701, 716), (506, 665)], answer, MINT)
    elif not blur:
        phrase(s, 218, [("Global", MINT), ("shutter", PAPER)], 65, expand)
        align = s.since("global", 1.21, 1.67)
        replace = smooth((s.t - s.at("global") - 0.08) / 0.43)
        for i in range(9):
            # The timing bars straighten into a stack before the exposure.
            x = 153 + 22 * i * (1 - global_shot) + 88 * global_shot
            ybar = 929 + i * 14
            a = align * (1 - replace)
            s.line(144, ybar, 576, ybar, STEEL, 1, a * 0.46)
            s.line(x, ybar, x + 238, ybar, MINT, 7, a)
            s.line(
                51,
                327 + 68 * i,
                669,
                327 + 68 * i,
                MINT,
                3,
                sin(sync * 3.14159265) * 0.68,
            )
        s.txt(360, 1003, "All rows together", 40, MINT, 2, a=replace)
    else:
        phrase(s, 218, [("Long", PAPER), ("exposure", GOLD)], 65, blur)
        s.txt(360, 1003, "Motion blur", 42, GOLD, 2, a=blur)


def finale(s):
    p = s.p("close", 1.25, 0.36, "camera")
    z = 1 + 0.075 * (1 - p)
    with layer(s, 360, 600, z):
        photograph(s, sweep=120)
    phrase(s, 207, [("One photo.", PAPER)], 69, p)
    when = s.p("close", 1.26, 0.61)
    phrase(s, 1026, [("Many", PAPER), ("moments.", GOLD)], 64, when)
    if when:
        for sign in [-1, 1]:
            x, v = project([(0, sign * 236)], 0, 120)[0]
            s.line(
                360 - 292 * when,
                600 + v,
                360 + 292 * when,
                600 + v,
                MINT,
                2,
                when,
                True,
            )
            s.dot(360 + x, 600 + v, 27, GOLD, 3, when)


def draw(s):
    for k in ["sensor", "close"]:
        dt = s.t - s.at(k, "start")
        if -0.48 < dt < 0.48:
            break
    if s.id in ("hook", "real"):
        opening(s)
    elif s.id in ("sensor", "rows", "roll"):
        inside(s)
    elif s.id in ("period", "scan", "turn"):
        measure_turn(s)
    elif s.id in ("early", "middle", "late", "join"):
        capture(s)
    elif s.id == "close":
        finale(s)
    else:
        compare(s)
    if abs(dt) < 0.48:
        iris(s, 360, 600, 973, 1 - abs(dt) / 0.48, "#101a28")
