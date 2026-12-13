"""Use the identical decoder and thresholds for source and produced footage."""

import csv
import hashlib
import json
import re
import subprocess
from fractions import Fraction
from itertools import groupby
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]


def save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n", "utf8"
    )


def read(path):
    return json.loads(path.read_text("utf-8-sig"))


def probe(file):
    return json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", file]
        )
    )["streams"]


def digest(file):
    with open(file, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def runs(mask, rate, minimum):
    cursor = 0
    for state, chunk in groupby(mask):
        stop = cursor + sum(1 for _ in chunk)
        if state and stop - cursor >= minimum * rate:
            yield [round(cursor / rate, 3), round(stop / rate, 3)]
        cursor = stop


def sound(file):
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        file,
        "-vn",
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(cmd, capture_output=True, check=True).stderr.decode(
        "utf8", "replace"
    )
    info = json.loads(re.search(r'\{\s*"input_i".*?\}', log, re.DOTALL)[0])
    samples = np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                file,
                "-vn",
                "-ar",
                "16000",
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    )
    db = 10 * np.log10(
        1e-10 + np.mean(samples[: len(samples) // 320 * 320].reshape(-1, 320) ** 2, 1)
    )
    pauses = list(runs(db < -43, 50, 0.18))
    return {
        "lufs": float(info["input_i"]),
        "peak_dbtp": float(info["input_tp"]),
        "range_lu": float(info["input_lra"]),
        "quiet_fraction": round(float(np.mean(db < -43)), 4),
        "pauses": pauses,
    }


def measure(file, folder, points=None, audit=None):
    folder.mkdir(exist_ok=True, parents=True)
    streams = probe(file)
    v = next(s for s in streams if s["codec_type"] == "video")
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    fps = float(Fraction(v["avg_frame_rate"]))
    duration = float(v["duration"])
    w, h = (
        (108, 192)
        if v["width"] < v["height"]
        else (192, 108)
        if v["width"] > v["height"]
        else (144, 144)
    )
    if points is None:
        points = np.linspace(0, duration * 0.99, 20)
    selected = {round(t * fps): t for t in points}
    sheet = Image.new(
        "RGB",
        (5 * (2 * w + 4), int(np.ceil(len(points) / 5)) * (2 * h + 25)),
        "#202328",
    )
    pen = ImageDraw.Draw(sheet)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        file,
        "-an",
        "-filter_threads",
        "2",
        "-vf",
        f"scale={w}:{h}:flags=area",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    values = []
    prev = None
    previous_rgb = None
    if audit is not None:
        audit.prepare(fps)
    j = 0
    with (
        subprocess.Popen(cmd, stdout=subprocess.PIPE) as p,
        (folder / "frames.csv").open("w", newline="") as f,
    ):
        writer = csv.writer(f)
        writer.writerow(["time", "changed", "bright", "left", "top", "right", "bottom"])
        while raw := p.stdout.read(w * h * 3):
            i = len(values)
            rgb = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
            if audit is not None:
                audit.observe(i, previous_rgb, rgb)
                previous_rgb = rgb
            if i in selected:
                x, y = (j % 5) * (2 * w + 4), (j // 5) * (2 * h + 25)
                sheet.paste(Image.fromarray(rgb).resize((w * 2, h * 2)), (x, y))
                pen.text((x + 8, y + 2 * h + 4), f"{i / fps:.2f} s", fill="white")
                j += 1
            lum = (rgb[:, :, 1].astype("int16") * 2 + rgb[:, :, 0] + rgb[:, :, 2]) // 4
            change = (
                abs(lum - prev) > 12 if prev is not None else np.zeros_like(lum, bool)
            )
            prev = lum
            rows, cols = np.nonzero(change)
            rect = (
                [int(cols.min()), int(rows.min()), int(cols.max()), int(rows.max())]
                if len(rows)
                else [""] * 4
            )
            values.append([len(rows) / (w * h), float((lum > 65).mean())])
            writer.writerow(
                [round(i / fps, 4), *[round(x, 6) for x in values[-1]], *rect]
            )
        if p.wait():
            raise RuntimeError("Decode failed")
    sheet.save(folder / "sheet.jpg", quality=95)
    delta, ink = np.array(values).T
    active = delta >= 0.0006

    def quantiles(x):
        return [round(float(y), 6) for y in np.quantile(x, [0.05, 0.5, 0.95])]

    result = {
        "sha256": digest(file),
        "file": file.name,
        "width": v["width"],
        "height": v["height"],
        "fps": fps,
        "frames": len(values),
        "seconds": duration,
        "drift": round(abs(duration - float(a["duration"])), 5)
        if a and "duration" in a
        else None,
        "audio": sound(file) if a else None,
        "active_fraction": round(float(active.mean()), 4),
        "ink_p05_p50_p95": quantiles(ink),
        "change_p05_p50_p95": quantiles(delta),
        "large_changes": [round(float(i / fps), 3) for i in np.where(delta > 0.055)[0]],
        "holds": list(runs(~active, fps, 1.4)),
        "motion_bursts": list(runs(active, fps, 0.3)),
    }
    save(folder / "metrics.json", result)
    return result, delta, ink


def ingest(files, version="v1"):
    if not re.fullmatch(r"v[0-9]+", version):
        raise ValueError("Choose a numbered library version")
    root = ROOT / "benchmarks" / version
    for file in files:
        folder = root / digest(file)[:12]
        result, _, _ = measure(file, folder)
        # Keep private filenames out of reusable benchmark profiles.
        result["file"] = f"reference-{folder.name}.mp4"
        save(folder / "metrics.json", result)
        print(
            file.name,
            folder.name,
            {
                k: result[k]
                for k in [
                    "frames",
                    "active_fraction",
                    "ink_p05_p50_p95",
                    "change_p05_p50_p95",
                ]
            },
            {k: v for k, v in (result["audio"] or {}).items() if k != "pauses"},
            len(result["holds"]),
            flush=True,
        )


if __name__ == "__main__":
    ingest(sorted(Path.cwd().glob("*.mp4")))
