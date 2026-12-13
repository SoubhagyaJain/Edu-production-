"""Finite graphics grammar. Bounded counts, fixed vocabulary, no dynamic imports."""

from math import cos, pi, sin

from .art import (
    BG,
    C,
    D,
    G,
    M,
    P,
    R,
    V,
    W,
    Y,
    clamp,
    keyframes,
    mix,
    motion_path,
    smooth,
)
from .director import ACTIONS, GLYPHS

LAYOUTS = {
    "journey": [(177, 367), (541, 367), (541, 755), (177, 755)],
    "cycle": [(360, 339), (563, 578), (360, 807), (157, 578)],
    "comparison": [(170, 373), (550, 373), (170, 753), (550, 753)],
    "hierarchy": [(360, 342), (147, 642), (360, 765), (573, 642)],
}


def validate(plan):
    if plan["kind"] != "composition":
        return
    if len(plan["objects"]) != 4 or plan["layout"] not in LAYOUTS:
        raise ValueError("Invalid layout")
    for g in plan["objects"]:
        if (
            g["form"] not in GLYPHS
            or type(g["units"]) != int
            or not 1 <= g["units"] <= 8
        ):
            raise ValueError("Invalid glyph")
        if g["detail"] not in ("none", "core", "axis", "ring", "charge", "ticks"):
            raise ValueError("Invalid detail")
        if "position" in g:
            x, y = g["position"]
            if not (110 <= x <= 610 and 300 <= y <= 811):
                raise ValueError("Position outside safe region")
        if not 0 <= g.get("initial", 0.65) <= 1:
            raise ValueError("Invalid initial quantity")
    for b in plan["beats"]:
        if b["action"] not in ACTIONS or any(
            type(b[k]) != int or b[k] not in range(4) for k in ("origin", "destination")
        ):
            raise ValueError("Invalid action")


