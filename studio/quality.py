"""Production gate. Evidence, perception and encoded-media checks remain distinct."""

import math

import numpy as np

from .art import DESIGN
from .director import validate_story
from .field_audit import FieldAudit
from .measure import ROOT, digest, measure, read, save
from .render import FPS, board, dims, encode
from .voice import modules


def library(version="v1"):
    profiles = [read(f) for f in (ROOT / "benchmarks" / version).glob("*/metrics.json")]
    if not profiles:
        raise ValueError("No measured references for " + version)
    active = [p["active_fraction"] for p in profiles]
    ink = [p["ink_p05_p50_p95"][1] for p in profiles]
    sound = [p["audio"]["lufs"] for p in profiles if p["audio"]]
    return {
        "version": version,
        "count": len(profiles),
        "activity": [min(active), max(active)],
        "median_ink": [min(ink), max(ink)],
        "lufs": float(np.median(sound)) if sound else -19.2,
    }


def evidence(project, plan):
    path = project / "evidence.json"
    if not path.exists() and plan["kind"] not in ("composition", "drawing"):
        from .lessons import LESSONS

        original = LESSONS[plan["kind"]]()
        stable = [(b["id"], b["say"]) for b in original["beats"]] == [
            (b["id"], b["say"]) for b in plan["beats"]
        ]
        return {
            "basis": "Reviewed lesson and worked example"
            if stable
            else "Changed narration requires review",
            "open": [] if stable else ["edited script"],
            "blocked": [],
        }
    from .director import placeholder

    if plan["kind"] == "composition" and placeholder(plan):
        return {
            "basis": "Placeholder or repeated content",
            "open": [],
            "blocked": ["Revise generic labels or repeated narration"],
        }
    if not path.exists():
        return {
            "basis": "No independent evidence attached",
            "open": ["all"],
            "blocked": [],
        }
    from .director import validate_document

    records = read(path)
    validate_document("evidence", records)
    rows = {r["id"]: r for r in records}
    if len(rows) != len(records):
        raise ValueError("Duplicate evidence ID")
    spans = (
        read(project / "research.json")["passages"]
        if (project / "research.json").is_file()
        else []
    )
    issues = []
    blocked = []
    for b in plan["beats"]:
        r = rows.get(b["id"], {})
        if b["say"] != r.get("say"):
            issues.append(b["id"])
        elif r.get("status") == "contradicted":
            blocked.append(b["id"])
        elif r["status"] == "uncertain":
            issues.append(b["id"])
        elif r["status"] == "supported":
            if not r.get("quote") or not any(
                p["source"] == r.get("source") and r["quote"] in p["text"]
                for p in spans
            ):
                issues.append(b["id"])
        elif r["status"] == "reviewed" and not r.get("source"):
            issues.append(b["id"])
    return {
        "basis": "Checked evidence records against narration. Verify the cited reasoning in chat.",
        "open": issues,
        "blocked": blocked,
    }


def review_inputs(project):
    return {
        name: digest(project / name) if (project / name).is_file() else None
        for name in (
            "story.json",
            "evidence.json",
            "research.json",
            "input.txt",
            "editorial.json",
        )
    }


