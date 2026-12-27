"""The upper half: the screen case and the bezel panel that closes it."""

from __future__ import annotations

import math

from cadbuildr.foundation import Circle, Loft, Part, Point, Sketch, make_anchor, show
from cadbuildr.foundation.interfaces import PivotHole

from ._geom import (
    along_x,
    arc,
    axis_anchor,
    box,
    chamfered_floor,
    pin,
    rod,
    rounded,
    slab,
)
from .dims import (
    BARREL_R,
    CORNER_R,
    DEFAULT,
    EDGE_CHAMFER,
    HINGE_D,
    HINGE_R,
    HINGE_Z,
    POCKET_R,
    SCREW_HOLE_D,
    SCREW_SIZE,
    SPLIT_Z,
    TROUGH_R,
    Case,
)
from .interfaces import face, insert_pocket, screw_hole

RIM_Z = 29.3
FLOOR_Z = 2.5
POST_Z = 20.0  # top of the ribs and screw posts
PAD_Z = 6.0  # pads behind the display
SHELL_Z = 20.3  # the panel's tongue takes over above this
POST_R = 4.0
PANEL_Z = (20.5, 22.5)
CAP_R, CAP_Y = 6.16, 0.1  # end discs of the barrels: radius, offset
CABLE_X = (-16.2, 13.8)
# pads (x0, x1) from the display centre, and their Y range from the nest's far edge
PADS_X = ((-77.9, -25.9), (14.1, 51.9))
PADS_Y = (12.0, 0.0)
RECESS = (-20.0, 20.0, 2.0, 5.7)  # relief for the HDMI plug: x0, x1, y0, y1


class ScreenCase(Part):
    """Back shell of the screen, in the shared case frame."""

    def __init__(self, case: Case = DEFAULT):
        h, depth, wall, rail = case.half, case.screen_depth, case.screen_wall, case.rail
        # shell, with the side walls stepping down to the hinge at 45 degrees
        chamfered_floor(self, -h, h, 0.0, depth, CORNER_R, 0.0, EDGE_CHAMFER)
        slab(self, rounded(-h, h, 0.0, depth, CORNER_R), EDGE_CHAMFER, RIM_Z)
        top = RIM_Z + 1
        along_x(self, [(-1.0, SPLIT_Z), (13.0, SPLIT_Z), (13.0, HINGE_Z), (18.8, RIM_Z),
                       (18.8, top), (-1.0, top)], -h - 1, h + 1, cut=True)  # fmt: skip
        slab(self, rounded(-h + wall, h - wall, rail, depth - wall, POCKET_R), FLOOR_Z, top, cut=True)
        self._display_supports(case)
        self._hinge(case)

        cx, cy = case.nest_centre
        self.add_anchor(make_anchor("origin"))
        self.add_anchor(make_anchor("back", (0.0, depth / 2, 0.0), z_down=True))
        face(self, "panel_seat", (cx, cy, PANEL_Z[0]))
        axis_anchor(self, "hinge", 0.0, HINGE_Z)
        for name, s in (("hinge_left", -1), ("hinge_right", 1)):
            # +Z out of the barrel, towards the chassis lug
            self.add_interface(PivotHole(d=HINGE_D), axis_anchor(self, name, s * case.side_barrel, HINGE_Z, -s))
        for name, s in (("cover_left", -1), ("cover_right", 1)):
            x = s * (h - wall + case.side_barrel) / 2
            face(self, name, (x, 0.0, SPLIT_Z))
        for i, (x, y) in enumerate(case.screen_screws):
            insert_pocket(self, f"insert_{i}", (x, y, POST_Z), 17.0, "inserts", SCREW_SIZE)
        self.paint("#c9c2b4")

    def _display_supports(self, case):
        for x, y in case.screen_screws:
            pin(self, (x, y), 2 * POST_R, FLOOR_Z - 0.5, POST_Z)
            pin(self, (x, y), case.holes.insert_d, FLOOR_Z + 0.5, POST_Z + 1, cut=True)
        cx, cy = case.nest_centre
        w, d, t = case.nest[0] / 2, case.nest[1] / 2, case.rib
        z = (FLOOR_Z - 0.5, POST_Z)
        near, far = cy - d, cy + d
        # beside the hinge: two long ribs, open in the middle for the plug
        box(self, cx - w + 8.35, cx - 20.0, near - t, near, *z)
        box(self, cx + 20.0, cx + w - 8.35, near - t, near, *z)
        # far edge
        box(self, cx - w + 8.35, cx - w + 28.35, far, far + t, *z)
        box(self, cx + w - 28.35, cx + w - 8.35, far, far + t, *z)
        # ends, two ribs each
        for x0 in (cx - w - t, cx + w):
            for y0 in (near + 5.7, far - 26.0):
                box(self, x0, x0 + t, y0, y0 + 15.0, *z)
        for x0, x1 in PADS_X:
            box(self, cx + x0, cx + x1, far - PADS_Y[0], far - PADS_Y[1], z[0], PAD_Z)
        x0, x1, y0, y1 = RECESS
        box(self, cx + x0, cx + x1, near - y0, near + y1, 2.0, FLOOR_Z + 0.1, cut=True)

    def _hinge(self, case):
        h, wall, rail, inner = case.half, case.screen_wall, case.rail, case.side_barrel
        t0, t1 = case.tongue
        # groove the chassis barrels turn in, except under the case's own barrels
        rod(self, TROUGH_R, -h - 1, h + 1, HINGE_Z, cut=True)
        root = [(0.0, HINGE_Z - BARREL_R - 1), (rail, HINGE_Z - BARREL_R - 1)]
        a = math.degrees(math.asin((HINGE_Z - SPLIT_Z) / BARREL_R))
        side = root + [(rail, SPLIT_Z)] + arc((0.0, HINGE_Z), BARREL_R, 180 + a, 270)
        for s in (-1, 1):
            x0, x1 = sorted((s * inner, s * (h - 0.9)))
            along_x(self, side, x0, x1)
            x0, x1 = sorted((s * inner - s, s * (h - wall)))
            rod(self, HINGE_R, x0, x1, HINGE_Z, cut=True)
            self._end_cap(s, h, wall)
        a = math.degrees(math.asin((HINGE_Z - SHELL_Z) / BARREL_R))
        shell = root + [(rail, SHELL_Z)] + arc((0.0, HINGE_Z), BARREL_R, 180 + a, 270)
        box(self, t0 - 0.2, t1 + 0.2, -7.0, rail + 0.1, SHELL_Z, RIM_Z, cut=True)
        along_x(self, shell, t0, t1)
        # groove for the display cable
        along_x(self, [(rail + 0.1, 14.9), (5.0, 18.0), (1.2, 18.0), (1.2, 18.5), (-0.6, SHELL_Z),
                       (-0.6, SHELL_Z + 1), (rail + 0.1, SHELL_Z + 1)], *CABLE_X, cut=True)  # fmt: skip

    def _end_cap(self, s, h, wall):
        """Disc that closes the barrel at the side wall, with a softened rim. It
        stands a little proud of the barrel, away from the chassis."""
        def disc(x, r):
            sk = Sketch(self.yz().get_parallel_plane(float(s * x)))
            return Circle(Point(sk, CAP_Y, HINGE_Z), r)

        for (xa, ra), (xb, rb) in (((h - wall, CAP_R), (h - 0.9, CAP_R)),
                                   ((h - 0.9, CAP_R), (h, CAP_R - 0.9))):  # fmt: skip
            self.add_operation(Loft([disc(xa, ra), disc(xb, rb)], ruled=True))


