"""Small independent controls for the illustrations and their mathematical claims."""

from math import isclose, log, pi, prod, sqrt

import pytest

from studio.__main__ import main, trusted
from studio.director import validate_document, validate_story
from studio.measure import read
from studio.quality import evidence
from studio.riemann import (
    PRIMES,
    WEIGHTS,
    ZERO,
    derivatives,
    integral_table,
    lemniscate,
    orbit,
    point,
    wave,
    zeta,
)
from studio.riemann_lesson import make_plan, records


def test_counting_and_overflow():
    factors = (3, 5, 7)
    assert min(i for i in range(1, 110) if all(i % j == 0 for j in factors)) == prod(
        factors
    )
    assert 6 < prod((3, 6)) and 6 % 3 == 0
    assert len({point(j) for j in range(105)}) == 105
    assert sum(point(j)[1] > 771 for j in range(105)) == 5
    assert sum(p <= 40 for p in PRIMES) == 12
    assert sum(p <= 200 for p in PRIMES) == 46
    assert WEIGHTS[2] == WEIGHTS[4] == WEIGHTS[8] == log(2)
    assert 6 not in WEIGHTS
    assert isclose(integral_table(40)[17], 8.52, abs_tol=0.005)


def test_analytic_path():
    assert abs(zeta(2) - pi**2 / 6) < 1e-13
    assert abs(zeta(0.5 + 14j)) > 0.10
    assert abs(orbit()[-1]) < 1e-10
    assert all(abs(zeta(0.5 + 1j * t)) < 1e-7 for t in ZERO)
    assert max(z.real for z in orbit()) < 1.6
    assert max(abs(z.imag) for z in orbit()) < 0.9
    for x in (2, 6, 50, 64):
        assert abs(wave(x)) <= 2 * sqrt(x) / abs(0.5 + 1j * ZERO[0])


def test_model_is_separate_from_the_filter():
    assert derivatives(13)[1::4] == [1, -12, 3024, -4390848]
    assert derivatives(9)[-1] == 2**4 * 3**3 * 7
    assert derivatives(5)[-1] % 7 != 0
    assert lemniscate()[200] == (0, 0)
    assert max(y for _, y in lemniscate()) == pytest.approx(1, abs=1e-5)
    d = 9239
    residues = {j * j % d for j in range(d)}
    for n in (18481, 258721, d):
        assert all(n % k for k in range(2, int(sqrt(n)) + 1))
    assert 18481 % 18480 == 258721 % 18480 == 1
    assert 18481 % d in residues
    assert 258721 % d not in residues


def test_instrument_contract():
    plan = make_plan()
    validate_story(plan)
    validate_document("evidence", list(records(plan)))
    plan["beats"].pop()
    with pytest.raises(ValueError, match="remain in order"):
        validate_story(plan)


def test_replay_writes_sources_for_each_beat(tmp_path):
    main(["make", "riemann", "--plan-only", "--out", str(tmp_path)])
    plan = read(tmp_path / "story.json")
    assert plan == trusted("Explain the Riemann hypothesis.")
    assert read(tmp_path / "evidence.json") == list(records(plan))
    assert not evidence(tmp_path, plan)["open"]
    plan["beats"][0]["say"] = "A different claim."
    assert evidence(tmp_path, plan)["open"] == ["hook"]
