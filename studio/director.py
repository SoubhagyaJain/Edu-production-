"""Data contracts shared by Codex-authored stories and the deterministic renderer."""

import json
import re
from functools import cache

import jsonschema

from .measure import ROOT, read

GLYPHS = (
    "stack",
    "memory",
    "network",
    "wave",
    "orbit",
    "molecule",
    "prism",
    "wheel",
    "graph",
    "bars",
    "cluster",
    "dial",
    "lens",
    "cells",
    "layers",
)
ACTIONS = (
    "route",
    "compare",
    "zoom",
    "fill",
    "empty",
    "block",
    "transform",
    "repeat",
    "connect",
    "split",
)


@cache
def validator(name):
    schema = read(ROOT / "schemas" / f"{name}.schema.json")
    return jsonschema.Draft202012Validator(schema)


def validate_document(name, data):
    validator(name).validate(data)


def validate_story(plan):
    """Validate author input and return a renderer-ready plan without mutating it."""
    from .compose import validate
    from .layers import expand
    from .lessons import LESSONS

    if len(json.dumps(plan, allow_nan=False)) > 400000:
        raise ValueError("Plan exceeds limits")
    validate_document("story", plan)
    if "layers" in plan:
        return validate_story(expand(plan))
    if "symbols" in plan:
        raise ValueError("Use symbols with drawing layers")
    ids = [b["id"] for b in plan["beats"]]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate beat ID")
    if "interactions" in plan:
        from .interactions import validate as validate_interactions

        validate_interactions(plan["interactions"], ids)
    if plan["kind"] in LESSONS and ids != [
        b["id"] for b in LESSONS[plan["kind"]]()["beats"]
    ]:
        raise ValueError("Domain scene IDs must remain in order")
    for beat in plan["beats"]:
        if not all(beat[k].strip() for k in ("say", "label", "motion")):
            raise ValueError("Empty beat field")
        if plan["kind"] == "composition":
            for field in ["origin", "destination", "payload", "consequence", "action"]:
                if field not in beat:
                    raise ValueError("Missing action field " + field)
    for track in plan.get("tracks", []):
        shape = track["shape"]
        if "when" in track:
            fields = plan.get("interactions", {}).get("fields", {})
            if shape == "camera" or track["when"].keys() - fields.keys():
                raise ValueError(
                    "Conditional artwork needs existing fields and a visible shape"
                )
        if shape == "text" and not track.get("text"):
            raise ValueError("Text missing")
        if shape in ("line", "polygon", "arrow") and not track.get("points"):
            raise ValueError("Points missing")
        if shape == "arrow" and len(track["points"]) != 2:
            raise ValueError("Use two arrow endpoints")
        if shape == "polygon" and len(track["points"]) < 3:
            raise ValueError("Use at least three vertices")
        previous = None
        for key in track["keys"]:
            if key["at"].split(".")[0] not in ids:
                raise ValueError("Unknown track cue " + key["at"])
            if (
                previous
                and previous["at"] == key["at"]
                and key.get("offset", 0) <= previous.get("offset", 0)
            ):
                raise ValueError("Key order or duplicate timestamp in " + track["id"])
            previous = key
    if len({t["id"] for t in plan.get("tracks", [])}) != len(plan.get("tracks", [])):
        raise ValueError("Duplicate object ID")
    validate(plan)
    return plan


def placeholder(plan):
    return any(
        re.search(
            r"\b(actor|object|node|item)\s*(one|two|three|four|\d+)\b",
            o["label"],
            re.IGNORECASE,
        )
        for o in plan["objects"]
    ) or len({b["say"] for b in plan["beats"]}) < len(plan["beats"])
