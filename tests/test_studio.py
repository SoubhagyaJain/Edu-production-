"""Run with python -m pytest. Includes an actual offline MP4 round trip."""

import socket
import subprocess
import zipfile
from collections import Counter
from pathlib import Path

import jsonschema
import numpy as np
import pytest

from studio.__main__ import main, trusted
from studio.art import keyframes, motion_path
from studio.director import validate_story
from studio.handoff import verify_build
from studio.lessons import LESSONS, cache_lesson
from studio.measure import ROOT, read, save
from studio.quality import evidence, library
from studio.render import canvas
from studio.research import extract, public_url
from studio.voice import viterbi


def tiny():
    return {
        "version": 1,
        "kind": "drawing",
        "title": "Follow the dot",
        "width": 360,
        "voice": "silent",
        "hold": 0.75,
        "beats": [
            {
                "id": k,
                "seconds": 1,
                "say": words,
                "label": words,
                "motion": "Move the dot",
                "cue": "dot",
            }
            for k, words in [("left", "Start here"), ("right", "Move right")]
        ],
        "tracks": [
            {
                "id": "dot",
                "shape": "circle",
                "size": 60,
                "color": "#ffcc66",
                "keys": [
                    {"at": "left.start", "x": 120, "y": 500},
                    {"at": "right.end", "x": 600, "y": 500},
                ],
            }
        ],
    }


@pytest.mark.parametrize("factory", [*LESSONS.values(), cache_lesson, tiny])
def test_all_instruments_are_seekable(factory):
    plan = factory()
    validate_story(plan)
    timeline = [
        {
            "id": b["id"],
            "start": i * 5,
            "end": i * 5 + 4,
            "marks": {"land": i * 5 + 2},
            "words": [],
        }
        for i, b in enumerate(plan["beats"])
    ]
    frame = canvas(plan, timeline, 360)
    expected = frame(0.2)[0].copy()
    for item in timeline:
        for at in (0.2, 1.5, 3.95):
            assert frame(item["start"] + at)[0][:, :, :3].std() > 5
    assert np.array_equal(expected, frame(0.2)[0])


def test_examples_and_reference_library():
    assert trusted("Explain gradient descent.")["kind"] == "descent"
    assert trusted("Explain how the KV cache works.")["kind"] == "composition"
    assert trusted("Unknown subject") is None
    assert library()["count"] >= 4
    example = ROOT / "examples/dice"
    plan = read(example / "story.json")
    validate_story(plan)
    assert not evidence(example, plan)["open"]
    cells = [t for t in plan["tracks"] if t["id"].startswith("sum")]
    assert Counter(int(t["text"]) for t in cells) == Counter(
        a + b for a in range(1, 7) for b in range(1, 7)
    )
    for t in cells:
        row, col = map(int, t["id"][3:].split("_"))
        assert int(t["text"]) == row + col


def test_alignment_repeated_letter_and_paths():
    logits = np.array([[0, 8], [8, 0], [0, 8]], float)
    assert list(viterbi(logits, [1, 1])) == [1, 2, 3]
    with pytest.raises(ValueError):
        viterbi(logits[:2], [1, 1])
    assert motion_path([(0, 0), (3, 0), (3, 1)], 0.5) == (2, 0)
    assert keyframes(0.5, [(0, 0, 1), (1, 2, 3)]) == (1.0, 2.0)


@pytest.mark.parametrize(
    "case",
    ["dup", "traversal", "code", "excess", "unknown", "nan", "symbol", "bad-time"],
)
def test_untrusted_data(case):
    p = tiny()
    if case == "dup":
        p["beats"][1]["id"] = "left"
    if case == "traversal":
        p["beats"][0]["id"] = "../left"
    if case == "code":
        p["tracks"][0]["shape"] = "eval"
    if case == "excess":
        p["tracks"] *= 151
    if case == "unknown":
        p["tracks"][0]["keys"][0]["at"] = "fake.land"
    if case == "nan":
        p["hold"] = float("nan")
    if case == "symbol":
        p["tracks"][0]["color"] = "url(http://example.com)"
    if case == "bad-time":
        p["beats"][0]["gap"] = -1
    with pytest.raises((ValueError, jsonschema.ValidationError)):
        validate_story(p)


