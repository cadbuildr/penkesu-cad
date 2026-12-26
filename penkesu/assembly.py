"""The whole computer. The chassis is fixed; the screen half turns on one hinge
joint, so ``Penkesu(angle)`` shows it closed, open or flat."""

from __future__ import annotations

import math

from cadbuildr.foundation import (
    Assembly,
    BoolParameter,
    FloatParameter,
    JointLimits,
    RevoluteJoint,
    RigidJoint,
    show,
)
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
from .chassis import Chassis
from .covers import MidHingeCover, SideHingeCover
from .dims import DEFAULT, SCREW_SIZE, Case
from .screen import ScreenCase, ScreenPanel

# hinge angle in degrees, from the computer lying flat to the lid on the keys
FLAT, OPEN, CLOSED = 0.0, 60.0, 180.0
SCREW_L = 6
LEFT_COVER_L = 39.4
TAPE = 0.5  # under the computer: the legs of its HDMI socket stick out below, estimated


class Penkesu(Assembly):
    """The assembled computer at a hinge ``angle`` between FLAT and CLOSED."""

    def __init__(self, angle: float = OPEN, case: Case = DEFAULT, keys: bool = True):
        self.case = case
        self._lower(keys)
        self._upper(angle)

    def _put(self, name, part, on, by, flip=True):
        """Fasten ``part`` by its anchor ``by`` onto the placed anchor ``on``."""
        part.name.value = name
        self.add_joint(RigidJoint(on, part.anchor(by), flip=BoolParameter(value=flip)))
        return part

    def _screws(self, name, holder, count):
        for i in range(count):
            screw = PanHeadScrew(size=SCREW_SIZE, length=SCREW_L, with_thread=False)
            self._put(f"{name}_{i}", screw, holder.anchor(f"screw_{i}"), "head_seat")

    def _lower(self, keys):
        chassis = self.chassis = Chassis(self.case)
        chassis.name.value = "chassis"
        self.add_component(chassis)
        self._put("battery", Battery(), chassis.anchor("battery"), "bottom")
        # sockets of the computer towards the hinge, the charging port towards the
        # opening in the right wall
        self.computer, self.power_board = PiZero2W(), PowerBoost()
        for name, part, lift in (("computer", self.computer, TAPE),
                                 ("power_board", self.power_board, 0.0)):  # fmt: skip
            seat = chassis.anchor(name).offset([0.0, 0.0, lift], name=f"{name}_tape")
            self._put(name, part, seat.rotated(math.pi, name=f"{name}_turned"), "bottom")
        cover = self._put("mid_cover", MidHingeCover(self.case),
                          chassis.anchor("mid_cover_seat"), "seat", flip=False)  # fmt: skip
        self._screws("cover_screw", cover, len(self.case.cover_screws))
        for side in ("left", "right"):
            self._put(f"hinge_{side}", HingeCartridge(), chassis.anchor(f"hinge_{side}"),
                      "body", flip=False)  # fmt: skip
        board = self._put("keyboard", KeyboardBoard(self.case.keyboard),
                          chassis.anchor("keyboard_ledge"), "bottom")  # fmt: skip
        if keys:
            for (row, column), seat in board.keys.items():
                switch = self._put(f"switch_{row}_{column}", ChocSwitch(), seat, "board")
                self._put(f"keycap_{row}_{column}", Keycap(), switch.anchor("cap"), "stem")

    def _upper(self, angle):
        screen = self.screen = ScreenCase(self.case)
        screen.name.value = "screen_case"
        self.hinge = RevoluteJoint(
            parent_anchor=self.chassis.anchor("hinge"),
            child_anchor=screen.anchor("hinge"),
            angle=FloatParameter(value=math.radians(angle)),
            flip=BoolParameter(value=False),
            limits=JointLimits(
                min=FloatParameter(value=math.radians(FLAT)),
                max=FloatParameter(value=math.radians(CLOSED)),
            ),
        )
        self.add_joint(self.hinge)
        panel = self._put("screen_panel", ScreenPanel(self.case), screen.anchor("origin"),
                          "origin", flip=False)  # fmt: skip
        self._put("display", display_module(self.case.display), panel.anchor("display"), "glass")
        self._screws("panel_screw", panel, len(self.case.screen_screws))
        for i in range(len(self.case.screen_screws)):
            self._put(f"insert_{i}", HeatSetInsert(SCREW_SIZE), screen.anchor(f"insert_{i}"),
                      "seat", flip=False)  # fmt: skip
        for side, length in (("left", LEFT_COVER_L), ("right", self.case.side_cover_length)):
            self._put(f"side_cover_{side}", SideHingeCover(length),
                      screen.anchor(f"cover_{side}"), "seat")  # fmt: skip


if __name__ == "__main__":
    show(Penkesu())
