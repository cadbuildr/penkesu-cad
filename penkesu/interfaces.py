"""Where one part meets another. Screws, inserts, bores, pivots and flat faces
use the types of CADbuildr foundation and stdlib; tape is added here."""

from __future__ import annotations

from cadbuildr.foundation import make_anchor
from cadbuildr.foundation.interfaces import Interface, PlaneFace, ScrewHole, mate_rule
from cadbuildr.foundation.interfaces.rules import Mate
from cadbuildr.stdlib.interfaces import InsertPocket


class TapeSeat(Interface):
    """A place on a floor where a board or a battery is held with ``tape`` mm of
    double-sided tape (+Z out of the floor, +X along the part)."""

    PARAMS = ("holds", "tape")
    ROLE = "female"


@mate_rule(TapeSeat, PlaneFace)
def taped_down(seat, face, ctx):
    """A flat underside on its tape."""
    return Mate(at=(0.0, 0.0, float(seat.tape or 0.0)))


def face(part, name, xyz=(0.0, 0.0, 0.0), z_down=False):
    """A flat face other parts sit on, or that sits on another part."""
    a = part.add_anchor(make_anchor(name, xyz, z_down=z_down))
    part.add_interface(PlaneFace(name=name), a)
    return a


def tape_seat(part, name, xyz, tape=0.0, turned=False):
    """A tape seat; ``turned`` by half a turn about Z."""
    x = -1.0 if turned else 1.0
    a = part.add_anchor(make_anchor(name, xyz, z_axis=(0, 0, 1), x_axis=(x, 0, 0)))
    part.add_interface(TapeSeat(holds=name, tape=tape), a)
    return a


def screw_hole(part, name, xyz, depth, group, size):
    """A through hole a screw head lands on; ``depth`` is what the screw clamps."""
    a = part.add_anchor(make_anchor(name, xyz))
    part.add_interface(ScrewHole(size=size, depth=depth, thread=False, drilled=True), a, group=group)
    return a


def insert_pocket(part, name, xyz, depth, group, size):
    """The mouth of a blind hole for a heat-set insert."""
    a = part.add_anchor(make_anchor(name, xyz))
    part.add_interface(InsertPocket(size=size, depth=depth), a, group=group)
    return a
