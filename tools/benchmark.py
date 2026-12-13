"""Time actual strict renders in a fresh directory. Never edit a delivered film."""

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(file):
    return json.loads(file.read_text("utf-8-sig"))


def run(name, project):
    start = time.perf_counter()
    subprocess.run(
        [sys.executable, "-m", "studio", "render", project, "--strict"],
        cwd=ROOT,
        check=True,
    )
    seconds = round(time.perf_counter() - start, 3)
    q = read(project / "quality.json")
    result = {
        "seconds": seconds,
        "rendered": q["history"][0]["rendered"],
        "sha256": q["metrics"]["sha256"],
        "frames": q["metrics"]["frames"],
        "failures": q["failures"],
    }
    print(name, result, flush=True)
    return result


def benchmark(source, project, beat_id="swap", new_label="Reverse the colors"):
    project.mkdir(parents=True, exist_ok=False)
    for name in ("story.json", "evidence.json"):
        shutil.copyfile(source / name, project / name)
    results = {}
    original = (project / "story.json").read_bytes()
    story = read(project / "story.json")
    beat = next((b for b in story["beats"] if b["id"] == beat_id), None)
    if not beat or beat["label"] == new_label:
        raise ValueError("Choose an existing --beat and a different --label")
    for name in ("cold", "warm", "edit", "restore"):
        if name == "edit":
            beat["label"] = new_label
            (project / "story.json").write_text(
                json.dumps(story, ensure_ascii=False), "utf8"
            )
        elif name == "restore":
            (project / "story.json").write_bytes(original)
        results[name] = run(name, project)
        (project / "timings.json").write_text(json.dumps(results, indent=2), "utf8")
    if not (
        results["warm"]["sha256"]
        == results["cold"]["sha256"]
        == results["restore"]["sha256"]
        != results["edit"]["sha256"]
    ):
        raise ValueError("Unexpected media change or stale edit")
    if results["edit"]["rendered"] != [beat_id] or any(
        results[k]["rendered"] for k in ("warm", "restore")
    ):
        raise ValueError("Unexpected segment rebuild. Inspect timings.json")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--beat", default="swap")
    parser.add_argument("--label", default="Reverse the colors")
    parser.add_argument(
        "--compare", type=Path, help="Earlier timings.json from this machine"
    )
    args = parser.parse_args()
    results = benchmark(
        args.source.resolve(), args.out.resolve(), args.beat, args.label
    )
    if args.compare:
        old = read(args.compare)
        for cut, row in results.items():
            if row["sha256"] != old[cut]["sha256"]:
                raise ValueError("Media differs from the baseline at " + cut)
            print(
                cut,
                "identical MP4",
                round(old[cut]["seconds"] / row["seconds"], 2),
                "x",
            )
