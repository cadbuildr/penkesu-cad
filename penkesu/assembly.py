"""The whole computer. The chassis is fixed; the screen half turns on one hinge
joint, so ``Penkesu(angle)`` shows it closed, open or flat.

Every part is placed by connecting its interface to one of the part it sits on."""

from __future__ import annotations

import math

from cadbuildr.foundation import Assembly, show
from cadbuildr.stdlib.fasteners.inserts.heat_set_insert_part import HeatSetInsert
from cadbuildr.stdlib.fasteners.screws_and_bolts.pan_head_screws_part import PanHeadScrew

from .bought import (
    Battery,
    ChocSwitch,
    HingeCartridge,
    KeyboardBoard,
    Keycap,
    PiZero2W,
    PowerBoost,
    display_module,
)
from .cables import wire
from .chassis import Chassis
from .covers import MidHingeCover, SideHingeCover
from .dims import DEFAULT, SCREW_L, SCREW_SIZE, Case
from .screen import ScreenCase, ScreenPanel

# hinge angle in degrees, from the computer lying flat to the lid on the keys
FLAT, OPEN, CLOSED = 0.0, 60.0, 180.0
LEFT_COVER_L = 39.4


class Penkesu(Assembly):
    """The assembled computer at a hinge ``angle`` between FLAT and CLOSED.

    ``cables`` adds the wiring with its adapters and the power switch. The cables
    follow the sockets of the 7.9 inch display, so a case for another display has
    none."""

    def __init__(self, angle: float = OPEN, case: Case = DEFAULT, keys: bool = True,
                 cables: bool = True):  # fmt: skip
        self.case = case
        self._lower(keys)
        self._upper(angle)
        self.harness = wire(self) if cables and case.display == DEFAULT.display else None

    def put(self, name, part, own, seat):
        """Add ``part`` with its interface ``own`` on the placed interface ``seat``."""
        part.name.value = name
        self.connect(seat, part.interface(own), name=name)
        return part

    def _screws(self, name, holes):
        for i, hole in enumerate(holes):
            screw = PanHeadScrew(size=SCREW_SIZE, length=SCREW_L, with_thread=False)
            self.put(f"{name}_{i}", screw, "head_seat", hole)

    def _inserts(self, name, pockets):
        for i, pocket in enumerate(pockets):
            self.put(f"{name}_{i}", HeatSetInsert(SCREW_SIZE), "seat", pocket)

    def _lower(self, keys):
        chassis = self.chassis = Chassis(self.case)
        chassis.name.value = "chassis"
        self.ground(chassis)
        self.battery, self.computer, self.power_board = Battery(), PiZero2W(), PowerBoost()
        for name, part in (("battery", self.battery), ("computer", self.computer),
                           ("power_board", self.power_board)):  # fmt: skip
            self.put(name, part, "bottom", chassis.interface(name))
        self._inserts("cover_insert", chassis.group("cover_insert"))
        cover = self.put("mid_cover", MidHingeCover(self.case), "seat",
                          chassis.interface("mid_cover_seat"))  # fmt: skip
        self._screws("cover_screw", cover.group("screws"))
        self.cartridges = {
            side: self.put(f"hinge_{side}", HingeCartridge(), "plug",
                            chassis.interface(f"hinge_{side}"))
            for side in ("left", "right")
        }  # fmt: skip
        board = self.put("keyboard", KeyboardBoard(self.case.keyboard), "bottom",
                          chassis.interface("keyboard_ledge"))  # fmt: skip
        if self.case.holes.on_board_holes:
            self._inserts("keyboard_insert", chassis.group("keyboard_insert"))
            self._screws("keyboard_screw", board.group("corners"))
        if keys:
            for row, column in board.keys:
                key = f"{row}_{column}"
                switch = self.put(f"switch_{key}", ChocSwitch(), "board",
                                   board.interface(f"key_{key}"))  # fmt: skip
                self.put(f"keycap_{key}", Keycap(), "stem", switch.interface("cap"))

    def _upper(self, angle):
        screen = self.screen = ScreenCase(self.case)
        screen.name.value = "screen_case"
        turn, flat, closed = (math.radians(a) for a in (angle, FLAT, CLOSED))
        self.hinge = self.connect(
            self.cartridges["right"].interface("pivot"), screen.interface("hinge_right"),
            name="hinge", angle=turn, limits=(flat, closed),
        ).joint  # fmt: skip
        # the left cartridge looks the other way along the same axis
        self.connect(
            self.cartridges["left"].interface("pivot"), screen.interface("hinge_left"),
            name="hinge_left_pivot", angle=-turn, limits=(-closed, -flat),
        )  # fmt: skip
        self._inserts("insert", screen.group("inserts"))
        panel = self.put("screen_panel", ScreenPanel(self.case), "seat",
                          screen.interface("panel_seat"))  # fmt: skip
        self.display = self.put("display", display_module(self.case.display), "glass",
                                panel.interface("display"))  # fmt: skip
        self._screws("panel_screw", panel.group("screws"))
        for side, length in (("left", LEFT_COVER_L), ("right", self.case.side_cover_length)):
            self.put(f"side_cover_{side}", SideHingeCover(length), "seat",
                      screen.interface(f"cover_{side}"))  # fmt: skip


if __name__ == "__main__":
    show(Penkesu())