class ScreenPanel(Part):
    """Bezel over the display, with the upper half of the middle barrel."""

    MARGIN = 0.2  # to the walls of the screen case

    def __init__(self, case: Case = DEFAULT):
        z0, z1 = PANEL_Z
        x = case.half - case.screen_wall - self.MARGIN
        y0, y1 = case.rail + self.MARGIN, case.screen_depth - case.screen_wall - self.MARGIN
        slab(self, rounded(-x, x, y0, y1, POCKET_R), z0, z1)

        o, rail = (0.0, HINGE_Z), case.rail
        a = math.degrees(math.asin((HINGE_Z - z0) / BARREL_R))
        b = math.degrees(math.asin((HINGE_Z - SPLIT_Z) / BARREL_R))
        tongue = (
            [(-3.0, z0)] + arc(o, BARREL_R, 180 + a, -b)
            + [(rail, SPLIT_Z), (rail, z1), (rail + 1, z1), (rail + 1, z0), (5.0, z0),
               (3.0, z1)] + arc(o, HINGE_R, 0, 180)
        )  # fmt: skip
        along_x(self, tongue, *case.tongue)

        cx, cy = case.nest_centre
        w, d = case.window
        box(self, cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0 - 1, z1 + 1, cut=True)
        for i, (sx, sy) in enumerate(case.screen_screws):
            pin(self, (sx, sy), SCREW_HOLE_D, z0 - 1, z1 + 1, cut=True)
            pin(self, (sx, sy), case.holes.head_d, z0 + 1.0, z1 + 1, cut=True)
            screw_hole(self, f"screw_{i}", (sx, sy, z0 + 1.0), 1.0, "screws", SCREW_SIZE)
        self.add_anchor(make_anchor("origin"))
        face(self, "seat", (cx, cy, z0), z_down=True)
        face(self, "display", (cx, cy, z0), z_down=True)
        self.paint("#1d1d1f")


if __name__ == "__main__":
    show(ScreenCase())