def glyph(s, obj, c, level, turn):
    n = obj["units"]
    form = obj["form"]
    detail = obj["detail"]
    label = obj["label"].lower()
    if label in ("puddle", "ocean", "lake", "river"):
        for k in range(4):
            extent = 74 * (0.6 + 0.4 * level) - 4 * k
            s.path(
                [
                    (
                        -extent + j * extent / 25,
                        -17 + 14 * k + 5 * sin(j / 4 + turn * 5 + k * 0.7),
                    )
                    for j in range(51)
                ],
                c,
                4,
            )
        return
    if label in ("vapor", "water vapor", "vapour", "water vapour"):
        for j in range(15):
            s.dot(
                56 * sin(j * 17),
                -49 + ((j * 31 - 100 * turn) % 100),
                5,
                c,
                0,
                0.45 + level * 0.55,
            )
        return
    if label in ("cloud", "clouds"):
        for dx, dy, r in [
            (-46, 5, 25),
            (-20, -12, 31),
            (20, -15, 37),
            (46, 5, 26),
            (0, 11, 28),
        ]:
            s.dot(dx, dy, r, c, 0, 0.32 + 0.6 * level)
        for j in range(6):
            s.dot(-45 + 18 * j, 49 + (j % 2) * 10, 3 + level * 3, c)
        return
    if label in ("rain", "rainfall"):
        for j in range(12):
            x = -58 + 24 * (j % 6)
            y = -60 + ((j * 29 + turn * 108) % 108)
            s.line(x, y, x - 6, y + 15, c, 4, 0.42 + level * 0.58)
        return
    if form in ("layers", "stack", "prism"):
        # Orthographic projection of a cuboid stack, with depth sorting.
        count = n if form != "prism" else 1
        for j in range(count):
            a = 0.53 + turn * 0.78

            def project(x, y, z, a=a):
                return (
                    50 * (x * cos(a) - z * sin(a)),
                    19 * (x * sin(a) + z * cos(a)) - y + 26,
                )

            corners = [(x, z) for x, z in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
            h = 55 / count
            top = [project(x, (j + 1) * h, z) for x, z in corners]
            bot = [project(x, (j + 0.25) * h, z) for x, z in corners]
            for k in (1, 2):
                pts = [bot[k], bot[k + 1], top[k + 1], top[k]]
                s.path(pts, P, 0, 1, True)
                s.path(
                    pts, c, 0, (0.25 if k == 1 else 0.45) * clamp(level * n - j), True
                )
                s.path(pts, c, 2, 1, True)
            s.path(top, P, 0, 1, True)
            s.path(top, c, 0, 0.45 * clamp(level * n - j), True)
            s.path(top, c, 2, 1, True)
    elif form in ("memory", "cells", "bars"):
        if form == "memory":
            s.box(-79, -52, 158, 104, P, 12, c, 3)
            for j in range(6):
                for side in [-1, 1]:
                    s.line(j * 23 - 58, 52 * side, j * 23 - 58, 63 * side, c, 4)
        for j in range(n):
            x = -66 + 132 * j / n
            h = 80 if form == "memory" else 36 + 76 * (j + 1) / n
            s.box(x, 45 - h, 123 / n, h, D, 5)
            f = clamp(n * level - j)
            s.box(x, 45 - h * f, 123 / n, h * f, c, 4)
    elif form in ("orbit", "wheel", "molecule", "cluster"):
        for j in range(n):
            angle = 2 * pi * j / n + turn * 1.5
            x, y = 56 * cos(angle), 54 * sin(angle)
            if form in ("orbit", "wheel"):
                s.dot(0, 0, 56, c, 2)
            if form != "orbit":
                s.line(0, 0, x, y, M, 3)
            s.orb(x, y, 12 if n > 5 else 16, c if level * n >= j + 1 else M)
        s.orb(0, 0, 20, c)
    elif form == "network":
        for j in range(3):
            for k in range(4):
                for side in [-1, 1]:
                    s.line(0, k * 35 - 52, side * 75, j * 47 - 47, c, 2, 0.46)
                    if 0 < turn < 1:
                        s.dot(*mix((-75, j * 47 - 47), (0, k * 35 - 52), turn), 4, W)
        for x, N in [(-75, 3), (0, 4), (75, 3)]:
            for j in range(N):
                s.dot(
                    x,
                    (j - (N - 1) * 0.5) * (35 if x == 0 else 47),
                    9,
                    c if level * N > j else D,
                )
    elif form in ("graph", "wave"):
        s.line(-84, 48, 84, 48, M, 2)
        s.line(-82, 50, -82, -55, M, 2)
        pts = [
            (
                j * 2 - 78,
                (
                    36 * sin(j * pi * n / 40 - turn * 5)
                    if form == "wave"
                    else 40 - 90 * (j / 80) ** 2
                ),
            )
            for j in range(81)
        ]
        s.trace(pts, level, c, 5)
    else:
        s.dot(0, 0, 57, c, 4)
        if form == "lens":
            s.line(40, 40, 68, 68, c, 12)
            s.dot(0, 0, 47, c, 0, 0.25)
        else:
            a = level * 4.71 - 3.93
            s.arrow(0, 0, 43 * cos(a), 43 * sin(a), c, 5)
    if detail == "axis":
        s.line(-92, 0, 92, 0, M, 2, 0.75, True)
    if detail == "ring":
        s.dot(0, 0, 80, c, 2, 0.65)
    if detail == "core":
        s.orb(0, 0, 12, Y)
    if detail == "charge":
        s.txt(0, 12, "+", 39, W, 1)
    if detail == "ticks":
        for j in range(7):
            s.line(19 * j - 57, 68, 19 * j - 57, 75, M, 2)


def prior_state(plan, index):
    """State inherited at a cut, shared by the renderer and segment cache."""
    levels = [o.get("initial", 0.65) for o in plan["objects"]]
    links = []
    for old in plan["beats"][:index]:
        if "level" in old:
            levels[old["destination"]] = old["level"]
        elif old["action"] in ("empty", "fill"):
            levels[old["destination"]] = int(old["action"] == "fill")
        if old["action"] in ("connect", "route", "split"):
            links.append((old["origin"], old["destination"]))
    return levels, links


def draw(s):
    plan = s.plan
    b = s.beat
    points = [
        g.get("position", p) for g, p in zip(plan["objects"], LAYOUTS[plan["layout"]])
    ]
    a, d = b["origin"], b["destination"]
    action = b["action"]
    c = [C, Y, G, V]
    s.heading(c[a])
    p = s.p(s.id, 2.1)
    if s.at(s.id) - s.at(s.id, "start") < 0.45:
        p = smooth((s.t - s.at(s.id)) / 1.15)
    zoom = (
        keyframes(s.prog(), [(0, 1), (0.35, 1.23), (0.72, 1.23), (1, 1)])[0]
        if action == "zoom"
        else 1
    )
    levels, links = prior_state(plan, s.index)
    if "level" in b:
        levels[d] = levels[d] * (1 - p) + p * b["level"]
    elif action in ("empty", "fill"):
        levels[d] = levels[d] * (1 - p) + p * int(action == "fill")
    start, end = points[a], points[d]
    path = [start, end]
    if a == d:
        path = [
            start,
            (start[0] - 97, start[1] - 84),
            (start[0] + 92, start[1] - 84),
            end,
        ]
    for origin, destination in links:
        s.line(*points[origin], *points[destination], D, 2, 0.85, True)
    if action not in ("zoom", "empty", "fill"):
        s.trace(path, p if action == "connect" else 1, c[a], 3, 0.78)
    for j, ((x, y), g) in enumerate(zip(points, plan["objects"])):
        s.c.save()
        s.c.translate(x, y)
        scale = zoom if j == a else 1
        s.c.scale(scale, scale)
        s.dot(0, 0, 88, BG)
        glyph(s, g, c[j], levels[j], p if j in (a, d) else 0)
        if j == a or (j == d and action == "compare"):
            s.dot(0, 0, 90, c[j], 3, 0.7)
        s.c.restore()
        s.txt(x, y + 125, g["label"], 29, c[j], 1, 246)
        if j == d and action != "block":
            s.ring(x, y, 92, s.id, c[d])
    if action in ("route", "repeat", "block", "split", "transform", "connect"):
        x, y = motion_path(path, p * (0.53 if action == "block" else 1))
        if 0 < p < 1:
            s.dot(x, y, 21, W)
            s.dot(x, y, 15, c[a] if p < 0.6 else c[d])
            if action == "split":
                s.dot(x + 29, y - 19, 13, c[a])
        if action == "block" and p == 1:
            s.dot(x, y, 24, BG)
            for sign in (1, -1):
                s.line(x - 16, y - 16 * sign, x + 16, y + 16 * sign, R, 6)
    s.txt(360, 988, b["payload"], 30, M, 1, 535)
    s.txt(360, 1052, b["consequence"], 37, c[d], 1, 597, smooth((p - 0.58) / 0.42))


def hydrology(plan):
    """Match an existing set of objects to physical processes named in the narration."""
    if plan.get("kind") != "composition":
        return
    lookup = {g["label"].lower(): i for i, g in enumerate(plan["objects"])}
    if set(lookup) != {"puddle", "vapor", "cloud", "rain"}:
        return
    for key, x, y in [
        ("puddle", 360, 799),
        ("vapor", 162, 580),
        ("cloud", 360, 345),
        ("rain", 558, 580),
    ]:
        plan["objects"][lookup[key]]["position"] = [x, y]
    for b in plan["beats"]:
        line = b["say"].lower()
        if "shrinks" in line:
            rule = (
                "puddle",
                "vapor",
                "route",
                "Change of state",
                "Liquid to gas",
                "Still water",
                "shrinks",
            )
        elif "fills" in line:
            rule = (
                "rain",
                "puddle",
                "route",
                "Runoff",
                "Rain reaches the ground",
                "Puddles and rivers",
                "fills",
            )
        elif "as rain" in line:
            rule = (
                "cloud",
                "rain",
                "route",
                "Rainfall",
                "Drops grow",
                "Rain falls",
                "rain",
            )
        elif "visible" in line and "cloud" in line:
            rule = (
                "cloud",
                "cloud",
                "zoom",
                "Tiny droplets",
                "Liquid water",
                "Clouds become visible",
                "visible",
            )
        elif "condens" in line:
            rule = (
                "vapor",
                "cloud",
                "transform",
                "Condensation",
                "Moist air cools",
                "Liquid droplets",
                "droplets",
            )
        elif "vapor" in line:
            rule = (
                "vapor",
                "vapor",
                "zoom",
                "Water vapor",
                "Gas",
                "Invisible in air",
                "vapor",
            )
        elif "escape" in line:
            rule = (
                "puddle",
                "vapor",
                "route",
                "Evaporation",
                "Sunlight warms water",
                "Molecules enter the air",
                "air",
            )
        else:
            continue
        a, d, action, label, payload, result, cue = rule
        b.update(
            origin=lookup[a],
            destination=lookup[d],
            action=action,
            label=label,
            payload=payload,
            consequence=result,
            cue=cue,
            motion=f"{action} · {a} to {d} · {result}",
        )
