"""Small, time-addressable tools for directing vector shots on a Stage."""

from contextlib import contextmanager
from math import cos, radians, sin

import skia as sk

from .art import W, clamp, color, font, lerp, smooth


@contextmanager
def layer(s, x=0, y=0, scale=1, angle=0, opacity=1):
    """Isolate the coordinates and opacity of a group of overlapping shapes."""
    c = s.c
    if opacity < 1:
        c.saveLayerAlpha(None, round(255 * clamp(opacity)))
    else:
        c.save()
    try:
        c.translate(x, y)
        c.rotate(angle)
        c.scale(scale, scale)
        yield
    finally:
        c.restore()


@contextmanager
def aperture(s, x, y, w, h, radius=0):
    """Clip a moving illustration without changing its own coordinate system."""
    c = s.c
    c.save()
    try:
        rect = sk.Rect.MakeXYWH(x, y, w, h)
        if radius:
            c.clipRRect(sk.RRect.MakeRectXY(rect, radius, radius), True)
        else:
            c.clipRect(rect)
        yield
    finally:
        c.restore()


def spin_exposure(s, draw, center, travel, radius):
    """Average 51 equally weighted poses of an isolated subject about the origin.

    Each pose contributes 5/255 premultiplied color and alpha. Adding on clear
    keeps the stationary background visible between partially covered samples.
    """
    c = s.c
    bounds = sk.Rect.MakeXYWH(-radius, -radius, 2 * radius, 2 * radius)
    sample = sk.Paint(Alphaf=5 / 255, BlendMode=sk.BlendMode.kPlus)
    c.saveLayer(bounds, None)
    try:
        for i in range(51):
            c.saveLayer(bounds, sample)
            try:
                c.rotate(center + travel * ((i + 0.5) / 51 - 0.5))
                draw(s)
            finally:
                c.restore()
    finally:
        c.restore()


def wash(s, bounds, colors, horizontal=False):
    x, y, w, h = bounds
    end = (x + w, y) if horizontal else (x, y + h)
    paint = sk.Paint(AntiAlias=True)
    paint.setShader(
        sk.GradientShader.MakeLinear([(x, y), end], [color(c) for c in colors])
    )
    s.c.drawRect(sk.Rect.MakeXYWH(x, y, w, h), paint)


def arc(s, x, y, r, start, sweep, c, width=3, a=1):
    if sweep:
        s.c.drawArc(
            sk.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r),
            start,
            sweep,
            False,
            s.paint(c, width, a),
        )


def polar(r, degrees):
    theta = radians(degrees)
    return r * cos(theta), r * sin(theta)


def phrase(s, y, runs, size, progress=1, limit=624, face=1):
    """Slide words out of a baseline mask. Center on the final width throughout."""
    lengths = [font(size, face).measureText(word) for word, _ in runs]
    gap = size * 0.245
    total = sum(lengths) + gap * (len(runs) - 1)
    k = min(1, limit / total)
    x = 360 - total * k / 2
    with aperture(s, 12, y - size, 696, size * 1.25):
        for i, ((word, ink), width) in enumerate(zip(runs, lengths)):
            p = smooth(progress * (1 + 0.23 * (len(runs) - 1)) - i * 0.23)
            s.txt(x, y + (1 - p) * size, word, size * k, ink, face, limit, p, anchor=0)
            x += (width + gap) * k


def leader(s, points, p, c=W, width=3):
    """Draw a cubic annotation from the label to its precise subject."""
    path = sk.Path()
    path.moveTo(*points[0])
    path.cubicTo(*points[1], *points[2], *points[3])
    measure = sk.PathMeasure(path, False)
    length = measure.getLength() * clamp(p)
    if length < 1:
        return
    segment = sk.Path()
    measure.getSegment(0, length, segment, True)
    s.c.drawPath(segment, s.paint(c, width))
    (x, y), (u, v) = measure.getPosTan(length)
    for sign in (-1, 1):
        s.line(x, y, x - 13 * u + sign * 6 * v, y - 13 * v - sign * 6 * u, c, width)


def iris(s, x, y, radius, p, ink):
    """Overlapping mechanical leaves close around a circular view."""
    if p <= 0:
        return
    r = radius * (1 - smooth(p))
    with layer(s, x, y, angle=lerp(-24, 16, p)):
        seams = []
        for j in range(9):
            a = j * 40
            path = [
                polar(r, a),
                polar(r, a + 40),
                polar(radius * 2.5, a + 92),
                polar(radius * 2.5, a + 51),
            ]
            s.path(path, (ink, "#1d2b3b", "#253748")[j % 3], 0, 1, True)
            seams.append([path[1], path[2]])
        for edge in seams:
            s.path(edge, "#87a2b4", 2, 0.9)
        s.dot(0, 0, r + 49, "#658195", 3)
        s.dot(0, 0, r + 59, "#314861", 6)
        if p >= 1:
            s.dot(0, 0, 3, ink)
