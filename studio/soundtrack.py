"""Local audio and timing for checkouts without the optional companion skills."""

import hashlib
import json
import subprocess
import textwrap
import wave
from pathlib import Path

import numpy as np

from .measure import save

RATE = 24_000


def narrator(plan):
    return plan.get(
        "voice", "guide" if plan.get("lang", "en-us") == "en-us" else "am_puck"
    )


def voice_model():
    import onnxruntime as ort
    from kokoro_onnx import Kokoro

    folder = Path.home() / ".cache" / "simple-explainer"
    config = ort.SessionOptions()
    config.intra_op_num_threads = 3
    session = ort.InferenceSession(
        str(folder / "kokoro-v1.0.int8.onnx"),
        config,
        providers=["CPUExecutionProvider"],
    )
    return Kokoro.from_session(session, str(folder / "voices-v1.0.bin"))


def speech(beat, plan, model, out):
    name = narrator(plan)
    text = beat.get("tts", beat["say"]).strip()
    settings = {"lang": plan.get("lang", "en-us")}
    for key, default in [
        ("speed", 1.0),
        ("clause_pause", 0.1),
        ("sentence_pause", 0.25),
    ]:
        settings[key] = beat.get(key, plan.get(key, default))
    if (
        not text
        or not 0.5 <= settings["speed"] <= 2
        or min(settings["sentence_pause"], settings["clause_pause"]) < 0
    ):
        raise ValueError(f"Invalid speech settings for {beat['id']}")
    key = json.dumps(["studio-1", name, text, settings], sort_keys=True).encode()
    path = out / ".voice" / (hashlib.sha256(key).hexdigest() + ".npy")
    if path.exists():
        return np.load(path, allow_pickle=False), model
    if model is None:
        model = voice_model()
    style = name
    if name == "guide":
        style = sum(
            weight * model.get_voice_style(speaker)
            for speaker, weight in [("am_michael", 0.55), ("am_puck", 0.45)]
        )
    data, hz = model.create(text, voice=style, **settings)
    if hz != RATE:
        raise ValueError(f"Expected {RATE} Hz speech, received {hz}")
    samples = np.array(data, dtype=np.float32, copy=True)
    n = min(len(samples) // 2, RATE // 250)
    if n:
        fade = np.linspace(0, 1, n)
        samples[:n] *= fade
        samples[-n:] *= fade[::-1]
    np.save(path, samples, allow_pickle=False)
    return samples, model


def recording(path):
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(path),
            "-ac",
            "1",
            "-ar",
            str(RATE),
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(pcm, dtype="<f4")


def write_wav(file, samples):
    with wave.open(str(file), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(
            np.rint(np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
        )


def caption_blocks(text):
    lines = textwrap.wrap(
        " ".join(text.split()), width=35, break_long_words=False, break_on_hyphens=False
    )
    if not lines:
        raise ValueError("Missing caption text")
    return ["\n".join(lines[i : i + 2]) for i in range(0, len(lines), 2)]


def _stamp(seconds):
    minutes, ms = divmod(round(1000 * seconds), 60_000)
    return f"{minutes // 60:02}:{minutes % 60:02}:{ms // 1000:02},{ms % 1000:03}"


def _parts(beat, duration):
    caption = beat.get("caption", beat["say"])
    parts = beat.get("captions")
    if parts is None:
        blocks = caption_blocks(caption)
        weights = [len(b.split()) for b in blocks]
        starts = np.cumsum([0] + weights[:-1]) * duration / sum(weights)
        parts = list(zip(starts, blocks))
    if " ".join(text for _, text in parts).split() != caption.split():
        raise ValueError(f"Caption mismatch for {beat['id']}")
    return parts


def _pauses(plan, lengths):
    gaps = [round(RATE * b.get("gap", plan.get("gap", 0.22))) for b in plan["beats"]]
    hold = round(RATE * plan.get("hold", 1.25))
    if plan.get("target") is None:
        return gaps, hold
    budget = round(plan["target"] * RATE) - sum(lengths) - hold
    total = sum(gaps)
    if (
        not 0.45 * total
        <= budget
        <= total + RATE * (0.75 + 0.42 * np.count_nonzero(gaps))
    ):
        raise ValueError(
            "Duration needs a script change. Cannot fit with pauses alone."
        )
    if not total:
        return gaps, hold + budget
    # Round cumulative boundaries so even many tiny pauses fit exactly.
    edges = np.rint(np.cumsum([0] + gaps) * budget / total).astype(np.int64)
    fitted = np.diff(edges).tolist()
    if any(new - old > 0.85 * RATE for new, old in zip(fitted, gaps)):
        raise ValueError("Distribute the additional time across more beats")
    return fitted, hold


def assemble(plan, clips, out):
    """Use the same decoded samples for word alignment, timing and final mix."""
    audible = narrator(plan) != "silent"
    lengths = list(map(len, clips))
    gaps, hold = _pauses(plan, lengths)
    count = sum(lengths) + sum(gaps) + hold
    track = np.zeros(count, dtype="f") if audible else None
    timeline, cues, ticks = [], [], []
    pos = 0
    for b, clip, gap in zip(plan["beats"], clips, gaps, strict=True):
        start, end = pos / RATE, (pos + len(clip)) / RATE
        marks = {k: start + dt for k, dt in b["marks"].items()}
        if any(not start <= v < end for v in marks.values()):
            raise ValueError(f"Mark outside beat {b['id']}")
        parts = _parts(b, len(clip) / RATE)
        offsets = [
            marks[dt] if isinstance(dt, str) else start + dt for dt, _ in parts
        ] + [end]
        if offsets[0] != start or min(np.diff(offsets)) <= 0:
            raise ValueError(f"Invalid caption offsets for {b['id']}")
        captions = []
        for i, (_, text) in enumerate(parts):
            left, right = offsets[i : i + 2]
            cues.append(
                f"{len(cues) + 1}\n{_stamp(left)} --> {_stamp(right)}\n{text}\n"
            )
            captions.append({"start": float(left), "end": float(right), "text": text})
        timeline.append(
            {
                "id": b["id"],
                "start": start,
                "end": end,
                "say": b["say"],
                "motion": b["motion"],
                "caption": b.get("caption", b["say"]),
                "captions": captions,
                "marks": marks,
                "gap": gap / RATE,
            }
        )
        if audible:
            track[pos : pos + len(clip)] = clip
            tick = b.get("tick")
            if tick is not None:
                at = marks[tick] if isinstance(tick, str) else start + tick
                if not start <= at < end:
                    raise ValueError(f"Tick outside beat {b['id']}")
                ticks.append(round(at * RATE))
        pos += len(clip) + gap
    timeline[-1]["hold"] = hold / RATE
    if audible:
        write_wav(out / "narration.wav", track)
        for at in ticks:
            t = np.arange(min(count - at, RATE // 16)) / RATE
            track[at : at + len(t)] += (
                0.045 * np.exp(-76 * t) * np.sin(2 * np.pi * 880 * t)
            )
        write_wav(out / "mix.wav", track)
    (out / "captions.srt").write_text("\n".join(cues), encoding="utf8")
    save(
        out / "timing.json",
        {
            "voice": narrator(plan),
            "seconds": count / RATE,
            "speech": sum(lengths) / RATE,
            "hold": hold / RATE,
            "target": plan.get("target"),
        },
    )
    return timeline, count / RATE
