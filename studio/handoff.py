"""Prepare inputs for chat, inspect real media and export portable project files."""

import re
import subprocess
import zipfile
from pathlib import Path

from .measure import ROOT, digest, probe, read, save
from .research import research, topic_name


def fresh(topic, out, recorded=False):
    slug = (
        re.sub("[^a-z0-9]+", "-", topic_name(topic).lower()).strip("-")[:56] or "lesson"
    )
    project = (out or ROOT / "productions" / slug).resolve()
    if out is None:
        j = 2
        while project.exists():
            project = ROOT / "productions" / f"{slug}-{j}"
            j += 1
    if (
        project.exists()
        and any(project.iterdir())
        and not (recorded and {x.name for x in project.iterdir()} == {"audio"})
    ):
        raise ValueError(
            "Choose a fresh output path or use render to edit an existing project"
        )
    project.mkdir(exist_ok=True, parents=True)
    print("Project", project, flush=True)
    return project


def prepare(args):
    topic = args.topic
    if topic.startswith(("http://", "https://")) or (
        len(topic) < 235 and Path(topic).is_file()
    ):
        args.source.insert(0, topic)
        topic = "Explain the main mechanism in this material"
    pages = None
    if args.pages:
        if not re.fullmatch("[0-9]+-[0-9]+", args.pages):
            raise ValueError("Use a page range like 3-5")
        pages = tuple(map(int, args.pages.split("-")))
    p = fresh(topic, args.out)
    save(
        p / "brief.json",
        {
            "topic": topic,
            "audience": args.audience,
            "lang": args.language,
            "duration": args.duration,
            "complexity": args.complexity,
            "paper": args.paper or any("arxiv.org/" in x for x in args.source),
            "source_count": len(args.source),
            "preserve_script": bool(args.script),
        },
    )
    if args.script:
        (p / "input.txt").write_text(args.script.read_text("utf-8-sig"), "utf8")
    if args.source:
        research(topic, args.source, pages, p)
    print("Inputs ready. Author story.json and evidence.json in this chat.")
    return p


def immutable_script(project, plan):
    input_file = project / "input.txt"
    if input_file.exists():
        original = input_file.read_text("utf-8-sig").split()
        if original != " ".join(b["say"] for b in plan["beats"]).split():
            raise ValueError(
                "Narration differs from the supplied input.txt. Preserve the approved script."
            )


def verify_build(project):
    out = project / "build"
    if not (out / "manifest.json").exists() and "interactions" in read(
        project / "story.json"
    ):
        raise ValueError("Missing build manifest. Render before reviewing.")
    if (out / "manifest.json").exists():
        manifest = read(out / "manifest.json")
        for label, file in [
            ("story", project / "story.json"),
            ("video", out / "video.mp4"),
            ("timeline", out / "timeline.json"),
            ("captions", out / "captions.srt"),
        ]:
            if digest(file) != manifest[label]:
                raise ValueError(
                    f"Stale {label}. Render this revision before reviewing."
                )
        if "drawing" in manifest:
            from .director import validate_story
            from .segments import fingerprint

            plan = validate_story(read(project / "story.json"))
            if fingerprint(plan.get("tracks")) != manifest["drawing"]:
                raise ValueError(
                    "Stale drawing assets. Render this revision before reviewing."
                )


def sample(file, at, duration, dest):
    if not 0.3 <= duration <= 60 or at < 0:
        raise ValueError("Choose a nonnegative start and a 0.3–60 second clip")
    streams = probe(file)
    v = next(x for x in streams if x["codec_type"] == "video")
    if at >= float(v["duration"]):
        raise ValueError("Clip starts after the video")
    dest.parent.mkdir(parents=True, exist_ok=True)
    duration = min(duration, float(v["duration"]) - at)
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-ss",
        str(at),
        "-i",
        file,
        "-t",
        str(duration),
    ]
    rate = 6 / duration
    subprocess.run(
        cmd
        + [
            "-vf",
            f"fps={rate},scale=256:-2,tile=3x2",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            dest.with_suffix(".jpg"),
        ],
        check=True,
    )
    if any(x["codec_type"] == "audio" for x in streams):
        subprocess.run(
            cmd + ["-vn", "-ar", "24000", "-ac", "1", dest.with_suffix(".wav")],
            check=True,
        )
    print(dest, f"{at:.3f} to {at + duration:.3f} seconds")


def inspect_clip(args):
    if args.project.is_file():
        if not args.out:
            raise ValueError("Use --out DIRECTORY for reference samples")
        sample(
            args.project,
            args.at or 0,
            args.seconds or 5,
            args.out / f"clip-{round(1000 * (args.at or 0))}",
        )
        return
    verify_build(args.project)
    out = args.project / "build"
    tl = read(out / "timeline.json")
    if args.scene:
        b = next((b for b in tl if b["id"] == args.scene), None)
        if not b:
            raise ValueError("Unknown scene ID")
        at = (
            max(0, b["marks"]["land"] - 1.5)
            if args.seconds is None
            else max(0, b["marks"]["land"] - args.seconds / 2)
        )
    else:
        at = args.at or 0
    sample(
        out / "video.mp4",
        at,
        args.seconds or 3,
        (args.out or out / "inspection") / f"clip-{round(at * 1000)}",
    )


def package(project):
    verify_build(project)
    q = read(project / "quality.json")
    if "interactions" in read(project / "story.json"):
        from .quality import review_inputs

        if (
            q.get("review_inputs") != review_inputs(project)
            or q.get("status") != "reviewed in chat"
        ):
            raise ValueError("Review this cut with current evidence before packaging.")
    if q.get("failures") or q["metrics"]["sha256"] != digest(
        project / "build/video.mp4"
    ):
        raise ValueError("Run review on the current video before packaging.")
    target = project / "editable.zip"
    files = [
        "story.json",
        "understanding.md",
        "script.md",
        "quality.md",
        "quality.json",
        "evidence.json",
        "editorial.json",
        "build/video.mp4",
        "build/timeline.json",
        "build/timing.json",
        "build/narration.wav",
        "build/mix.wav",
        "build/captions.srt",
        "build/manifest.json",
        "build/board.png",
        "build/sheet.jpg",
    ]
    with zipfile.ZipFile(
        target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3
    ) as z:
        for file in (
            [project / f for f in files]
            + list((project / "art").glob("*.svg"))
            + list((project / "audio").glob("*.wav"))
        ):
            if file.is_file() and file.resolve().is_relative_to(project.resolve()):
                z.write(file, Path("project") / file.relative_to(project))
        for pat in [
            "studio/*.py",
            "tests/*.py",
            "examples/dice/*.json",
            "examples/compact-dice/*.json",
            "examples/relay/*.json",
            "examples/booking/*.json",
            "examples/scale/*.json",
            "benchmarks/production/*.md",
            "CONTRIBUTING.md",
            "LICENSE",
            "SECURITY.md",
            "THIRD_PARTY.md",
            "library/assets.json",
            "tools/*.py",
            ".agents/skills/*/agents/openai.yaml",
            "library/fonts/*/*",
            "schemas/*.json",
            "benchmarks/*/*.json",
            "benchmarks/efficiency/README.md",
            "benchmarks/*/*/metrics.json",
            "README.md",
            "ARCHITECTURE.md",
            "AGENTS.md",
            ".agents/skills/*/SKILL.md",
            "requirements.lock",
            "bootstrap.py",
        ]:
            for file in ROOT.glob(pat):
                if file.is_file() and file.resolve().is_relative_to(ROOT):
                    z.write(file, file.relative_to(ROOT))
    print(target)
