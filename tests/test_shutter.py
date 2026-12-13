"""Physical checks on the illustration, independent of its outline solver."""

import math
from types import SimpleNamespace

import numpy as np
import pytest
import skia as sk

from studio.cinema import aperture, layer, spin_exposure
from studio.shutter import project


@pytest.mark.parametrize("mid, travel", [(0, 120), (27, 60), (-14, -90), (15, 0)])
def test_row_exposure_reconstructs_the_rigid_propeller(mid, travel):
    points = [(16, -242), (-14, 37), (0, 0), (20, 170), (-10, 250)]
    image = project(points, mid, travel)
    for (x, y), (u, v) in zip(points, image):
        # Inverse rotate the captured vertex by its own row time.
        angle = math.radians(mid + travel * v / 600)
        c, s = math.cos(angle), math.sin(angle)
        assert (u * c + v * s, v * c - u * s) == pytest.approx((x, y))


def test_halving_the_readout_reduces_this_bend_at_fixed_speed():
    tips = [(0, -236), (0, 236)]
    offsets = []
    for ms in [20, 10, 0]:
        image = project(tips, 0, 360 * ms / 60)
        assert image[0, 0] == pytest.approx(image[1, 0])
        assert image[0, 1] == pytest.approx(-image[1, 1])
        np.testing.assert_allclose(np.linalg.norm(image, axis=1), 236)
        offsets.append(image[0, 0])
    assert offsets[0] < offsets[1] < offsets[2] == 0


def test_reject_ambiguous_scan_instead_of_drawing_a_false_outline():
    with pytest.raises(ValueError, match="single-valued"):
        project([(0, 251)], 0, 180)


def test_spinning_highlight_spreads_evenly_and_respects_the_window():
    surface = sk.Surface(100, 100)
    s = SimpleNamespace(c=surface.getCanvas())
    s.c.clear(sk.ColorBLACK)
    white = sk.Paint(Color=sk.ColorWHITE, AntiAlias=True)

    def spoke(stage):
        stage.c.drawRect(sk.Rect.MakeXYWH(-4, -40, 8, 44), white)

    saves = s.c.getSaveCount()
    with layer(s, 50, 50), aperture(s, -25, -34, 50, 50):
        spin_exposure(s, spoke, 0, 60, 44)
    assert s.c.getSaveCount() == saves
    pixels = surface.toarray()[:, :, 0]
    assert pixels[:16].max() == 0
    assert pixels[49, 50] >= 250
    # The off-axis sample sees light only for part of the exposure.
    assert 10 < pixels[23, 40] < 180
    np.testing.assert_allclose(pixels[23, 40], pixels[23, 59], atol=3)
