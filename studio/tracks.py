"""Persistent vector tracks. Keys inherit state and use measured word or beat times."""

from bisect import bisect_left

from .art import C, W, cue_time, keyframes


def resolve_keys(marks, track):
    state = {"x": 0, "y": 0, "angle": 0, "scale": 1, "alpha": 1, "progress": 1}
    keys = []
    for k in track["keys"]:
        beat, marker = k["at"].split(".")
        t = cue_time(marks[beat], marker.lower(), strict=True) + k.get("offset", 0)
        if keys and t <= keys[-1][0]:
            raise ValueError("Key order or duplicate timestamp in " + track["id"])
        state.update({name: k[name] for name in state if name in k})
        keys.append((t, *state.values()))
    return keys


def resolve(story, timeline):
    marks = {beat["id"]: beat for beat in timeline}
    return [
        (
            {k: v for k, v in track.items() if k not in ("keys", "id")},
            resolve_keys(marks, track),
        )
        for track in story["tracks"]
    ]


def visible_window(tracks, first, last):
    """Keep the interpolation endpoints and inherited poses for this frame range."""
    for style, keys in tracks:
        left = max(0, bisect_left(keys, (first,)) - 1)
        right = bisect_left(keys, (last,)) + 1
        window = keys[left:right]
        # A camera transforms other layers even when its own alpha is zero.
        if style["shape"] != "camera" and all(k[5] == 0 for k in window):
            continue
        # An object held before its first key or after its last key no longer
        # depends on when it reached that pose.
        yield style, window if len(window) > 1 else window[0][1:]


def held_until(tracks, t):
    """Last safe time to repeat this pose within one beat, including the camera."""
    end = float("inf")
    for _, keys in tracks:
        if len(keys) == 1 or t > keys[-1][0]:
            continue
        # At a key boundary evaluate the incoming interpolation exactly once.
        i = bisect_left(keys, (t,))
        if i and keys[i - 1][1:] != keys[i][1:]:
            return t
        end = min(end, keys[i][0])
    return end


def draw(s, tracks=None, state=None):
    s.heading(C)
    if tracks is None:
        tracks = resolve(s.plan, s.tl)
    for cam, keys in tracks:
        if cam["shape"] == "camera":
            x, y, _, scale, _, _ = keyframes(s.t, keys, cam.get("ease", "smooth"))
            s.camera(x, y, scale)
    for track, keys in tracks:
        shape = track["shape"]
        if shape == "camera":
            continue
        if "when" in track and any(
            state[field][0] != expected for field, expected in track["when"].items()
        ):
            continue
        x, y, angle, scale, a, p = keyframes(s.t, keys, track.get("ease", "smooth"))
        if a <= 0:
            continue
        col = track.get("color", W)
        size = track.get("size", 32)
        pts = track.get("points", [])
        sw = track.get("stroke", 0)
        s.c.save()
        s.c.translate(x, y)
        s.c.rotate(angle)
        s.c.scale(scale, scale)
        if shape == "circle":
            s.dot(0, 0, size, col, sw, a)
        elif shape == "orb":
            if a < 1:
                s.c.saveLayerAlpha(None, round(a * 255))
            s.orb(0, 0, size, col)
            if a < 1:
                s.c.restore()
        elif shape == "box":
            h = track.get("height", size)
            s.box(
                -size / 2,
                -h / 2,
                size,
                h,
                None if sw else col,
                8,
                col if sw else None,
                sw,
                a,
            )
        elif shape == "line":
            s.trace(pts, p, col, sw or 4, a)
        elif shape == "polygon":
            s.path(pts, col, sw, a, True)
        elif shape == "arrow":
            (u, v), (r, b) = pts
            if p:
                s.arrow(u, v, u + (r - u) * p, v + (b - v) * p, col, sw or 4, a)
        elif shape == "text":
            s.txt(0, 0, track["text"], size, col, 1, a=a)
        s.c.restore()
