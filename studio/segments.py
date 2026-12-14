"""Scene-local dependencies for deterministic, seekable image sequences."""

import hashlib
import json
import math
import shutil
from pathlib import Path

import skia

from . import compose, interactions
from .art import DESIGN
from .measure import ROOT, digest
from .tracks import visible_window


def fingerprint(data):
    wire = json.dumps(
        data, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode()
    return hashlib.sha256(wire).hexdigest()


def environment(story, fps):
    """Settings and code that could change the pixels or encoded bitstream."""
    kind = story["kind"]
    module = {"drawing": "tracks", "composition": "compose"}.get(kind, "scenes")
    code = [ROOT / "studio" / (name + ".py") for name in ("render", "art", module)]
    if "interactions" in story:
        code.append(ROOT / "studio/interactions.py")
    if kind == "shutter":
        code.extend(ROOT / "studio" / name for name in ("shutter.py", "cinema.py"))
    if kind == "riemann":
        code.extend(ROOT / "studio" / name for name in ("riemann.py", "cinema.py"))
    fonts = sorted((ROOT / "library/fonts").glob("*/*.ttf"))
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("FFmpeg is required for rendering")
    return fingerprint(
        [
            kind,
            story.get("style", "ink"),
            story.get("width", 1080),
            story.get("aspect", "9:16"),
            fps,
            DESIGN,
            list(DESIGN["palette"].values()),
            skia.__version__,
            [digest(p) for p in code + fonts],
            digest(Path(ffmpeg)),
        ]
    )


def scene_inputs(story, tl, i, resolved, first, last):
    """Exclude audio, editorial notes and invisible tracks from video-only keys."""
    b = story["beats"][i]
    t = tl[i]
    common = [
        b["label"],
        t["start"],
        t["end"],
        i == 0,
        story.get("adjustments", {}).get(b["id"], {}),
    ]
    if story["kind"] == "drawing":
        if "interactions" in story:
            spec = story["interactions"]
            events = interactions.schedule(spec, tl)
            common.extend(
                [
                    spec["fields"],
                    interactions.window(spec["fields"], events, first, last),
                ]
            )
        return common, list(visible_window(resolved, first, last))
    if story["kind"] == "composition":
        fields = ("origin", "destination", "action", "payload", "consequence", "level")
        return (
            common,
            t["marks"]["land"],
            story["objects"],
            story["layout"],
            compose.prior_state(story, i),
            [b.get(k) for k in fields],
        )
    # Specialized simulations can consult any word, including in future beats.
    timing = [
        (
            item["id"],
            item["start"],
            item["end"],
            item["marks"],
            [(word["word"], word["start"]) for word in item["words"]],
        )
        for item in tl
    ]
    return common, i, timing


def cuts(story, tl, total, fps, resolved):
    base = environment(story, fps)
    # Match Stage's beat selection even at floating-point boundaries.
    edges = [math.ceil((b["start"] - 1e-7) * fps) for b in tl] + [
        math.ceil(total * fps)
    ]
    for i, beat in enumerate(tl):
        start, end = edges[i : i + 2]
        if start >= end:
            raise ValueError("No frames for " + beat["id"])
        inputs = scene_inputs(story, tl, i, resolved, start / fps, (end - 1) / fps)
        signature = fingerprint([base, start, end, inputs])
        yield beat["id"], start, end, signature


def intact(file):
    checksum = file.with_suffix(".sha256")
    return (
        file.is_file()
        and checksum.is_file()
        and checksum.stat().st_size == 64
        and checksum.read_bytes() == digest(file).encode("ascii")
    )
