"""Use bundled media tools or a trusted companion installation, never project code."""

import hashlib
import importlib.util
import os
import re
import subprocess
import sys
from functools import cache
from pathlib import Path

import numpy as np

from . import deliverables, soundtrack
from .measure import ROOT, read, save

_custom = os.getenv("STUDIO_SKILLS")
SKILLS = Path(_custom or Path.home() / ".codex/skills").expanduser()
SIMPLE = SKILLS / "simple-explainer/scripts"
SCRIPT = SKILLS / "explainer-script/scripts/script.py"


def skill(name):
    spec = importlib.util.spec_from_file_location(name, SIMPLE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@cache
def modules():
    if _custom == "builtin" or (
        not _custom
        and not all(
            path.is_file()
            for path in (
                SCRIPT,
                SIMPLE / "sound.py",
                SIMPLE / "review.py",
                SIMPLE / "draw.py",
            )
        )
    ):
        return soundtrack, deliverables
    if not SKILLS.is_absolute():
        raise ValueError("STUDIO_SKILLS must be builtin or an absolute trusted path")
    sys.path.insert(0, str(SIMPLE))
    try:
        return skill("sound"), skill("review")
    finally:
        sys.path.pop(0)


def script(project, measured=False):
    if modules()[1] is deliverables:
        return deliverables.write_script(project, measured)
    cmd = [sys.executable, str(SCRIPT), str(project / "story.json")]
    if measured:
        cmd += ["--timeline", str(project / "build/timeline.json")]
    subprocess.run(cmd, check=True)


@cache
def align_model():
    import onnxruntime as rt

    opts = rt.SessionOptions()
    opts.intra_op_num_threads = 3
    return rt.InferenceSession(
        str(ROOT / ".cache/align.onnx"),
        sess_options=opts,
        providers=["CPUExecutionProvider"],
    ), read(ROOT / ".cache/vocab.json")


def viterbi(logits, ids):
    # CTC forced alignment. A repeated character must pass through a blank.
    labels = np.zeros(2 * len(ids) + 1, dtype=int)
    labels[1::2] = ids
    skip = (labels != 0) & (labels != np.roll(labels, 2))
    skip[:2] = False
    trace = np.empty((len(logits), len(labels)), np.uint8)
    last = np.full(len(labels), -np.inf)
    last[0] = 0
    for t, row in enumerate(logits):
        one = np.roll(last, 1)
        one[0] = -np.inf
        two = np.where(skip, np.roll(last, 2), -np.inf)
        paths = np.stack([last, one, two])
        trace[t] = paths.argmax(axis=0)
        last = paths.max(axis=0) + row[labels]
    j = len(last) - 1 - int(last[-2] > last[-1])
    if not np.isfinite(last[j]):
        raise ValueError("Insufficient speech frames to align transcript")
    states = np.zeros(len(trace), int)
    for t in reversed(range(len(trace))):
        states[t] = j
        j -= int(trace[t, j])
    return states


def words(text):
    return re.findall("[A-Z]+(?:'[A-Z]+)*", text.upper().replace("’", "'"))


def align(samples, phrase, out):
    from scipy.signal import resample_poly

    signature = hashlib.sha256(samples.tobytes() + phrase.encode()).hexdigest()[:24]
    path = out / ".voice" / (signature + ".json")
    if path.exists():
        return read(path)
    model, vocab = align_model()
    x = resample_poly(samples, 2, 3).astype("float32")
    x = (x - x.mean()) / (x.std() + 1e-7)
    logits = model.run(None, {"input_values": x[None, :]})[0][0]
    transcript = words(phrase)
    ids = [vocab[c] for c in "|".join(transcript)]
    if not ids:
        raise ValueError(
            "Supply English spelling in tts or select a compatible language"
        )
    states = viterbi(logits, ids)
    prob = np.exp(logits - logits.max(axis=1, keepdims=True))
    prob /= prob.sum(axis=1, keepdims=True)
    sec = len(samples) / 24000 / len(states)
    pos = 0
    result = []
    for word in transcript:
        frames = np.where((states >= 2 * pos + 1) & (states < 2 * (pos + len(word))))[0]
        peaks = [
            prob[states == 2 * k + 1, ids[k]].max() for k in range(pos, pos + len(word))
        ]
        result.append(
            {
                "word": word.lower(),
                "start": round(float(frames[0]) * sec, 4),
                "end": round(float(frames[-1] + 1) * sec, 4),
                "confidence": round(float(np.mean(peaks)), 3),
            }
        )
        pos += len(word) + 1
    save(path, result)
    return result


def captions(sound, b, ws):
    line = b.get("caption", b["say"])
    if words(line) != [w["word"].upper() for w in ws]:
        return None
    i = 0
    parts = []
    for block in sound.caption_blocks(line):
        at = ws[i]["start"] if i else 0
        parts.append([at, block])
        i += len(words(block))
    return parts


def audio(project, plan):
    sound, review = modules()
    out = project / "build"
    out.mkdir(exist_ok=True, parents=True)
    (out / ".voice").mkdir(exist_ok=True)
    script(project)
    narrator = sound.narrator(plan)
    model = None
    measured = {}
    clips = []
    for b in plan["beats"]:
        if narrator == "recorded":
            samples = sound.recording(project / "audio" / (b["id"] + ".wav"))
        elif narrator == "silent":
            samples = np.zeros(round(b["seconds"] * sound.RATE), "f")
        else:
            samples, model = sound.speech(b, plan, model, out)
        if sound is soundtrack:
            if (
                len(samples) < sound.RATE // 10
                or not np.isfinite(samples).all()
                or (narrator != "silent" and np.max(np.abs(samples)) < 0.001)
            ):
                raise ValueError(f"Invalid or silent recording for {b['id']}")
            clips.append(samples)
        phrase = b.get("tts", b["say"])
        if plan.get("lang", "en-us").startswith("en") and narrator != "silent":
            ws = align(samples, phrase, out)
            key = words(b.get("cue", ""))
            options = [w for w in ws if key and w["word"] == key[-1].lower()]
            anchor = (options or ws)[-1]
            at = anchor["start"]
            measured[b["id"]] = {"words": ws, "match": bool(options), "anchor": anchor}
            chunks = captions(sound, b, ws)
            if chunks:
                b["captions"] = chunks
            else:
                b.pop("captions", None)
        else:
            at = float(b.get("offset", 0.55 * len(samples) / sound.RATE))
            measured[b["id"]] = {"words": [], "match": False, "anchor": None}
        b["marks"] = {"land": at}
        if b.get("sfx") and narrator != "silent":
            b["tick"] = "land"
    if sound is soundtrack:
        timeline, total = sound.assemble(plan, clips, out)
    else:
        timeline, total = sound.soundtrack(project, plan, out, plan.get("target"))
    for b, t in zip(plan["beats"], timeline):
        b["gap"] = t["gap"]
        item = measured[t["id"]]
        t.update(item)
        for w in t["words"]:
            for k in ["start", "end"]:
                w[k] = round(w[k] + t["start"], 4)
    plan["hold"] = timeline[-1]["hold"]
    save(out / "timeline.json", timeline)
    if "layers" not in plan:
        save(project / "story.json", plan)
    if narrator != "silent":
        review.waveform(out, timeline)
        if plan.get("music"):
            # Quiet original fifths. Duck the bed while speech is present.
            mix = sound.recording(out / "mix.wav").copy()
            t = np.arange(len(mix)) / sound.RATE
            bed = np.zeros_like(t)
            for j, start in enumerate(np.arange(0, total, 4)):
                local = t - start
                env = np.maximum(0, np.sin(np.pi * np.clip(local / 5, 0, 1))) ** 2
                hz = [146.83, 110, 130.81, 98][j % 4]
                bed += env * (
                    np.sin(2 * np.pi * hz * local)
                    + 0.42 * np.sin(3 * np.pi * hz * local)
                )
            from scipy.ndimage import uniform_filter1d

            duck = 1 / (1 + 35 * uniform_filter1d(abs(mix), 5000))
            sound.write_wav(
                out / "mix.wav", mix + 0.011 * duck * bed * np.clip(total - t, 0, 1)
            )
    script(project, True)
    return timeline, total
