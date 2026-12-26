"""The three hinge covers. Each has its origin on the hinge axis, X along it."""

from __future__ import annotations

from cadbuildr.foundation import Part, make_anchor, show

from ._geom import along_x, arc, axis_anchor, pin, screw_anchor
from .dims import (
    BARREL_R,
    COVER_R,
    DEFAULT,
    HEAD_D,
    HINGE_R,
    HINGE_Z,
    SCREW_HOLE_D,
    SPLIT_Z,
    Case,
)

O = (0.0, 0.0)


class SideHingeCover(Part):
    """Half barrel that closes a hinge cartridge into the screen case. The same
    part serves the left and the right side; only ``length`` differs."""

    def __init__(self, length: float = DEFAULT.side_cover_length):
        z = SPLIT_Z - HINGE_Z
        y, yi = (BARREL_R**2 - z * z) ** 0.5, (COVER_R**2 - z * z) ** 0.5
        ring = [(y, z)] + arc(O, BARREL_R, 0, 180) + [(-y, z), (-yi, z)] + arc(O, COVER_R, 180, 0) + [(yi, z)]  # fmt: skip
        along_x(self, ring, -length / 2, length / 2)
        self.length = length
        self.add_anchor(make_anchor("seat", (0.0, 0.0, z), z_down=True))
        axis_anchor(self, "axis", 0.0, 0.0)
        self.paint("#c9c2b4")


class MidHingeCover(Part):
    """Screwed cover over the display cable, with the middle of the barrel."""

    FOOT = 17.5 - HINGE_Z
    HEAD_Z = 20.5 - HINGE_Z  # under the screw heads
    CABLE_W = 30.0

    def __init__(self, case: Case = DEFAULT):
        a, b = case.mid_cover
        half = (b - a) / 2
        foot, lip = self.FOOT, self.HEAD_Z
        body = (
            [(-3.0, foot)] + arc(O, HINGE_R, 180, 0) + [(3.0, lip)]
            + arc(O, BARREL_R, -30, 180) + [(-7.0, 0.0), (-13.0, foot)]
        )  # fmt: skip
        along_x(self, body, -half, half)
        w = self.CABLE_W / 2
        along_x(self, [(-10.7, foot - 0.5), (-2.0, foot - 0.5), (-1.0, 1.0), (-2.42, 1.78)],
                -w, w, cut=True)  # fmt: skip
        for i, (x, y) in enumerate(case.cover_screws):
            x -= (a + b) / 2
            pin(self, (x, y), SCREW_HOLE_D, foot - 1, 1.0, cut=True)
            pin(self, (x, y), HEAD_D, lip, 6.0, cut=True)
            screw_anchor(self, f"screw_{i}", (x, y, lip), lip - foot, False, "mid_cover")
        axis_anchor(self, "axis", 0.0, 0.0)
        self.add_anchor(make_anchor("seat", (0.0, 0.0, 0.0)))
        self.paint("#c9c2b4")


if __name__ == "__main__":
    show(MidHingeCover())
