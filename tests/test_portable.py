"""Contributors can use the studio without installing private skills."""

import wave

import numpy as np
import pytest

from studio import deliverables, soundtrack, voice
from studio.measure import read, save


def test_bundled_tools_and_measured_captions(tmp_path, monkeypatch):
    monkeypatch.setattr(voice, "_custom", None)
    monkeypatch.setattr(voice, "SCRIPT", tmp_path / "missing.py")
    voice.modules.cache_clear()
    try:
        assert voice.modules() == (soundtrack, deliverables)
        plan = {
            "title": "Small proof",
            "voice": "silent",
            "hold": 1,
            "beats": [
                {
                    "id": "proof",
                    "say": "One two",
                    "motion": "Count",
                    "label": "Count",
                    "seconds": 2,
                    "offset": 1,
                    "captions": [[0, "One"], [1, "two"]],
                }
            ],
        }
        save(tmp_path / "story.json", plan)
        tl, total = voice.audio(tmp_path, plan)
        assert total == 3.22
        assert tl[0]["captions"][1]["start"] == 1
        assert "One two" in (tmp_path / "script.md").read_text("utf8")
        assert (
            "00:00:01,000 --> 00:00:02,000"
            in (tmp_path / "build/captions.srt").read_text()
        )
    finally:
        voice.modules.cache_clear()


def test_mix_fits_pauses_without_changing_spoken_samples(tmp_path):
    beat = {
        "id": "pulse",
        "say": "Listen.",
        "motion": "Flash",
        "marks": {"land": 0.35},
        "tick": "land",
        "gap": 0.4,
    }
    plan = {"voice": "recorded", "hold": 1, "target": 2.3, "beats": [beat]}
    clip = 0.1 * np.sin(440 * np.arange(soundtrack.RATE) * 2 * np.pi / soundtrack.RATE)
    tl, seconds = soundtrack.assemble(plan, [clip], tmp_path)
    assert tl[0]["gap"] == 0.3 and seconds == 2.3
    assert read(tmp_path / "timing.json")["speech"] == 1
    with wave.open(str(tmp_path / "mix.wav")) as f:
        assert f.getnframes() == round(2.3 * soundtrack.RATE)
    mixed = soundtrack.recording(tmp_path / "mix.wav")
    dry = soundtrack.recording(tmp_path / "narration.wav")
    assert np.array_equal(dry[:8000], mixed[:8000])
    assert np.any(mixed[8400:9400] != dry[8400:9400])
    deliverables.waveform(tmp_path, tl)
    assert (tmp_path / "waveform.png").is_file()
    with pytest.raises(ValueError, match="Duration"):
        soundtrack.assemble(dict(plan, target=0.5), [clip], tmp_path)


def test_speech_cache_uses_pronunciation_and_settings(tmp_path):
    class Voice:
        def create(self, text, **options):
            calls.append((text, options["speed"]))
            return np.ones(24000, dtype="f"), 24000

    calls = []
    (tmp_path / ".voice").mkdir()
    b = {"id": "one", "say": "1", "tts": "one"}
    for speed in [1.0, 1.0, 0.8]:
        soundtrack.speech(b, {"voice": "am_puck", "speed": speed}, Voice(), tmp_path)
    assert calls == [("one", 1.0), ("one", 0.8)]
