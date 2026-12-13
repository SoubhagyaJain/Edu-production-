"""Deterministic frame evaluation, editable SVGs and content-addressed H.264 segments."""

import math
import subprocess
import time

import numpy as np
import skia as sk
from PIL import Image, ImageDraw

from . import interactions, scenes, segments, tracks
from .art import DESIGN, HEADING_SECONDS, Stage
from .director import validate_story
from .measure import digest, save

FPS = 30


def dims(width, ratio):
    return {
        "9:16": (width, round(width * 16 / 9 / 2) * 2),
        "16:9": (round(width * 16 / 9 / 2) * 2, width),
        "1:1": (width, width),
    }[ratio]


def paint(c, story, timeline, t, ratio, audit=False, resolved=None):
    s = Stage(c, story, timeline, t, ratio, audit)
    if story["kind"] == "drawing":
        state, active = {}, ()
        if "interactions" in story:
            state, active = interactions.window(
                story["interactions"]["fields"], story["_scheduled"], t, t
            )
        c.save()
        tracks.draw(s, resolved, state)
        c.restore()
        if "interactions" in story:
            interactions.draw(s, state, active)
    elif story["kind"] == "composition":
        from .compose import draw

        draw(s)
    else:
        from .lessons import LESSONS

        if story["kind"] not in LESSONS:
            raise ValueError("Unknown instrument")
        getattr(scenes, story["kind"])(s)
    return s.end()


def prepare_drawing(story, timeline):
    if "layers" in story:
        story = validate_story(story)
    if "interactions" in story:
        story = dict(
            story, _scheduled=interactions.schedule(story["interactions"], timeline)
        )
    resolved = tracks.resolve(story, timeline) if story["kind"] == "drawing" else None
    return story, resolved


def canvas(story, timeline, width, resolved=None):
    if resolved is None:
        story, resolved = prepare_drawing(story, timeline)
    ratio = story.get("aspect", "9:16")
    w, h = dims(width, ratio)
    pixels = np.zeros((h, w, 4), np.uint8)
    surf = sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(w, h), pixels)

    def frame(t, audit=False):
        c = surf.getCanvas()
        c.save()
        c.scale(
            width / (720 if ratio == "9:16" else 1060),
            width / (720 if ratio == "9:16" else 1060),
        )
        labels = paint(c, story, timeline, t, ratio, audit, resolved)
        c.restore()
        return pixels, labels

    return frame


def svg(dest, story, tl, t, resolved=None):
    if resolved is None:
        story, resolved = prepare_drawing(story, tl)
    ratio = story.get("aspect", "9:16")
    w, h = dims(720 if ratio == "9:16" else 1060, ratio)
    stream = sk.FILEWStream(str(dest))
    c = sk.SVGCanvas.Make(sk.Rect.MakeWH(w, h), stream)
    paint(c, story, tl, t, ratio, resolved=resolved)
    del c
    stream.flush()


