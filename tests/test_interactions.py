"""State integrity and encoded-output tests for data-driven interactions."""

from copy import deepcopy

import numpy as np
import pytest

from studio.__main__ import main
from studio.director import validate_story
from studio.field_audit import FieldAudit
from studio.handoff import package, verify_build
from studio.interactions import schedule, validate, window
from studio.measure import ROOT, read, save
from studio.render import canvas
from studio.segments import scene_inputs
from studio.tracks import resolve


def test_reversal_and_title_only_negative_control():
    spec = {
        "fields": {"value": {"xy": [360, 620], "width": 160, "initial": "A"}},
        "events": [
            {"at": "b.land", "set": {"value": "B"}},
            {"at": "b.end", "set": {"value": "A"}},
        ],
    }
    tl = [{"id": "b", "start": 0, "marks": {"land": 1}, "end": 2, "hold": 1}]
    audit = FieldAudit({"interactions": spec}, tl)
    assert [(r["before"], r["after"]) for r in audit.results] == [
        ("A", "B"),
        ("B", "A"),
    ]
    audit.prepare(30)
    black = np.zeros((192, 108, 3), dtype=np.uint8)
    heading = black.copy()
    heading[:45] = 255
    audit.observe(30, black, heading)
    audit.observe(60, black, 255 - black)
    assert [m["after"] for m in audit.missing()] == ["B"]


def test_actual_booking_clears_each_ledger_row():
    spec = read(ROOT / "examples/booking/story.json")["interactions"]
    for event in spec["events"]:
        if "send" not in event:
            continue
        packet = event["send"]
        half = min(148, max(76, len(packet["text"]) * 15 + 25)) / 2
        for x, y in packet["points"]:
            assert 241 <= x - half and x + half <= 443


def test_booking_compared_with_independent_allocation_rule():
    p = read(ROOT / "examples/booking/story.json")
    validate_story(p)
    spec = p["interactions"]
    # One caller requests a single seat twice with identical details.
    for tagged, expected_seats in [(False, 2), (True, 1)]:
        allocated = []
        seen = {}
        for _ in range(2):
            if tagged and "K7" in seen:
                assert seen["K7"] == "A1"
                continue
            allocated.append(f"A{len(allocated) + 1}")
            if tagged:
                seen["K7"] = allocated[-1]
        assert len(allocated) == expected_seats
        state = {k: f["initial"] for k, f in spec["fields"].items()}
        for event in spec["events"]:
            state.update(event.get("set", {}))
            if event["at"] == ("return.land" if tagged else "double.land"):
                break
        assert state["count"] == "2"
        assert state["seat"] == " + ".join(allocated)
        assert [f"A{j}" for j in range(1, 5) if state[f"a{j}"] == "Held"] == allocated


def test_weights_follow_readouts_and_preserve_total():
    p = validate_story(read(ROOT / "examples/scale/story.json"))
    blocks = [t for t in p["tracks"] if t.get("text") == "1 kg"]
    assert len(blocks) == 12
    fields = p["interactions"]["fields"]
    positions = {t["id"]: t["keys"][0]["x"] for t in blocks}
    state = {k: f["initial"] for k, f in fields.items()}
    for cue, expected in [
        (None, [2, 4, 6]),
        ("first.land", [3, 4, 5]),
        ("second.land", [4, 4, 4]),
    ]:
        if cue:
            event = next(e for e in p["interactions"]["events"] if e["at"] == cue)
            state.update(event["set"])
            for t in blocks:
                for key in t["keys"]:
                    if key["at"] == cue and key["offset"] == 0:
                        positions[t["id"]] = key["x"]
        counts = [list(positions.values()).count(x) for x in (150, 360, 570)]
        assert counts == expected and sum(counts) == 12
        assert [state[k] for k in ("left", "middle", "right")] == [
            f"{n} kg" for n in counts
        ]


def sample():
    p = read(ROOT / "examples/relay/story.json")
    p["width"] = 360
    p["interactions"] = {
        "fields": {"n": {"xy": [360, 830], "width": 160, "initial": "Empty"}},
        "events": [
            {"at": "route.land", "expect": {"n": "Empty"}, "set": {"n": "Full"}},
            {"at": "answer.land", "focus": ["n"]},
        ],
    }
    p["layers"][0]["when"] = {"n": "Full"}
    return p