def check(project, story, tl, total):
    out = project / "build"
    modules()[1].audit(out)
    audit = FieldAudit(story, tl)
    stats, delta, ink = measure(
        out / "video.mp4",
        out,
        [0] + [b["marks"]["land"] + 0.1 for b in tl] + [total - 0.15],
        audit=audit if audit.results else None,
    )
    target = library(story.get("benchmark", "v1"))
    failures = []
    for update in audit.missing():
        failures.append(f"No visible change in {update['field']} at {update['at']}")
    notes = []
    rules = DESIGN["rules"]
    if stats["frames"] != math.ceil(total * FPS) or abs(stats["fps"] - FPS) > 0.01:
        failures.append("frame count or frame rate")
    if (stats["width"], stats["height"]) != dims(
        story.get("width", 1080), story.get("aspect", "9:16")
    ):
        failures.append("wrong dimensions")
    if stats["drift"] and stats["drift"] > rules["drift_max"]:
        failures.append("audio drift")
    if not stats["audio"] and story.get("voice") != "silent":
        failures.append("missing audio")
    if stats["audio"]:
        if abs(stats["audio"]["lufs"] - target["lufs"]) > rules["loudness_tolerance"]:
            failures.append("loudness")
        if stats["audio"]["peak_dbtp"] > rules["true_peak_max"]:
            failures.append("peak")
    if ink.min() < 0.0007:
        failures.append("possible blank frame")
    if not delta.any():
        failures.append("no visual changes")
    labels = read(out / "layout.json")
    if labels:
        notes.append("Check layout.json for label size, bounds or collisions")
    if not target["activity"][0] <= stats["active_fraction"] <= target["activity"][1]:
        notes.append("Motion density outside the reference range")
    if (
        not target["median_ink"][0]
        <= stats["ink_p05_p50_p95"][1]
        <= target["median_ink"][1]
    ):
        notes.append("Different bright-area coverage from the reference medians")
    if tl[0]["end"] > rules["hook_max"]:
        notes.append("Opening takes more than five seconds")
    if total - tl[-1]["end"] < rules["result_hold_min"]:
        notes.append("Short result hold")
    holds = [h for h in stats["holds"] if h[1] - h[0] >= rules["quiet_review"]]
    flagged = []
    sync = []
    for b in tl:
        t = b["marks"]["land"]
        n = round(t * FPS)
        near = bool(np.max(delta[max(n - 4, 0) : n + 5], initial=0) >= 0.0006)
        if (
            not near
            or not b["match"]
            or (b["anchor"] and b["anchor"]["confidence"] < 0.5)
        ):
            sync.append(
                {
                    "id": b["id"],
                    "at": t,
                    "change_near_word": near,
                    "aligned": b["match"],
                    "word": b["anchor"],
                }
            )
        if any(
            min(b["end"], r) - max(b["start"], l) > rules["quiet_review"]
            for l, r in holds
        ):
            flagged.append(b["id"])
    if flagged:
        notes.append("Watch flagged holds. Some allow prediction or reading.")
    if sync:
        notes.append("Review word onsets with weak alignment or little measured change")
    facts = evidence(project, story)
    if facts["open"]:
        notes.append("Unresolved evidence")
    if facts["blocked"]:
        failures.append("Contradicted narration")
    first = out / "first-cut.json"
    return {
        "status": "failed" if failures else "needs editorial review",
        "failures": failures,
        "observations": notes,
        "reference": target,
        "metrics": {
            k: v
            for k, v in stats.items()
            if k not in ("audio", "motion_bursts", "holds", "large_changes")
        },
        "first_cut_motion": read(first)["active_fraction"] if first.exists() else None,
        "audio": {k: v for k, v in (stats["audio"] or {}).items() if k != "pauses"},
        "holds": holds,
        "flagged": flagged,
        "sync_review": sync,
        "evidence": facts,
        "layout": labels,
        "field_checks": audit.results,
        "review_inputs": review_inputs(project),
        "voice": story.get("voice"),
        "words_per_minute": round(
            60 * sum(len(b["say"].split()) for b in tl) / total, 1
        ),
        "limitations": [
            "Word timing uses acoustic estimates. Frame differences cannot establish semantic synchronization.",
            "No speaker cloning or source images are used. Originality and learning outcomes have not been independently evaluated.",
        ],
    }