def board(project, story, tl):
    story, resolved = prepare_drawing(story, tl)
    out = project / "build"
    ratio = story.get("aspect", "9:16")
    art = project / "art"
    art.mkdir(exist_ok=True)
    motion = out / "motion"
    motion.mkdir(exist_ok=True)
    frame = canvas(story, tl, 360, resolved)
    w, h = dims(180, ratio)
    board = Image.new(
        "RGB", ((w + 6) * 5, (h + 24) * math.ceil(len(tl) / 5)), "#262c36"
    )
    pen = ImageDraw.Draw(board)
    problems = []
    for i, b in enumerate(tl):
        row = Image.new("RGB", (5 * w, h))
        svg(art / (b["id"] + ".svg"), story, tl, b["end"] - 0.04, resolved)
        for j, t in enumerate(
            (
                b["start"] + 0.01,
                (b["start"] + b["end"]) / 2,
                max(b["start"], b["marks"]["land"] - 0.2),
                b["marks"]["land"] + 0.07,
                b["end"] - 0.05,
            )
        ):
            pix, labels = frame(t, True)
            im = Image.fromarray(pix[:, :, 2::-1]).resize(
                (w, h), Image.Resampling.LANCZOS
            )
            row.paste(im, (j * w, 0))
            for n, (text, size, (x, y, u, v)) in enumerate(labels):
                risk = None
                if size < DESIGN["rules"]["min_label_px720"]:
                    risk = "small text"
                if min(x, y, 4 * w - u, 4 * h - v) < 12:
                    risk = "edge"
                for text2, _, (x2, y2, u2, v2) in labels[:n]:
                    if min(u, u2) - max(x, x2) > 5 and min(v, v2) - max(y, y2) > 4:
                        risk = "overlap with " + text2
                if risk:
                    problems.append([b["id"], round(t, 2), text, risk])
        pos = ((i % 5) * (w + 6), (i // 5) * (h + 24))
        board.paste(im, pos)
        pen.text(
            (pos[0] + 3, pos[1] + h + 3), f"{b['start']:.1f}   {b['id']}", fill="white"
        )
        row.save(motion / (b["id"] + ".jpg"), quality=94)
    board.save(out / "board.png")
    save(out / "layout.json", problems)
    print(
        project.name,
        "board",
        len(problems),
        "layout warnings",
        ascii(problems[:4]),
        flush=True,
    )
    return problems


def segment_frames(frame, story, beat, resolved, start, end):
    """Reuse the raster only during exact vector holds. Emit every output frame."""
    reusable = (
        resolved is not None
        and "interactions" not in story
        and not story.get("adjustments", {}).get(beat["id"], {}).get("emphasis")
    )
    settled = beat["start"] + (HEADING_SECONDS if start else 0)
    until = -1
    for n in range(start, end):
        t = n / FPS
        if t > until:
            pixels, _ = frame(t)
            if reusable and t >= settled:
                until = tracks.held_until(resolved, t)
        yield pixels


def encode(project, story, tl, total, forced=()):
    story, resolved = prepare_drawing(story, tl)
    out = project / "build"
    cache = out / ".segments"
    cache.mkdir(exist_ok=True)
    width = story.get("width", 1080)
    ratio = story.get("aspect", "9:16")
    w, h = dims(width, ratio)
    frame = canvas(story, tl, width, resolved)
    lines = []
    rebuilt = []
    stats = []
    for beat, (key, start, end, signature) in zip(
        tl, segments.cuts(story, tl, total, FPS, resolved), strict=True
    ):
        file = cache / f"{key}-{signature}.mp4"
        lines.append("file '" + file.name + "'")
        hit = key not in forced and segments.intact(file)
        stats.append(
            {"id": key, "file": file.name, "frames": end - start, "reused": hit}
        )
        if hit:
            continue
        began = time.perf_counter()
        temp = file.with_suffix(".tmp.mp4")
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pixel_format",
            "bgra",
            "-video_size",
            f"{w}x{h}",
            "-framerate",
            str(FPS),
            "-i",
            "pipe:0",
            "-an",
            "-filter_threads",
            "2",
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            "-bf",
            "0",
            "-video_track_timescale",
            "30000",
            temp,
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for pixels in segment_frames(frame, story, beat, resolved, start, end):
                enc.stdin.write(memoryview(pixels))
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError("Video encoder failed")
        temp.replace(file)
        file.with_suffix(".sha256").write_bytes(digest(file).encode("ascii"))
        stats[-1]["encode_seconds"] = round(time.perf_counter() - began, 3)
        rebuilt.append(key)
    (cache / "cuts.txt").write_text("\n".join(lines) + "\n", "ascii")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "concat",
        "-safe",
        "1",
        "-i",
        cache / "cuts.txt",
    ]
    voice = story.get("voice") != "silent"
    if voice:
        cmd += ["-i", out / "mix.wav"]
    cmd += ["-i", out / "captions.srt", "-map", "0:v", "-c:v", "copy"]
    if voice:
        cmd += [
            "-map",
            "1:a",
            "-af",
            f"loudnorm=I=-19.2:TP=-2:LRA=6,aresample=48000,apad,atrim=end={total:.6f}",
            "-ar",
            "48000",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
        ]
    cmd += [
        "-map",
        f"{2 if voice else 1}:s",
        "-c:s",
        "mov_text",
        "-disposition:s:0",
        "default",
        "-movflags",
        "+faststart",
        out / "mux.mp4",
    ]
    subprocess.run(cmd, check=True)
    (out / "mux.mp4").replace(out / "video.mp4")
    save(out / "segments.json", stats)
    save(
        out / "manifest.json",
        {
            "story": digest(project / "story.json"),
            "video": digest(out / "video.mp4"),
            "timeline": digest(out / "timeline.json"),
            "captions": digest(out / "captions.srt"),
            "drawing": segments.fingerprint(story.get("tracks")),
        },
    )
    print(project.name, "encoded", rebuilt, flush=True)
    return rebuilt