def test_seeking_inherited_state_cross_cut_flight_and_cache_dependencies():
    p = validate_story(sample())
    tl = [
        {
            "id": b["id"],
            "start": i * 4,
            "end": i * 4 + 3,
            "words": [],
            "marks": {"land": i * 4 + 2},
        }
        for i, b in enumerate(p["beats"])
    ]
    fields = p["interactions"]["fields"]
    events = schedule(p["interactions"], tl)
    assert window(fields, events, 2, 2)[0]["n"][0] == "Full"
    assert window(fields, events, 1.99, 1.99)[0]["n"][0] == "Empty"
    draw = canvas(p, tl, 360)
    # The conditional server artwork is in the upper left, separate from the fields.
    after = draw(2)[0][205:285, 35:105].copy()
    assert not np.array_equal(after, draw(1.99)[0][205:285, 35:105])
    assert np.array_equal(after, draw(2)[0][205:285, 35:105])

    def signatures(plan):
        tracks = resolve(plan, tl)
        return [
            scene_inputs(plan, tl, i, tracks, i * 4, i * 4 + 3.96) for i in range(2)
        ]

    original = signatures(p)
    changed = deepcopy(p)
    changed["interactions"]["events"][1]["color"] = "#ffffff"
    assert signatures(changed)[0] == original[0]
    assert signatures(changed)[1] != original[1]
    changed["interactions"]["events"][1]["send"] = {
        "points": [[100, 600], [600, 600]],
        "text": "OK",
        "duration": 3,
    }
    assert signatures(changed)[0] != original[0]
    p["interactions"]["events"][0]["set"]["n"] = "Half"
    assert signatures(p)[1] != original[1]


@pytest.mark.parametrize(
    "change",
    [
        {"expect": {"n": "Full"}},
        {"set": {"missing": "x"}},
        {"meter": True},
        {
            "send": {
                "lost": True,
                "points": [[120, 600], [520, 600]],
                "text": "x",
                "duration": 1,
            }
        },
        {"at": "wrong.start"},
    ],
)
def test_contradictory_events_rejected(change):
    spec = sample()["interactions"]
    spec["events"][0].update(change)
    with pytest.raises(ValueError):
        validate(spec, ["route", "answer"])


def test_bad_measured_timing_rejected():
    spec = sample()["interactions"]
    tl = [
        {"id": "route", "start": 0, "end": 3, "marks": {"land": 2}, "words": []},
        {"id": "answer", "start": 4, "end": 7, "marks": {"land": 6}, "words": []},
    ]
    for at, offset in [
        ("route.missing", 0),
        ("answer.end", 0),
        ("answer.land", -4),
        ("answer.start", -6),
    ]:
        spec["events"][1].update(at=at, offset=offset)
        with pytest.raises(ValueError):
            schedule(spec, tl)


def test_review_gate_and_corrupt_delivery_inputs(tmp_path):
    p = sample()
    save(tmp_path / "story.json", p)
    evidence = read(ROOT / "examples/relay/evidence.json")
    save(tmp_path / "evidence.json", evidence)
    main(["render", str(tmp_path), "--strict"])
    q = read(tmp_path / "quality.json")
    assert q["field_checks"][0]["changed_pixels"] >= 3
    with pytest.raises(ValueError, match="evidence"):
        package(tmp_path)
    save(
        tmp_path / "editorial.json",
        {
            "sha256": q["metrics"]["sha256"],
            "findings": "Fixture",
            "changes": "None",
            "remaining": "Fixture",
        },
    )
    main(["review", str(tmp_path), "--strict"])
    package(tmp_path)
    evidence[-1]["status"] = "contradicted"
    save(tmp_path / "evidence.json", evidence)
    with pytest.raises(ValueError, match="evidence"):
        package(tmp_path)
    (tmp_path / "build/manifest.json").unlink()
    with pytest.raises(ValueError, match="manifest"):
        verify_build(tmp_path)
