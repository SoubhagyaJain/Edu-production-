"""Regression tests for compact authoring, timing, cache boundaries and delivery."""

import json
import shutil
import zipfile
from copy import deepcopy

import jsonschema
import numpy as np
import pytest

from studio import layers
from studio.__main__ import main
from studio.art import keyframes
from studio.director import validate_story
from studio.handoff import verify_build
from studio.lessons import cache_lesson
from studio.measure import ROOT, digest, read, save
from studio.render import FPS, canvas, segment_frames
from studio.segments import fingerprint, scene_inputs
from studio.tracks import resolve
from tools.spec_size import compare


def example(name="relay"):
    return read(ROOT / "examples" / name / "story.json")


def timing(plan):
    return [
        {
            "id": b["id"],
            "start": i * 6,
            "end": i * 6 + 5,
            "marks": {"land": i * 6 + 3.5},
            "words": [
                {"word": "gold", "start": i * 6 + 1},
                {"word": "total", "start": i * 6 + 2},
                {"word": "twelve", "start": i * 6 + 3},
            ],
        }
        for i, b in enumerate(plan["beats"])
    ]


def keys(plan, tl=None):
    expanded = validate_story(plan)
    tl = tl or timing(plan)
    tracks = resolve(expanded, tl) if expanded["kind"] == "drawing" else None
    return [
        fingerprint(scene_inputs(expanded, tl, i, tracks, b["start"], b["end"]))
        for i, b in enumerate(tl)
    ]


def test_compact_dice_matches_hand_authored_frames():
    jsonschema.Draft202012Validator.check_schema(
        read(ROOT / "schemas/story.schema.json")
    )
    big, small = example("dice"), example("compact-dice")
    before = deepcopy(small)
    expanded = validate_story(small)
    assert small == before
    assert expanded["beats"] == big["beats"]
    assert len(expanded["tracks"]) == len(big["tracks"]) == 148
    assert len(small["layers"]) == 15
    sizes = compare(
        ROOT / "examples/dice/story.json", ROOT / "examples/compact-dice/story.json"
    )
    assert sizes["reduction_percent"]["visuals_bytes"] > 85
    tl = timing(big)
    left, right = canvas(big, tl, 360), canvas(small, tl, 360)
    for b in tl:
        for dt in [0.1, 0.55, 1.23, 2.9, 3.35, 4.9]:
            t = b["start"] + dt
            a, audit_a = left(t, True)
            z, audit_b = right(t, True)
            assert np.array_equal(a, z), (b["id"], dt)
            assert audit_a == audit_b


def test_spatial_repeat_table_and_transfer():
    p = example()
    p["layers"][0].update(
        art=["server", "target", "counter", "packet"],
        repeat={
            "count": 4,
            "columns": 2,
            "step": [100, 0],
            "rowStep": [3, 200],
            "stagger": 0.15,
        },
    )
    p["layers"][1].update(points=[[0, 0], [300, 0], [300, 100]], duration=2)
    p["layers"].append(
        {
            "op": "table",
            "id": "m",
            "rows": 2,
            "cols": 2,
            "xy": [10, 10],
            "step": [70, 80],
            "values": [["a", "b"], ["c", "d"]],
            "at": "route.start",
        }
    )
    expanded = validate_story(p)
    tracks = {t["id"]: t for t in expanded["tracks"]}
    assert tracks["stations_7"]["keys"][0]["x"] == 143
    assert tracks["stations_7"]["keys"][0]["y"] == 700
    assert tracks["stations_7"]["keys"][0]["offset"] == 0.3
    assert tracks["m_7"]["text"] == "d"
    assert tracks["bracket"] == p["tracks"][0]
    resolved = {
        t["id"]: k
        for t, (_, k) in zip(expanded["tracks"], resolve(expanded, timing(p)))
    }
    assert keyframes(3, resolved["message_1"], "linear")[:2] == (300, 0)
    assert keyframes(3, resolved["message"], "linear")[-1] == 0.5
    assert keyframes(3.25, resolved["message_1"], "linear")[:2] == (300, 50)


def test_exact_hold_reuse_preserves_transitions_camera_and_repairs():
    plan = example()
    plan["tracks"].append(
        {
            "id": "cam",
            "shape": "camera",
            "keys": [
                {"at": "route.start", "x": 360, "y": 620},
                {"at": "route.start", "offset": 0.6},
                {"at": "route.start", "offset": 1.1, "scale": 1.1},
            ],
        }
    )
    plan = validate_story(plan)
    tl = timing(plan)
    resolved = resolve(plan, tl)
    for emphasis in (False, True):
        plan["adjustments"] = {b["id"]: {"emphasis": emphasis} for b in tl}
        reference = canvas(plan, tl, 180)
        raster = canvas(plan, tl, 180)
        calls = []

        def paint(t, calls=calls, raster=raster):
            calls.append(t)
            return raster(t)

        for beat in tl:
            first = beat["start"] * FPS
            end = first + 6 * FPS
            output = segment_frames(paint, plan, beat, resolved, first, end)
            for n, pixels in zip(range(first, end), output, strict=True):
                assert np.array_equal(reference(n / FPS)[0], pixels)
        if emphasis:
            assert len(calls) == 12 * FPS
        else:
            assert len(calls) < 8 * FPS


