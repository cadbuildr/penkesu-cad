"""The lower half: keyboard ledge, bays for the battery and boards, hinge lugs."""

from __future__ import annotations

from cadbuildr.foundation import CompactPolygon, Extrusion, Part, Sketch, make_anchor, show
from cadbuildr.foundation.interfaces import Bore, PlaneFace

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
    LUG_BORE,
    POCKET_R,
    SCREW_SIZE,
    TROUGH_R,
    Case,
)
from .interfaces import face, insert_pocket, tape_seat

FLOOR = 3.0  # thickness under the tray
RIM_Z = 17.5  # top of the side and front walls
LEDGE_Z = 9.5  # the keyboard board rests here
SEAT_Z = 17.3  # the middle hinge cover sits here
SHELL_Z = 20.3  # rim of the barrel under that cover
BAY_INSET = 3.6  # ledge width around the lower bay
POWER_BAY = 23.0  # the 22.86 mm wide power board, its USB port at the right wall
COVER_FOOT_Z = 17.5  # foot of the middle hinge cover, 0.2 above its seat
PI_TAPE = 0.5  # the legs of the computer's HDMI socket stick out below, estimated
SWITCH_BEHIND = 0.8  # face of the power switch behind the outside of the wall
BOSS_R = 3.3  # around a front insert that stands under the board's own hole
SLOPE = 6.0  # the wall climbs this much, at 45 degrees, to the hinge