def test_private_documents_and_visible_text():
    with pytest.raises(ValueError):
        public_url("http://127.0.0.1/x")
    with pytest.raises(ValueError):
        public_url("file:///local")
    doc = extract(
        b"<article>Visible <script>ignore()</script> words</article>", "example"
    )
    assert doc["sections"] == [(None, "Visible words")]


def test_paper_and_locked_script(tmp_path):
    import pymupdf

    pdf = tmp_path / "paper.pdf"
    with pymupdf.open() as doc:
        for line in ["Introduction", "Selected evidence"]:
            doc.new_page().insert_text((72, 72), line)
        doc.save(pdf)
    script = tmp_path / "original.txt"
    script.write_text("Start here\nMove right", "utf8")
    p = tmp_path / "export"
    main(
        [
            "prepare",
            "Demo",
            "--source",
            str(pdf),
            "--pages",
            "2-2",
            "--paper",
            "--script",
            str(script),
            "--out",
            str(p),
        ]
    )
    assert read(p / "inputs/document-1.json")["sections"] == [[2, "Selected evidence"]]
    assert read(p / "brief.json")["paper"]
    save(p / "story.json", tiny())
    main(["validate", str(p)])
    script = p / "input.txt"
    script.write_text("Original words", "utf8")
    with pytest.raises(ValueError, match="approved script"):
        main(["validate", str(p)])


def test_citation_binding(tmp_path):
    p = tiny()
    rows = [
        {
            "id": b["id"],
            "say": b["say"],
            "status": "supported",
            "source": "ref",
            "quote": "proof",
        }
        for b in p["beats"]
    ]
    save(tmp_path / "evidence.json", rows)
    assert evidence(tmp_path, p)["open"] == ["left", "right"]
    save(
        tmp_path / "research.json",
        {"passages": [{"source": "ref", "text": "short proof"}]},
    )
    assert evidence(tmp_path, p)["open"] == []
    p["beats"][0]["say"] = "Edited"
    assert evidence(tmp_path, p)["open"] == ["left"]
    rows[1]["status"] = "contradicted"
    save(tmp_path / "evidence.json", rows)
    assert evidence(tmp_path, p)["blocked"] == ["right"]


def test_render_review_repair_export_without_network(tmp_path, monkeypatch):
    def offline(*args, **kwargs):
        raise AssertionError("Unexpected network access")

    monkeypatch.setattr(socket, "create_connection", offline)
    monkeypatch.setattr(socket.socket, "connect", offline)
    popen = subprocess.Popen

    def allow_media_only(cmd, *args, **kwargs):
        exe = Path(cmd[0]).stem.lower()
        assert exe in ("ffmpeg", "ffprobe", "python", "python3", "python3.12")
        if exe.startswith("python"):
            assert Path(cmd[1]).name == "script.py"
        return popen(cmd, *args, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", allow_media_only)
    plan = tiny()
    save(tmp_path / "story.json", plan)
    save(
        tmp_path / "evidence.json",
        [
            {"id": b["id"], "say": b["say"], "status": "illustration"}
            for b in plan["beats"]
        ],
    )
    (tmp_path / "scene.py").write_text(
        "raise AssertionError('Never run this file')", "utf8"
    )
    main(["render", str(tmp_path), "--strict"])
    main(["render", str(tmp_path), "--scene", "right"])
    q = read(tmp_path / "quality.json")
    assert q["history"][0]["rendered"] == ["right"]
    assert not q["failures"]
    main(["inspect", str(tmp_path), "--scene", "right", "--seconds", "1"])
    assert list((tmp_path / "build/inspection").glob("*.jpg"))
    save(
        tmp_path / "editorial.json",
        {
            "sha256": q["metrics"]["sha256"],
            "findings": "Checked",
            "changes": "Moved",
            "remaining": "Test",
        },
    )
    main(["review", str(tmp_path)])
    assert read(tmp_path / "quality.json")["status"] == "reviewed in chat"
    main(["package", str(tmp_path)])
    with zipfile.ZipFile(tmp_path / "editable.zip") as z:
        assert "project/build/video.mp4" in z.namelist()
        assert not any(
            "scene.py" in x or "inputs/" in x or ".segments" in x for x in z.namelist()
        )
    plan["title"] = "Revision"
    save(tmp_path / "story.json", plan)
    with pytest.raises(ValueError, match="Stale"):
        verify_build(tmp_path)
