"""Every cable ends in its sockets, keeps its length while the lid turns, and is
on the parts list."""

import csv
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest
from cadbuildr.electronics.cables import section
from test_assembly import bodies, box, open_mates

import penkesu as p
from penkesu import cables


@lru_cache(maxsize=None)
def computer(angle):
    return p.Penkesu(angle, keys=False)


class Hinge:
    """The two halves of the case as links, for the reach check."""

    name, limits = "hinge", (math.radians(p.FLAT), math.radians(p.CLOSED))
    parent, child = cables.TRAY, cables.LID

    def __init__(self):
        self.joints = [self]

    def parent_joint(self, link):
        return self if link == cables.LID else None

    def fk(self, pose):
        return {cables.TRAY: Turn(0.0), cables.LID: Turn(pose.get("hinge", 0.0))}


class Turn:
    def __init__(self, angle):
        self.c, self.s = math.cos(angle), math.sin(angle)

    def apply(self, point):
        x, y, z = point
        z -= p.dims.HINGE_Z
        return x, self.c * y - self.s * z, self.s * y + self.c * z + p.dims.HINGE_Z


def test_every_run_ends_in_a_socket_or_on_a_pad():
    c = computer(p.FLAT)
    assert {r.name for r in c.harness.runs} == {
        "RIBBON", "DISPLAY-POWER", "COMPUTER-POWER", "BATTERY", "SWITCH"}  # fmt: skip
    for run in c.harness.runs:
        for end in (run.start, run.end):
            assert end.target.type.value == "ConnectorPort"
            assert end.label
    assert open_mates(c) == []


def test_the_adapters_stand_in_their_sockets():
    parts = bodies(p.FLAT, False)
    for adapter, host in (("hdmi_adapter_lid", "display"), ("hdmi_adapter_computer", "computer")):
        (lo_a, hi_a), (lo_b, hi_b) = box(parts[adapter]), box(parts[host])
        assert (np.minimum(hi_a, hi_b) - np.maximum(lo_a, lo_b) > 0.5).all()


@pytest.mark.parametrize("angle", [p.FLAT, 90.0, p.CLOSED])
def test_bends_and_lengths(angle):
    assert computer(angle).harness.findings() == []


def test_cables_only_twist_when_the_lid_turns():
    lengths = [[r.length for r in computer(a).harness.runs] for a in (p.FLAT, 90.0, p.CLOSED)]
    assert np.allclose(lengths, lengths[0], atol=0.01)


def test_cables_reach_at_every_angle():
    h = computer(p.FLAT).harness
    h._context = None  # the case frame is the frame of the flat computer
    assert h.reach(Hinge()) == []


def test_the_ribbon_is_the_one_you_can_buy():
    ribbon = computer(p.FLAT).harness["RIBBON"]
    ends = 2 * 3.5  # inside the two sockets
    assert 185.0 < ribbon.length + ends <= 200.0
    assert ribbon.section.pn_for(ribbon.cut_length) == "3561"


def test_the_parts_list_has_every_cable():
    rows = list(csv.DictReader((Path(__file__).parent.parent / "bom/bom.csv").open()))
    wanted = {r["part_number"]: float(r["quantity"]) for r in rows if r["part_number"]}
    h = computer(p.FLAT).harness
    for sku in ("3550", "3552", "3561", "SS-12D1305-G 2"):
        assert wanted[sku] == 1
    plugs = sum(row["housing_pn"] == "USB-MICRO-B-PLUG-SOLDER" for row in h.connector_rows())
    assert wanted["USB-MICRO-B-PLUG-SOLDER"] == plugs == 2
    for name in (cables.PAIR, cables.BATTERY_PAIR):
        cut = sum(r.cut_length for r in h.runs if r.section.name == name)
        assert wanted[section(name).part_number] == pytest.approx(cut)


def test_without_cables():
    parts = p.Penkesu(p.FLAT, keys=False, cables=False)
    assert parts.harness is None
    assert not {"cables", "power_switch"} & {c.name.value for c in parts.components}