@pytest.mark.parametrize(
    "bad",
    [
        {"op": "script"},
        {"art": "../outside"},
        {"art": "missing"},
        {"art": {"die": 9, "color": "#ffffff"}},
        {"repeat": {"count": 150, "step": [0, 0]}},
        {"repeat": {"count": 2, "step": [4096, 0]}},
        {"id": "bracket"},
        {"id": "count"},
        {"keys": [{"at": "absent.land"}]},
        {"keys": [{"at": "route.end"}, {"at": "route.end"}]},
        {"keys": [{"at": "route.start", "scale": float("nan")}]},
        {"art": ["server"]},
        {"untrusted": "import"},
        {"at": "route.start"},
        {"duration": 1},
    ],
)
def test_invalid_expansion_fails_before_render(bad):
    p = example()
    p["layers"][0].update(bad)
    with pytest.raises((jsonschema.ValidationError, ValueError)):
        validate_story(p)


def test_invalid_timing_and_data():
    p = example()
    p["layers"][1]["points"] = [[1, 1], [1, 1]]
    with pytest.raises(ValueError, match="positions"):
        validate_story(p)
    p = example()
    p["layers"][2]["stagger"] = 0.4
    with pytest.raises(ValueError, match="Pulse"):
        validate_story(p)
    p = example()
    p["layers"][1]["at"] = "route.missing"
    with pytest.raises(ValueError, match="Missing measured word"):
        keys(p)
    p = example()
    p["tracks"][0]["keys"][1]["at"] = "route.land"
    with pytest.raises(ValueError, match="Key order"):
        keys(p)
    p = example()
    p["layers"] = [
        {
            "op": "table",
            "id": "a",
            "rows": 2,
            "cols": 1,
            "values": [["x"]],
            "xy": [50, 50],
            "step": [10, 10],
            "at": "route.start",
        }
    ]
    with pytest.raises(ValueError, match="dimensions"):
        validate_story(p)


def test_cache_includes_only_visible_or_influential_data():
    p = example()
    before = keys(p)
    p["title"] = "Notes"
    p["beats"][0]["say"] = "Different words with identical timing"
    p["beats"][1]["motion"] = "Editorial note"
    assert keys(p) == before
    p["symbols"]["counter"][0]["size"] = 31
    changed = keys(p)
    assert before[0] == changed[0] and before[1] != changed[1]
    p["layers"][0]["xy"][0] += 10
    assert all(a != b for a, b in zip(changed, keys(p)))
    # The second key is in the next beat but influences the first beat too.
    p["tracks"] = [
        {
            "shape": "camera",
            "id": "camera",
            "keys": [
                {"at": "route.start", "x": 360, "y": 620, "alpha": 0},
                {"at": "answer.end", "x": 380},
            ],
        }
    ]
    before = keys(p)
    p["tracks"][0]["keys"][1]["x"] = 400
    assert all(a != b for a, b in zip(before, keys(p)))
    before = keys(p)
    tl = timing(p)
    tl[1]["marks"]["land"] += 0.25
    assert keys(p, tl)[1] != before[1]


def test_composition_invalidation_follows_persistent_levels_and_links():
    p = cache_lesson()
    before = keys(p)
    p["beats"][1]["payload"] = "New readout"
    new = keys(p)
    assert [i for i, (a, b) in enumerate(zip(before, new)) if a != b] == [1]
    p["beats"][0].update(action="zoom", level=0.1)
    before = keys(p)
    p["beats"][0]["level"] = 0.8
    assert keys(p)[1] != before[1]
    p["beats"][0]["action"] = "route"
    assert keys(p)[-1] != before[-1]


def test_compact_round_trip_and_corrupt_segment_recovery(tmp_path, monkeypatch):
    for name in ["story.json", "evidence.json"]:
        shutil.copyfile(ROOT / "examples/relay" / name, tmp_path / name)
    src = tmp_path / "story.json"
    original = src.read_bytes()
    main(["expand", str(tmp_path)])
    assert read(tmp_path / "build/expanded.json") == validate_story(example())
    cmd = ["render", str(tmp_path), "--strict"]
    main(cmd)
    assert src.read_bytes() == original
    stats = read(tmp_path / "build/segments.json")
    assert not any(item["reused"] for item in stats)
    cache = tmp_path / "build/.segments"
    first = cache / stats[0]["file"]
    first_hash = digest(first)
    p = read(src)
    p["beats"][1]["label"] = "Two hops"
    save(src, p)
    main(cmd)
    assert read(tmp_path / "quality.json")["history"][0]["rendered"] == ["answer"]
    assert digest(first) == first_hash
    first.write_bytes(b"broken")
    main(cmd)
    assert read(tmp_path / "quality.json")["history"][0]["rendered"] == ["route"]
    assert digest(first) == first_hash
    main(["package", str(tmp_path)])
    with zipfile.ZipFile(tmp_path / "editable.zip") as z:
        assert "library/assets.json" in z.namelist()
        assert json.loads(z.read("project/story.json")) == p

    def altered_library(file):
        art = read(file)
        art["packet"][0]["size"] += 1
        return art

    monkeypatch.setattr(layers, "read", altered_library)
    with pytest.raises(ValueError, match="Stale drawing"):
        verify_build(tmp_path)
