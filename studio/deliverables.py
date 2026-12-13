"""Portable script, waveform and media checks for the local workflow."""

import re
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .measure import ROOT, read, runs, save


def write_script(project, measured):
    story = read(project / "story.json")
    timing = (
        {b["id"]: b for b in read(project / "build/timeline.json")} if measured else {}
    )
    beats = story["beats"]
    length = sum(len(b["say"].split()) for b in beats)
    lines = ["# " + story["title"], "", f"{length} words"]
    if measured:
        total = read(project / "build/timing.json")["seconds"]
        lines[2] += f" · {total:.2f} seconds including pauses and hold"
    for k in ("audience", "answer", "assumptions"):
        if story.get(k):
            lines.extend(["", "## " + k.title(), "", story[k]])
    lines.extend(["", "## Voiceover"])
    for b in beats:
        lines.extend(["", b["say"]])
    lines.extend(["", "## Direction"])
    for b in beats:
        t = timing.get(b["id"])
        cue = (
            f" · {t['start']:.2f}–{t['end']:.2f} s · cue at {t['marks']['land']:.2f} s"
            if t
            else ""
        )
        lines.extend(["", f"### {b['label']}{cue}", "", b["motion"]])
    for name in ("why_this_insight", "sources"):
        field = story.get(name)
        if field:
            lines.extend(["", "## " + name.replace("_", " ").capitalize(), ""])
            lines.extend(
                ["- " + item for item in field] if isinstance(field, list) else [field]
            )
    (project / "script.md").write_text("\n".join(lines) + "\n", encoding="utf8")


def waveform(out, timeline):
    with wave.open(str(out / "narration.wav"), "rb") as f:
        rate = f.getframerate()
        samples = (
            np.abs(np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float))
            / 32768
        )
    image = Image.new("RGB", (1000, 106 * len(timeline)), "#111923")
    pen = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(ROOT / "library/fonts/lato/Lato-Bold.ttf"), 17)
    for i, b in enumerate(timeline):
        y = 106 * i
        pen.text(
            (16, y + 5), f"{b['id']}   {b['start']:.2f} s    {b['say'][:92]}", font=font
        )
        edges = np.linspace(b["start"] * rate, b["end"] * rate, 969).round().astype(int)
        heights = 33 * np.minimum(
            1, np.maximum.reduceat(samples[: edges[-1]], edges[:-1]) * 2
        )
        for x, h in enumerate(heights, 16):
            pen.line((x, y + 63 - h, x, y + 63 + h), fill="#83d9f4")
        x = 16 + 968 * (b["marks"]["land"] - b["start"]) / (b["end"] - b["start"])
        pen.line((x, y + 25, x, y + 101), fill="#ffcf62", width=2)
    image.save(out / "waveform.png")


def _blocks(text):
    return [
        cue.splitlines()[1:]
        for cue in re.split(r"\n{2,}", text.replace("\r", "").strip())
    ]


def audit(out):
    movie = out / "video.mp4"
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(movie)]
    subprocess.run(cmd + ["-f", "null", "-"], check=True)
    embedded = subprocess.check_output(
        cmd + ["-map", "0:s:0", "-f", "srt", "-"]
    ).decode("utf8")
    expected = _blocks((out / "captions.srt").read_text("utf8"))
    if _blocks(embedded) != expected:
        raise ValueError("Embedded caption text or timestamps changed")
    raw = subprocess.check_output(
        cmd
        + [
            "-map",
            "0:v:0",
            "-vf",
            "fps=6,scale=90:160:flags=area,format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    frames = np.frombuffer(raw, np.uint8).reshape(-1, 90 * 160)
    motion = (np.abs(np.diff(frames.astype(np.int16), axis=0)) > 12).mean(axis=1)
    quiet = [
        item["id"]
        for item in read(out / "timeline.json")
        if not np.any(
            motion[round(item["start"] * 6) : round(item["end"] * 6)] >= 0.002
        )
    ]
    save(
        out / "review.json",
        {
            "decode": "pass",
            "caption_count": len(expected),
            "caption_mode": "selectable",
            "sample_rate": 6,
            "low_motion_windows": list(runs(motion < 0.002, 6, 2)),
            "quiet_beats": quiet,
            "review": "Inspect holds against the narration and the changing object.",
        },
    )
