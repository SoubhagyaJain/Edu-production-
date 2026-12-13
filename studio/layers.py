"""Compile bounded drawing recipes to ordinary, inspectable vector tracks."""

from itertools import pairwise
from math import cos, dist, radians, sin

from .art import BG, C, W
from .measure import ROOT, read


def die(face, color):
    """One 63-unit face, with pips laid out in local coordinates."""
    corners = [(-16, -16), (16, 16), (-16, 16), (16, -16)]
    dots = corners[: min(4, face - face % 2)]
    if face % 2:
        dots.insert(len(dots) // 2 if face == 3 else len(dots), (0, 0))
    if face == 6:
        dots.extend([(-16, 0), (16, 0)])
    return [{"shape": "box", "color": color, "size": 63}] + [
        {"shape": "circle", "size": 5.8, "color": BG, "xy": xy} for xy in dots
    ]


def parts(art, assets):
    if isinstance(art, str):
        if art not in assets:
            raise ValueError("Unknown asset " + art)
        return assets[art]
    if "die" in art:
        return die(int(art["die"]), art["color"])
    return [art]


def reveal(spec, delay=0):
    at = spec["at"]
    offset = spec.get("offset", 0) + delay
    keys = [
        {"at": at, "offset": offset, "alpha": 0, "scale": 0.7},
        {
            "at": at,
            "offset": offset + spec.get("duration", 0.4),
            "alpha": 1,
            "scale": 1,
        },
    ]
    if "until" in spec:
        keys.extend(
            [
                {"at": spec["until"], "offset": -0.4},
                {"at": spec["until"], "offset": -0.04, "alpha": 0},
            ]
        )
    return keys


def transform(keys, origin, local, delay=0):
    """Bake child offsets at the authored poses, then use normal track easing."""
    x = y = angle = 0
    scale = 1
    u, v = local
    result = []
    for key in keys:
        x, y = key.get("x", x), key.get("y", y)
        angle, scale = key.get("angle", angle), key.get("scale", scale)
        c, s = cos(radians(angle)), sin(radians(angle))
        result.append(
            dict(
                key,
                offset=key.get("offset", 0) + delay,
                x=origin[0] + x + scale * (u * c - v * s),
                y=origin[1] + y + scale * (u * s + v * c),
            )
        )
    return result


def group(spec, assets, keys, origin=(0, 0), delay=0):
    for part in parts(spec["art"], assets):
        style = {k: v for k, v in part.items() if k != "xy"}
        yield dict(
            style,
            keys=transform(keys, origin, part.get("xy", (0, 0)), delay),
            ease=spec.get("ease", "smooth"),
        )


def place(spec, assets):
    if "keys" in spec and {"offset", "duration", "until"} & spec.keys():
        raise ValueError("Use reveal options only with at, or specify keys")
    keys = spec["keys"] if "keys" in spec else reveal(spec)
    repeat = spec.get("repeat", {})
    count = int(repeat.get("count", 1))
    sequence = spec["art"]
    if isinstance(sequence, list) and len(sequence) != count:
        raise ValueError("Supply one art entry per repetition")
    columns = int(repeat.get("columns", count))
    if ("columns" in repeat) != ("rowStep" in repeat):
        raise ValueError("Use columns and rowStep together")
    x, y = spec.get("xy", (0, 0))
    dx, dy = repeat.get("step", (0, 0))
    rx, ry = repeat.get("rowStep", (0, 0))
    for i in range(count):
        r, c = divmod(i, columns)
        origin = x + c * dx + r * rx, y + c * dy + r * ry
        item = dict(spec, art=sequence[i]) if isinstance(sequence, list) else spec
        yield from group(item, assets, keys, origin, i * repeat.get("stagger", 0))


def table(spec, assets):
    """Reveal a data matrix or generate an arithmetic table by row and column."""
    rows, cols = int(spec["rows"]), int(spec["cols"])
    values = spec["values"]
    if isinstance(values, list) and (
        len(values) != rows or any(len(row) != cols for row in values)
    ):
        raise ValueError("Matrix dimensions do not match rows and cols")
    x, y = spec["xy"]
    dx, dy = spec["step"]
    first_row, first_col = spec.get("first", (1, 1))
    row_delay, col_delay = spec.get("stagger", (0, 0))
    font = spec.get("fontSize", 36)
    for r in range(rows):
        for c in range(cols):
            a, b = first_row + r, first_col + c
            if isinstance(values, list):
                value = values[r][c]
            else:
                value = str(a + b if values == "sum" else a * b)
            center = x + c * dx, y + r * dy
            keys = reveal(spec, row_delay * r + col_delay * c)
            yield {
                "shape": "box",
                "size": spec.get("size", 76),
                "color": spec.get("tile", "#293747"),
                "keys": transform(keys, center, (0, 0)),
            }
            yield {
                "shape": "text",
                "text": value,
                "size": font,
                "color": spec.get("color", W),
                "keys": transform(keys, (center[0], center[1] + font / 3), (0, 0)),
            }


def labels(spec, assets):
    lines = spec["lines"]
    for i, line in enumerate(lines):
        timing = line.copy()
        if i + 1 < len(lines):
            timing.setdefault("until", lines[i + 1]["at"].split(".")[0] + ".start")
        yield {
            "shape": "text",
            "text": line["text"],
            "size": spec.get("size", 39),
            "color": line.get("color", spec.get("color", W)),
            "keys": transform(reveal(timing), spec.get("xy", (360, 997)), (0, 0)),
        }


def trace(spec, assets):
    b = spec["beat"]
    keys = [
        {"at": b + ".start", "progress": 0, "alpha": 0},
        {"at": b + ".start", "offset": spec.get("fade", 0.4), "alpha": 1},
        {"at": b + ".land", "offset": -spec.get("lead", 0.4), "progress": 1},
        {"at": b + ".end", "offset": -0.15, "alpha": 0},
    ]
    for path in spec["paths"]:
        yield dict(path, shape="line", stroke=spec.get("stroke", 5), keys=keys)


def transfer(spec, assets):
    """Carry a persistent group along a polyline and draw its trail in sync."""
    points = spec["points"]
    distance = [0]
    for a, b in pairwise(points):
        if a == b:
            raise ValueError("Consecutive transfer positions must differ")
        distance.append(distance[-1] + dist(a, b))
    duration = spec.get("duration", 1.15)
    ease = spec.get("ease", "linear")
    trail, motion = [], []
    for i, (x, y) in enumerate(points):
        offset = spec.get("offset", 0) - duration * (1 - distance[i] / distance[-1])
        key = {"at": spec["at"], "offset": offset}
        trail.append(dict(key, progress=i / (len(points) - 1)))
        motion.append(dict(key, x=x, y=y))
    yield {
        "shape": "line",
        "points": points,
        "keys": trail,
        "ease": ease,
        "color": spec.get("color", C),
        "stroke": spec.get("stroke", 4),
    }
    yield from group(dict(spec, ease=ease), assets, motion)


def pulse(spec, assets):
    """Visit selected positions without drawing a pointer between them."""
    rise, hold, end = spec.get("envelope", (0.07, 0.28, 0.36))
    step = spec.get("stagger", 0.38)
    if "peaks" in spec and len(spec["peaks"]) != len(spec["positions"]):
        raise ValueError("Supply one peak per pulse")
    keys = []
    for i, (x, y) in enumerate(spec["positions"]):
        start = spec.get("offset", 0) + i * step
        peak = spec["peaks"][i] if "peaks" in spec else rise
        if not 0 < peak < hold < end or (i and step <= end):
            raise ValueError("Pulse times must increase without overlap")
        for dt, alpha in [(0, 0), (peak, 1), (hold, 1), (end, 0)]:
            keys.append(
                {"at": spec["at"], "offset": start + dt, "x": x, "y": y, "alpha": alpha}
            )
    yield from group(spec, assets, keys)


GENERATORS = {
    "place": place,
    "table": table,
    "labels": labels,
    "trace": trace,
    "transfer": transfer,
    "pulse": pulse,
}


def expand(plan):
    """Called after source schema validation. Never mutate or load code from a plan."""
    shared = read(ROOT / "library/assets.json")
    custom = plan.get("symbols", {})
    if shared.keys() & custom.keys():
        raise ValueError(
            "Project assets must have unique names distinct from shared assets"
        )
    assets = {**shared, **custom}
    result = {k: v for k, v in plan.items() if k not in ("layers", "symbols")}
    tracks = []
    ids = set()
    overlays = plan.get("tracks", [])
    for layer in plan["layers"]:
        name = layer["id"]
        if name in ids:
            raise ValueError("Duplicate layer ID " + name)
        ids.add(name)
        for i, track in enumerate(GENERATORS[layer["op"]](layer, assets)):
            if len(tracks) + len(overlays) >= 150:
                raise ValueError("Expanded drawing exceeds 150 tracks at " + name)
            if "when" in layer:
                track["when"] = layer["when"]
            tracks.append(dict(track, id=name if i == 0 else f"{name}_{i}"))
    result["tracks"] = tracks + overlays
    return result