def report(project, r):
    save(project / "quality.json", r)
    m = r["metrics"]
    ref = r["reference"]
    rows = [
        "# " + read(project / "story.json")["title"],
        "",
        f"**{r['status'].capitalize()}**",
        "",
        f"{m['seconds']:.2f} s · {m['width']} × {m['height']} · {m['frames']} frames · {r['voice']} · {r['words_per_minute']} words per minute",
        "",
        f"Full decode and subtitle comparison completed. Audio drift {m['drift']} s. Loudness {r['audio'].get('lufs', '—')} LUFS against a reference median of {ref['lufs']:.2f}.",
        "",
        f"Visible changes on {m['active_fraction']:.1%} of frames. The {ref['count']} references span {ref['activity'][0]:.1%} to {ref['activity'][1]:.1%}.",
    ]
    if r.get("first_cut_motion") is not None:
        rows += [
            "",
            f"First cut showed motion on {r['first_cut_motion']:.1%} of frames.",
        ]
    if r["field_checks"]:
        rows += [
            "",
            "## Decoded field transitions",
            "",
            "Pixel changes measure visibility. Check meaning and timing against the narration.",
            "",
            "| Cue | Seconds | Field | Before | After | Changed pixels |",
            "| --- | ---: | --- | --- | --- | ---: |",
        ]
        for item in r["field_checks"]:
            rows.append(
                "| {at} | {seconds:.3f} | {field} | {before} | {after} | {changed_pixels} |".format(
                    **item
                )
            )
    rows += [
        "",
        "## Editorial checks",
        "",
        *["- " + x for x in r["failures"] + r["observations"]],
        "",
        "Inspect these holds in context. "
        + (", ".join(r["flagged"]) or "None flagged."),
        "",
        "Check these spoken cues against their actions. "
        + (", ".join(b["id"] for b in r["sync_review"]) or "None flagged."),
        "",
        r["evidence"]["basis"],
        "",
        "## Review of the encoded video",
        "",
    ]
    if "editorial" in r:
        note = r["editorial"]
        rows.extend([note["findings"], "", note["changes"], "", note["remaining"]])
    else:
        rows.append("Awaiting frame and audio review in Codex chat.")
    rows += [
        "",
        "## Limits",
        "",
        *["- " + x for x in r["limitations"]],
        "",
        "[Review frames](build/sheet.jpg) · [Script](script.md) · [Machine report](quality.json)",
    ]
    (project / "quality.md").write_text("\n".join(rows) + "\n", "utf8")


def produce(
    project, plan, tl, total, iterations=0, repairs=2, forced=(), review_only=False
):
    history = []
    for j in range(iterations + 1):
        expanded = validate_story(plan) if "layers" in plan else plan
        board(project, expanded, tl)
        changed = (
            []
            if review_only and j == 0
            else encode(project, expanded, tl, total, forced if j == 0 else ())
        )
        r = check(project, plan, tl, total)
        note_path = project / "editorial.json"
        if note_path.exists():
            from .director import validate_document

            note = read(note_path)
            validate_document("editorial", note)
            if note["sha256"] == r["metrics"]["sha256"]:
                r["editorial"] = note
                if not r["failures"] and not r["evidence"]["open"]:
                    r["status"] = "reviewed in chat"
            else:
                r["observations"].append("Prior editorial review refers to another cut")
        history.append(
            {
                "iteration": j,
                "rendered": changed,
                "sha256": r["metrics"]["sha256"],
                "activity": r["metrics"]["active_fraction"],
                "holds": r["flagged"],
                "failures": r["failures"],
            }
        )
        r.update(history=history, story_sha256=digest(project / "story.json"))
        report(project, r)
        if j == iterations or r["failures"] or repairs <= 0:
            break
        candidates = {}
        for name, _, _, reason in r["layout"]:
            if reason.startswith("overlap"):
                candidates[name] = {"type_scale": 0.88}
        for name in r["flagged"]:
            if name not in plan.get("adjustments", {}) and name not in (
                "hook",
                "guess",
                "question",
            ):
                candidates.setdefault(name, {"emphasis": True})
        if not candidates:
            break
        chosen = dict(list(candidates.items())[:repairs])
        repairs -= len(chosen)
        plan.setdefault("adjustments", {}).update(chosen)
        save(project / "story.json", plan)
    if r["failures"]:
        raise ValueError("Production failed checks. See quality.json")
    return r
