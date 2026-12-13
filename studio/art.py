"""Time-addressable drawing primitives. No application state or code in a plan."""

from functools import lru_cache
from itertools import pairwise
from math import atan2, cos, hypot, sin

import skia as sk

from .measure import ROOT, read

DESIGN = read(ROOT / "benchmarks/v1/direction.json")
BG, W, M, C, G, R, Y, V = DESIGN["palette"].values()
D = "#40495b"
P = "#181e29"
HEADING_SECONDS = 0.26


def clamp(t):
    return min(1, max(0, t))


def smooth(t):
    p = clamp(t)
    return p * p * (3 - 2 * p)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def motion_path(points, t):
    lengths = [hypot(x - u, y - v) for (x, y), (u, v) in pairwise(points)]
    left = clamp(t) * sum(lengths)
    for (a, b), length in zip(pairwise(points), lengths):
        if left <= length and length:
            return mix(a, b, left / length)
        left -= length
    return points[-1]


def keyframes(t, keys, ease="smooth"):
    if t <= keys[0][0]:
        return keys[0][1:]
    for a, b in pairwise(keys):
        if t <= b[0]:
            p = (t - a[0]) / (b[0] - a[0])
            return mix(a[1:], b[1:], smooth(p) if ease == "smooth" else p)
    return keys[-1][1:]


def cue_time(beat, what, *, strict=False):
    if what in ("start", "end"):
        return beat[what]
    if what != "land":
        for word in beat["words"]:
            if word["word"] == what:
                return word["start"]
        if strict:
            raise ValueError(f"Missing measured word {beat['id']}.{what}")
    return beat["marks"]["land"]


@lru_cache(4096)
def color(c, alpha=255):
    return (alpha << 24) + int(c[1:], 16)


@lru_cache(2000)
def brush(c, width=0, a=255, dash=False):
    p = sk.Paint(Color=color(c, a), AntiAlias=True)
    if width:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if dash:
        p.setPathEffect(sk.DashPathEffect.Make([9, 10], 0))
    return p


@lru_cache(500)
def font(size, face):
    path = (
        ROOT
        / "library/fonts"
        / [
            "lato/Lato-Bold.ttf",
            "lato/Lato-Black.ttf",
            "marker/PermanentMarker-Regular.ttf",
        ][face]
    )
    f = sk.Font(sk.Typeface.MakeFromFile(str(path)), size)
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    f.setHinting(sk.FontHinting.kNone)
    return f