class Chassis(Part):
    """Tray for the keyboard, battery and boards, in the shared case frame."""

    def __init__(self, case: Case = DEFAULT):
        h, depth = case.half, case.chassis_depth
        px, back = case.pocket[0] / 2, case.keyboard_y
        front = back - case.pocket[1]
        lug_out, lug_in = case.lug

        # outside, up to the hinge axis; the rear edge is hollowed for the barrels
        chamfered_floor(self, -h, h, -depth, 0.0, CORNER_R, -FLOOR, EDGE_CHAMFER)
        slab(self, rounded(-h, h, -depth, 0.0, CORNER_R), EDGE_CHAMFER - FLOOR, HINGE_Z)
        far, top = -depth - 1, HINGE_Z + 1
        along_x(self, [(far, RIM_Z), (back - SLOPE, RIM_Z), (back, HINGE_Z), (back, top),
                       (far, top)], -h - 1, h + 1, cut=True)  # fmt: skip
        rod(self, TROUGH_R, -h - 1, h + 1, HINGE_Z, cut=True)

        # keyboard pocket, and the slope from its rear edge up to the hinge
        slab(self, rounded(-px, px, front, back, (POCKET_R, 1.0)), LEDGE_Z, top, cut=True)
        along_x(self, [(back - 1, RIM_Z), (back, RIM_Z), (back + SLOPE, HINGE_Z),
                       (back + SLOPE, top), (back - 1, top)], -px, px, cut=True)  # fmt: skip

        # lower bay, the power board's bay at its right rear, and the rear bay
        bx, by0, by1 = px - BAY_INSET, front + 2.6, back - BAY_INSET
        slab(self, rounded(-bx, bx, by0, by1, POCKET_R), 0.0, LEDGE_Z + 1, cut=True)
        box(self, bx - 5, px, by1 - POWER_BAY, by1, 0.0, LEDGE_Z + 1, cut=True)
        along_x(self, [(by1 - 1, 0.0), (-4.5, 0.0), (-4.5, 9.0), (back, RIM_Z),
                       (by1 - 1, RIM_Z)], -h + 20.0, -h + 80.0, cut=True)  # fmt: skip

        self._hinge(case, lug_out, lug_in)
        self._openings(case, h, depth, px)

        self.add_anchor(make_anchor("origin"))
        self.add_anchor(make_anchor("bottom", (0.0, -depth / 2, -FLOOR), z_down=True))
        self.add_anchor(make_anchor("tray", (0.0, (by0 + by1) / 2, 0.0)))
        # taped to the floor. The sockets of the computer look at the hinge, the
        # charging port at its opening in the right wall
        shift = 4.0 if case.holes.on_board_holes else 0.0  # clear of the insert boss
        tape_seat(self, "battery", (-bx + 46.0 + shift, by0 + 31.0, 0.0))
        tape_seat(self, "computer", (-bx + 132.0, by0 + 16.0, 0.0), PI_TAPE, turned=True)
        tape_seat(self, "power_board", (px - 18.5, by1 - POWER_BAY / 2, 0.0), turned=True)
        face(self, "keyboard_ledge", (0.0, (front + back) / 2, LEDGE_Z))
        face(self, "mid_cover_seat", (sum(case.mid_cover) / 2, 0.0, COVER_FOOT_Z))
        axis_anchor(self, "hinge", 0.0, HINGE_Z)
        for name, s in (("hinge_left", -1), ("hinge_right", 1)):
            self.add_interface(Bore(d=HINGE_D, fit="glue"), axis_anchor(self, name, s * lug_out, HINGE_Z, s))
        self.paint("#c9c2b4")

    def _hinge(self, case, lug_out, lug_in):
        # seat of the middle cover, and the lower half of the barrel behind it
        x0, x1 = case.tongue[1], lug_in
        box(self, x0, x1, case.keyboard_y - 1, -3.0, SEAT_Z, HINGE_Z + 1, cut=True)
        shell = [(-3.0, SEAT_Z - 1), (0.0, SEAT_Z - 1)] + arc((0.0, HINGE_Z), BARREL_R, -90.0, -32.23) + [(-3.0, SHELL_Z)]  # fmt: skip
        along_x(self, shell, case.mid_cover[0], x1 + 0.1)
        # lugs that take the hinge cartridges
        for s in (-1, 1):
            a, b = sorted((s * lug_in, s * lug_out))
            rod(self, BARREL_R, a, b, HINGE_Z)
            along_x(self, [(-7.0, 16.0), (0.0, 16.0), (0.0, HINGE_Z), (-7.0, HINGE_Z)], a, b)
            a, b = sorted((s * (lug_out - LUG_BORE), s * (lug_out + 0.5)))
            rod(self, HINGE_R, a, b, HINGE_Z, cut=True)
        # way up for the display cable
        c = sum(case.mid_cover) / 2
        back = case.keyboard_y - BAY_INSET - 1
        along_x(self, [(back, 0.0), (-5.0, 0.0), (-5.0, 16.5), (-4.2, SEAT_Z), (-1.2, SEAT_Z),
                       (-1.2, 18.5), (0.8, 20.5), (0.8, 21.0), (back, 21.0)],
                c - 15.0, c + 15.0, cut=True)  # fmt: skip

    def _openings(self, case, h, depth, px):
        # finger notch in the front wall
        notch = rounded(-22.8, 23.2, 13.0, RIM_Z + 10, (1.5, 0))
        self.add_operation(
            Extrusion(
                CompactPolygon.from_points(Sketch(self.xz()), notch),
                start=depth - case.front_wall - 0.5,
                end=depth + 1,
                cut=True,
            )
        )
        # power switch, then the charging port in line with the power board's bay
        box(self, px - 4, h + 1, -69.0, -60.0, 3.0, 7.0, cut=True)
        # glued in with only its lever outside, looking inwards
        switch = make_anchor("power_switch", (h - SWITCH_BEHIND, -64.5, 5.0),
                             z_axis=(-1, 0, 0), x_axis=(0, 1, 0))  # fmt: skip
        self.add_interface(PlaneFace(name="power_switch"), self.add_anchor(switch))
        y = case.keyboard_y - BAY_INSET - POWER_BAY / 2 + 0.1
        box(self, px - 1, h + 1, y - 4.15, y + 4.15, 1.0, 5.3, cut=True)
        holes = case.holes
        for group, spots, z, deep in (
            ("cover_insert", case.cover_screws, SEAT_Z, holes.cover_insert_depth),
            ("keyboard_insert", case.keyboard_screws, LEDGE_Z, holes.keyboard_insert_depth),
        ):
            for i, (x, y) in enumerate(spots):
                if group == "keyboard_insert" and holes.on_board_holes:
                    pin(self, (x, y), 2 * BOSS_R, -0.5, LEDGE_Z)
                pin(self, (x, y), holes.insert_d, z - deep, z + 1, cut=True)
                insert_pocket(self, f"{group}_{i}", (x, y, z), deep, group, SCREW_SIZE)


if __name__ == "__main__":
    show(Chassis())
