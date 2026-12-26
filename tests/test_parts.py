"""Every part builds, is closed, is one solid and has the expected size."""

import dataclasses

import castiron
import numpy as np
import pytest
import trimesh

import penkesu as p
from penkesu.dims import Case, Display

SIZES = [
    (p.Chassis, {}, (225.6, 101.0, 32.5)),
    (p.ScreenCase, {}, (225.6, 101.06, 29.66)),
    (p.ScreenPanel, {}, (219.2, 97.8, 9.0)),
    (p.SideHingeCover, {}, (39.6, 12.0, 6.2)),
    (p.SideHingeCover, {"length": 39.4}, (39.4, 12.0, 6.2)),
    (p.MidHingeCover, {}, (41.6, 19.0, 12.0)),
    (p.Battery, {}, (90.0, 60.0, 6.0)),
    (p.DisplayModule, {}, (207.78, 69.8, 16.5)),
    (p.KeyboardBoard, {}, (220.0, 78.5, 1.6)),
    (p.ChocSwitch, {}, (15.0, 15.0, 8.0)),
    (p.Keycap, {}, (17.5, 16.5, 3.5)),
    (p.HingeCartridge, {}, (19.7, 5.8, 5.8)),
    (p.PowerBoost, {}, (36.07, 22.86, 6.6)),
    (p.ProMicro, {}, (33.02, 17.78, 4.3)),
    (p.PiZero2W, {}, (65.0, 30.0, 5.9)),
]


def mesh(part):
    bodies = [
        trimesh.Trimesh(np.reshape(d["vertices"], (-1, 3)), np.reshape(d["triangles"], (-1, 3)))
        for d in castiron.compile_meshes(part)
    ]
    assert len(bodies) == 1
    return bodies[0]


@pytest.mark.parametrize("make,args,size", SIZES, ids=lambda v: getattr(v, "__name__", ""))
def test_builds_closed_and_sized(make, args, size):
    m = mesh(make(**args))
    assert m.is_watertight
    assert m.body_count == 1
    assert tuple(m.extents) == pytest.approx(size, abs=0.12)


def test_case_follows_the_display():
    wide = Case(display=dataclasses.replace(Display(), width=230.0, height=75.0, active_width=213.0))
    assert wide.width > p.DEFAULT.width
    assert wide.nest == (230.02, 75.2)
    for make in (p.Chassis, p.ScreenCase, p.ScreenPanel):
        m = mesh(make(wide))
        assert m.is_watertight and m.body_count == 1
    assert mesh(p.ScreenCase(wide)).extents[0] == pytest.approx(wide.width, abs=0.05)


def test_mating_holes_share_positions():
    c = p.DEFAULT
    assert len(c.screen_screws) == 4 and len(c.cover_screws) == 2
    a, b = c.mid_cover
    assert all(a < x < b for x, _ in c.cover_screws)


def test_bought_parts_fit_their_pockets():
    c = p.DEFAULT
    assert c.nest[0] > c.display.width and c.nest[1] > c.display.height
    assert c.pocket[0] > c.keyboard.width and c.pocket[1] > c.keyboard.height
    # the display's sockets stay clear of the screen case floor
    assert 20.5 - c.display.depth > 2.5