class Stage:
    def __init__(self, canvas, story, tl, t, ratio="9:16", audit=False):
        self.c = canvas
        self.t = t
        self.plan = story
        self.tl = tl
        self.index = max(i for i, b in enumerate(tl) if b["start"] <= t + 1e-7)
        self.beat = story["beats"][self.index]
        self.id = self.beat["id"]
        self.marks = {b["id"]: b for b in tl}
        self.repair = story.get("adjustments", {}).get(self.id, {})
        self.w, self.h = {
            "9:16": (720, 1280),
            "1:1": (1060, 1060),
            "16:9": (1884, 1060),
        }[ratio]
        self.audit = audit
        self.labels = []
        self.light = story.get("style") == "paper"
        self.bg = "#fff9ec" if self.light else BG
        self.c.clear(color(self.bg))
        self.c.translate((self.w - 720) / 2, (self.h - 1280) / 2)
        self.origin = self.c.getTotalMatrix().getScaleX()
        self.offset = ((self.w - 720) / 2, (self.h - 1280) / 2)
        self.c.save()

    def col(self, c):
        if self.light:
            return {
                BG: self.bg,
                W: "#21273a",
                D: "#bbc4c9",
                P: "#e5e6e1",
                M: "#455061",
                C: "#007a95",
                G: "#12795d",
                R: "#c04038",
                V: "#6741ac",
                Y: "#ac5a00",
            }.get(c, c)
        return c

    def paint(self, c, width=0, a=1, dash=False):
        return brush(self.col(c), width, round(255 * clamp(a)), dash)

    def at(self, k, what="land"):
        return cue_time(self.marks[k], what)

    def p(self, k, d=1.0, offset=0, what="land", linear=False):
        end = self.at(k, what) + offset
        start = max(self.at(k, "start"), end - d)
        return (clamp if linear else smooth)((self.t - start) / max(0.001, end - start))

    def since(self, k, delay=0, d=0.5):
        return smooth((self.t - self.at(k, "start") - delay) / d)

    def prog(self):
        e = self.tl[self.index]
        return clamp((self.t - e["start"]) / (e["end"] - e["start"]))

    def pulse(self, k, d=0.55, what="land"):
        return max(0, 1 - abs(self.t - self.at(k, what)) / d)

    def camera(self, x=360, y=620, zoom=1):
        self.c.translate(360, 620)
        self.c.scale(zoom, zoom)
        self.c.translate(-x, -y)

    def box(self, x, y, w, h, fill=P, r=14, stroke=None, sw=2, a=1, dash=False):
        rect = sk.Rect.MakeXYWH(x, y, w, h)
        if fill:
            self.c.drawRoundRect(rect, r, r, self.paint(fill, 0, a))
        if stroke:
            self.c.drawRoundRect(rect, r, r, self.paint(stroke, sw, a, dash))

    def dot(self, x, y, r, c=W, sw=0, a=1):
        if r > 0:
            self.c.drawCircle(x, y, r, self.paint(c, sw, a))

    def orb(self, x, y, r, c):
        p = sk.Paint(AntiAlias=True)
        p.setShader(
            sk.GradientShader.MakeRadial(
                (x - 0.36 * r, y - 0.45 * r),
                1.65 * r,
                [color("#fffbe3"), color(self.col(c)), color("#111626")],
                [0, 0.29, 1],
            )
        )
        self.c.drawCircle(x, y, r, p)
        self.dot(x, y, r, c, 1.6)

    def ring(self, x, y, r, k, c=Y):
        t = (self.t - self.at(k)) / 0.52
        if 0 <= t < 1:
            self.dot(x, y, r + 24 * smooth(t), c, 3, 1 - t)

    def path(self, pts, c=W, sw=3, a=1, close=False, dash=False):
        if len(pts) < 2:
            return
        path = sk.Path()
        path.moveTo(*pts[0])
        for xy in pts[1:]:
            path.lineTo(*xy)
        if close:
            path.close()
        self.c.drawPath(path, self.paint(c, sw, a, dash))

    def trace(self, pts, p, c=W, sw=4, a=1):
        if p <= 0:
            return
        x = clamp(p) * (len(pts) - 1)
        i = int(x)
        self.path(
            pts[: i + 1]
            + ([mix(pts[i], pts[i + 1], x - i)] if i + 1 < len(pts) else []),
            c,
            sw,
            a,
        )

    def line(self, x, y, u, v, c=D, sw=3, a=1, dash=False):
        self.c.drawLine(x, y, u, v, self.paint(c, sw, a, dash))

    def arrow(self, x, y, u, v, c=W, sw=3, a=1, head=13):
        self.line(x, y, u, v, c, sw, a)
        theta = atan2(v - y, u - x)
        for d in [-0.52, 0.52]:
            self.line(
                u, v, u - head * cos(theta + d), v - head * sin(theta + d), c, sw, a
            )

    def txt(self, x, y, label, size=30, c=W, face=0, width=610, a=1, anchor=0.5):
        if a <= 0 or not label:
            return
        label = str(label)
        cap = width * self.repair.get("type_scale", 1)
        f = font(size, face)
        if f.measureText(label) > cap:
            size = round(size * cap / f.measureText(label), 1)
            f = font(size, face)
        length = f.measureText(label)
        x -= length * anchor
        self.c.drawString(label, x, y, f, self.paint(c, 0, a))
        if self.audit and a > 0.55:
            m = self.c.getTotalMatrix()
            bounds = m.mapRect(
                sk.Rect.MakeXYWH(x, y - 0.76 * size, length, 0.89 * size)
            )
            self.labels.append(
                (
                    label,
                    size,
                    tuple(
                        round(v / self.origin, 2)
                        for v in (
                            bounds.left(),
                            bounds.top(),
                            bounds.right(),
                            bounds.bottom(),
                        )
                    ),
                )
            )

    def heading(self, c=C):
        # Ink headings change in a reserved zone, without overlapping at cuts.
        b = self.tl[self.index]
        dt = self.t - b["start"]
        a = smooth((dt + 0.04) / HEADING_SECONDS) if self.index else 1
        self.txt(360, 214 + 6 * (1 - a), self.beat["label"], 49, c, 2, 602, a)

    def equation(self, items, y=977, size=47):
        spans = [font(size, 1).measureText(s) for s, c in items]
        k = min(1, 610 / (sum(spans) + 18 * (len(spans) - 1)))
        x = 360 - (sum(spans) + 18 * (len(spans) - 1)) * k / 2
        for (s, c), w in zip(items, spans):
            self.txt(x + w * k / 2, y, s, round(k * size, 2), c, 1)
            x += (w + 18) * k

    def end(self):
        self.c.restore()
        if self.repair.get("emphasis"):
            # Trace a pointer under the active conclusion on a flagged quiet beat.
            p = self.prog()
            if 0.05 < p < 0.95:
                self.trace(
                    [(251, 1028), (370, 1024), (469, 1029)],
                    smooth((p - 0.05) * 1.6),
                    Y,
                    4,
                    clamp((0.95 - p) * 6),
                )
        return self.labels
