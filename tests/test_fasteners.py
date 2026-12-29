"""Every hole that takes a fastener has one, and the fastener holds."""

import csv
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest
from cadbuildr.stdlib.fasteners.inserts.heat_set_insert_part import HeatSetInsert
from cadbuildr.stdlib.fasteners.screws_and_bolts.pan_head_screws_part import PanHeadScrew
from test_assembly import bodies, box, built, clashes, open_mates

import penkesu as p

DRAWN, FITTED = p.DEFAULT.holes, p.FITTED
HEAD_H = PanHeadScrew.TABLE["M2"]["k"]
HEAD_D = PanHeadScrew.TABLE["M2"]["dk"]
INSERT_L = HeatSetInsert.TABLE["M2"]["l"]
D = 2.0

# screws, their inserts, the part under the heads
JOINTS = [("panel_screw", "insert", "screen_panel", 4), ("cover_screw", "cover_insert", "mid_cover", 2)]
KEYBOARD = ("keyboard_screw", "keyboard_insert", "keyboard", 2)


def joints(holes):
    return JOINTS + ([KEYBOARD] if holes.on_board_holes else [])


@lru_cache(maxsize=None)
def computer(holes):
    return p.Penkesu(p.FLAT, p.Case(holes=holes), keys=False)


def count(holes, prefix):
    names = [c.name.value.rpartition("_") for c in computer(holes).components]
    return sum(a == prefix and b.isdigit() for a, _, b in names)


def bom(kind):
    path = Path(__file__).parent.parent / "bom/bom.csv"
    return [r for r in csv.DictReader(path.open()) if kind in r["notes"]]


both = pytest.mark.parametrize("holes", [DRAWN, FITTED], ids=["drawn", "fitted"])


@both
def test_every_mate_closes(holes):
    assert open_mates(computer(holes)) == []


@both
def test_every_pocket_has_an_insert_and_a_screw(holes):
    c = computer(holes)
    pockets = Counter(
        i.group.value for part in (c.chassis, c.screen) for i in part.interfaces
        if i.type.value == "InsertPocket"
    )  # fmt: skip
    assert pockets == {"inserts": 4, "cover_insert": 2, "keyboard_insert": 2}
    for screw, insert, _, n in joints(holes):
        assert count(holes, screw) == count(holes, insert) == n


def test_the_parts_list_counts_what_is_there():
    for kind in ("PanHeadScrew", "HeatSetInsert"):
        always, optional = (int(r["quantity"]) for r in bom(kind))
        prefixes = [j[0 if kind == "PanHeadScrew" else 1] for j in JOINTS + [KEYBOARD]]
        assert sum(count(DRAWN, x) for x in prefixes) == always
        assert sum(count(FITTED, x) for x in prefixes) == always + optional


@both
def test_screws_reach_their_inserts(holes):
    parts = bodies(p.FLAT, False, holes)
    for screw, insert, _, n in joints(holes):
        for i in range(n):
            lo, hi = box(parts[f"{screw}_{i}"])
            a, b = box(parts[f"{insert}_{i}"])
            assert (lo + hi)[:2] / 2 == pytest.approx((a + b)[:2] / 2, abs=0.02)
            assert min(b[2], hi[2]) - max(a[2], lo[2]) >= 1.3 * D  # brass thread in use


@both
def test_heads_sit_on_their_faces(holes):
    parts, case = bodies(p.FLAT, False, holes), p.Case(holes=holes)
    seats = {"panel_screw": 21.5, "cover_screw": 20.5, "keyboard_screw": 9.5 + case.keyboard.thickness}
    for screw, _, _, n in joints(holes):
        for i in range(n):
            assert box(parts[f"{screw}_{i}"])[1][2] - HEAD_H == pytest.approx(seats[screw], abs=0.02)


def test_fitted_holes_take_the_screws():
    h, tops = FITTED, {"cover_insert": 17.3, "keyboard_insert": 9.5}
    assert h.head_d > HEAD_D
    parts = bodies(p.FLAT, False, h)
    for screw, insert, _, _ in (JOINTS[1], KEYBOARD):
        depth = getattr(h, f"{insert}_depth")
        assert depth > INSERT_L
        assert box(parts[f"{screw}_0"])[0][2] > tops[insert] - depth  # does not bottom out
    # screws touch nothing but the brass threads; inserts bite only where their knurl does
    assert clashes(built(p.FLAT, False, h)) == {}


def test_a_shifted_screw_is_seen():
    low, high = box(bodies(p.FLAT, False, FITTED)["cover_screw_0"])
    computer = p.Penkesu(p.FLAT, p.Case(holes=FITTED), keys=False)
    stray = PanHeadScrew("M2", 6, with_thread=False)
    stray.name.value = "stray"
    x, y = (low + high)[:2] / 2
    computer.add_component(stray, at=(float(x) + 0.6, float(y), float(low[2])))
    assert ("mid_cover", "stray") in clashes(computer)


def test_front_inserts_follow_the_board():
    drawn, fitted = p.DEFAULT, p.Case(holes=FITTED)
    assert np.allclose(fitted.keyboard_screws, fitted.board_corner_holes)
    offset = np.subtract(drawn.keyboard_screws, drawn.board_corner_holes)
    assert np.abs(offset) == pytest.approx(np.full((2, 2), (1.0, 0.95)), abs=0.01)
