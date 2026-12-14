"""CLI entry point. Projects contain only data, never importable scene code."""

import argparse
import shutil
import sys
from copy import deepcopy
from pathlib import Path

from .director import validate_story
from .handoff import (
    fresh,
    immutable_script,
    inspect_clip,
    package,
    prepare,
    verify_build,
)
from .lessons import LESSONS, cache_lesson
from .measure import ingest, read, save
from .quality import board, evidence, library, produce
from .research import topic_name
from .voice import audio, modules, script

ALIASES = {
    "pythagoras": "geometry",
    "pythagorean theorem": "geometry",
    "gradient descent": "descent",
    "idempotent retries": "retry",
    "idempotency": "retry",
    "simple pendulum": "pendulum",
    "riemann hypothesis": "riemann",
    "attention is all you need": "attention",
    "kv cache": "kv",
}


def trusted(topic):
    key = topic_name(topic).lower()
    key = ALIASES.get(key, key)
    if key == "kv":
        return cache_lesson()
    if key in LESSONS:
        return LESSONS[key]()
    return None


def options(p):
    p.add_argument("--width", type=int, choices=(360, 720, 1080))
    p.add_argument("--aspect", choices=["9:16", "1:1", "16:9"])
    p.add_argument("--style", choices=["ink", "paper"])
    p.add_argument("--voice", help="Kokoro stock ID, guide, recorded, or silent")
    p.add_argument("--music", action="store_true")
    p.add_argument(
        "--target", type=float, help="Exact seconds, adjust gaps only if feasible"
    )
    p.add_argument("--iterations", type=int, default=0)
    p.add_argument("--repairs", type=int, default=2)
    p.add_argument("--audio-only", action="store_true")
    p.add_argument("--board", action="store_true")
    p.add_argument(
        "--strict", action="store_true", help="Stop when any claim is unresolved"
    )
    p.add_argument("--benchmark", help="Reference library version, for example v1")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Mechanism Studio · local educational animation"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("prepare", help="Create the source bundle for Codex chat")
    new.add_argument("topic", help="Topic, instruction, article URL or file path")
    new.add_argument("--out", type=Path)
    new.add_argument(
        "--script",
        type=Path,
        help="Preserve a spoken script, preferably one beat per line",
    )
    new.add_argument("--source", action="append", default=[])
    new.add_argument("--pages", help="PDF page range, one-based, e.g. 27-43")
    new.add_argument("--paper", action="store_true")
    new.add_argument("--language", default="en-us")
    new.add_argument("--audience", default="curious beginner")
    new.add_argument("--complexity", default="intuitive")
    new.add_argument(
        "--duration", type=int, help="Approximate planning budget in seconds"
    )
    new = sub.add_parser("make", help="Run one of the included reviewed examples")
    new.add_argument("topic")
    new.add_argument("--out", type=Path)
    new.add_argument("--plan-only", action="store_true")
    options(new)
    for name in ["render", "review"]:
        render = sub.add_parser(name)
        render.add_argument("project", type=Path)
        render.add_argument("--scene", action="append", default=[])
        options(render)
    ref = sub.add_parser("reference")
    ref.add_argument("files", type=Path, nargs="+")
    ref.add_argument("--version", default="v1")
    for name in ("validate", "expand", "package", "inspect"):
        item = sub.add_parser(name)
        item.add_argument("project", type=Path)
    which = item.add_mutually_exclusive_group()
    which.add_argument("--scene")
    which.add_argument("--at", type=float)
    item.add_argument("--seconds", type=float)
    item.add_argument("--out", type=Path)
    doctor = sub.add_parser("doctor")
    doctor.add_argument(
        "--core", action="store_true", help="Skip loading speech weights"
    )
    args = parser.parse_args(argv)
    if args.command == "doctor":
        from .voice import align_model

        sound, _ = modules()
        if not args.core:
            align_model()
            sound.voice_model()
        for exe in ("ffmpeg", "ffprobe"):
            if not shutil.which(exe):
                raise ValueError("Missing " + exe)
        print(
            "Core ready." if args.core else "Voice, alignment and core ready.",
            sound.__name__,
            library(),
        )
        return
    if args.command == "prepare":
        prepare(args)
        return
    if args.command == "inspect":
        inspect_clip(args)
        return
    if args.command == "package":
        package(args.project)
        return
    if args.command in ("validate", "expand"):
        plan = read(args.project / "story.json")
        expanded = validate_story(plan)
        immutable_script(args.project, plan)
        facts = evidence(args.project, plan)
        print("Valid plan", facts)
        if expanded["kind"] == "drawing":
            print(
                len(plan.get("layers", [])),
                "layers,",
                len(expanded["tracks"]),
                "of 150 tracks,",
                sum(len(t["keys"]) for t in expanded["tracks"]),
                "keys",
            )
        if facts["blocked"]:
            raise ValueError("Unresolved contradictions")
        if args.command == "expand":
            dest = args.project / "build/expanded.json"
            save(dest, expanded)
            print(dest, len(expanded.get("tracks", [])), "tracks")
        return
    if args.command == "reference":
        ingest(args.files, args.version)
        print(library(args.version))
        return
    if args.iterations not in range(5) or not 0 <= args.repairs <= 20:
        raise ValueError("Use 0–4 iterations and 0–20 scene repairs")
    if args.command == "make":
        plan = trusted(args.topic)
        if not plan:
            raise ValueError(
                "For new content, use prepare and author the plan directly in Codex chat. See AGENTS.md."
            )
        project = fresh(args.topic, args.out, args.voice == "recorded")
        if plan["kind"] == "riemann":
            from .riemann_lesson import records

            save(project / "evidence.json", list(records(plan)))
        elif plan["kind"] == "composition":
            save(
                project / "evidence.json",
                [
                    {
                        "id": b["id"],
                        "say": b["say"],
                        "source": plan["sources"][0],
                        "status": "reviewed",
                    }
                    for b in plan["beats"]
                ],
            )
        if plan["kind"] == "attention":
            b = plan["beats"][-3]
            b["caption"] = b["say"].replace("blue.", "BLEU.")
    else:
        project = args.project.resolve()
        plan = read(project / "story.json")
        if args.command == "review":
            if any(
                getattr(args, k)
                for k in (
                    "width",
                    "aspect",
                    "voice",
                    "target",
                    "music",
                    "style",
                    "scene",
                )
            ):
                raise ValueError("Use render to change the project")
            verify_build(project)
            args.iterations = 0
    for k in ("width", "aspect", "style", "voice", "target", "benchmark"):
        if getattr(args, k) is not None:
            plan[k] = getattr(args, k)
    if args.music:
        plan["music"] = True
    for b in plan["beats"]:
        if plan.get("voice") == "silent":
            b.setdefault("seconds", max(1, len(b["say"].split()) * 0.41))
            b.pop("tick", None)
    expanded = validate_story(plan)
    immutable_script(project, plan)
    if set(getattr(args, "scene", [])) - {b["id"] for b in plan["beats"]}:
        raise ValueError("No scene with that ID")
    library(plan.get("benchmark", "v1"))
    if args.command == "make" or (
        args.command != "review" and read(project / "story.json") != plan
    ):
        save(project / "story.json", plan)
    if getattr(args, "plan_only", False):
        script(project)
        return
    facts = evidence(project, plan)
    if facts["blocked"] or (args.strict and facts["open"]):
        save(
            project / "quality.json",
            {"status": "blocked by evidence review", "evidence": facts},
        )
        raise ValueError("Review evidence.json before export. " + str(facts))
    if args.command == "review":
        tl = read(project / "build/timeline.json")
        total = read(project / "build/timing.json")["seconds"]
        if [(b["id"], b["say"]) for b in tl] != [
            (b["id"], b["say"]) for b in plan["beats"]
        ]:
            raise ValueError("Stale narration. Use render.")
    else:
        tl, total = audio(project, deepcopy(plan) if "layers" in plan else plan)
    if expanded["kind"] == "drawing":
        from .render import prepare_drawing

        prepare_drawing(expanded, tl)
    if args.audio_only:
        return
    if args.board:
        board(project, expanded, tl)
        return
    r = produce(
        project,
        plan,
        tl,
        total,
        args.iterations,
        args.repairs,
        getattr(args, "scene", ()),
        args.command == "review",
    )
    print(project / "build/video.mp4", r["status"])


if __name__ == "__main__":
    main()
