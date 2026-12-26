"""Bought parts: boards from ``cadbuildr-electronics`` and simple envelopes with
published sizes. Sizes with no published source are marked *estimated*.

Boards lie with their underside on Z = 0, components up. ``bom/bom.csv`` gives
the source of every size.
"""

from __future__ import annotations

from cadbuildr.electronics.modules import ModulePart, ModuleSpec
from cadbuildr.foundation import Part, make_anchor, show

from ._geom import axis_anchor, box, pin, rod
from .dims import DEFAULT, HINGE_R, LUG_BORE, Display, Keyboard

IN = 25.4


def PiZero2W():
    """Raspberry Pi Zero 2 W from the electronics library."""
    return ModulePart("rpi_zero_2w")


POWERBOOST = ModuleSpec(
    key="adafruit_powerboost_1000c",
    part_number="Adafruit 2465",
    description="PowerBoost 1000C charger and 5 V boost, USB-A socket not fitted",
    board=(36.07, 22.86),
    board_t=1.6,
    keepout_h=5.0,  # estimated, without the USB-A socket
    holes=((-15.49, -8.89), (-15.49, 8.89)),
    hole_d=2.5,
    source="https://github.com/adafruit/Adafruit-PowerBoost-1000C",
    verify=("board_t", "keepout_h"),
)
PRO_MICRO = ModuleSpec(
    key="pro_micro_5v",
    part_number="Pro Micro 5V/16MHz",
    description="Keyboard controller",
    board=(1.30 * IN, 0.70 * IN),
    board_t=1.6,
    keepout_h=2.7,  # estimated: micro-USB socket
    source="https://www.sparkfun.com/pro-micro-5v-16mhz.html",
    verify=("board_t", "keepout_h"),
)


def PowerBoost():
    """Adafruit PowerBoost 1000C, outline and holes from its board file."""
    return ModulePart(POWERBOOST)


def ProMicro():
    """Arduino-compatible Pro Micro."""
    return ModulePart(PRO_MICRO)


class Battery(Part):
    """Flat Li-Po pack. The 606090 name gives 6 x 60 x 90 mm; long side on X."""

    def __init__(self, thickness: float = 6.0, width: float = 60.0, length: float = 90.0):
        box(self, -length / 2, length / 2, -width / 2, width / 2, 0.0, thickness)
        self.add_anchor(make_anchor("bottom", z_down=True))
        self.add_anchor(make_anchor("top", (0.0, 0.0, thickness)))
        self.paint("#c8ccd0")


class DisplayModule(Part):
    """Display with its glass face on Z = 0, looking along +Z, its HDMI socket
    on the hinge side (-Y). The driver board outline is read from the maker's
    picture; the socket block is estimated."""

    BOARD_X = (-73.8, 50.8)
    BOARD_T = 2.0
    HDMI = (15.5, 12.0)  # width, length

    def __init__(self, display: Display = DEFAULT.display):
        w, h, g = display.width / 2, display.height / 2, display.glass_depth
        box(self, -w, w, -h, h, -g, 0.0)
        box(self, *self.BOARD_X, -h + 0.8, h - 0.8, -g - self.BOARD_T, -g)
        hw, hl = self.HDMI
        y = -h + 5.0
        box(self, 1.2 - hw / 2, 1.2 + hw / 2, y, y + hl, -display.depth, -g - self.BOARD_T)
        self.add_anchor(make_anchor("face"))
        self.add_anchor(make_anchor("back", (0.0, 0.0, -g - self.BOARD_T), z_down=True))
        self.add_anchor(make_anchor("hdmi", (1.2, y, -display.depth / 2 - 6.5), z_axis=(0, -1, 0), x_axis=(1, 0, 0)))  # fmt: skip
        self.paint("#101114")


class KeyboardBoard(Part):
    """Bare keyboard board: outline, mounting holes and one anchor per key.
    An envelope only; the circuit is not reproduced."""

    HOLE_COLUMNS, HOLE_ROWS = 5, 3

    def __init__(self, keyboard: Keyboard = DEFAULT.keyboard):
        k = keyboard
        w, h, t = k.width / 2, k.height / 2, k.thickness
        box(self, -w, w, -h, h, 0.0, t)
        ix, iy = k.hole_inset
        x0, y0 = -w + ix, -h + iy
        dx, dy = 2 * -x0 / (self.HOLE_COLUMNS - 1), (k.height - iy - 2.0) - iy
        for c in range(self.HOLE_COLUMNS):
            for r in range(self.HOLE_ROWS):
                y = y0 + dy * r / (self.HOLE_ROWS - 1)
                pin(self, (x0 + c * dx, y), k.hole_d, -1.0, t + 1, cut=True)
        self.keys = {}
        for r in range(k.rows):
            for c in range(k.columns):
                x, y = -w + k.first_key[0] + c * k.pitch, -h + k.first_key[1] + r * k.pitch
                self.keys[r, c] = self.add_anchor(make_anchor(f"key_{r}_{c}", (x, y, t)))
        self.add_anchor(make_anchor("bottom", z_down=True))
        self.paint("#17181a")


class ChocSwitch(Part):
    """Kailh Choc v1 envelope, board surface on Z = 0. The 15 x 15 mm flange is
    published; the heights are estimated."""

    FLANGE = 15.0
    BODY = 13.8
    TOP = 8.0  # stem top, estimated

    def __init__(self):
        f, b = self.FLANGE / 2, self.BODY / 2
        box(self, -b, b, -b, b, 0.0, 5.0)
        box(self, -f, f, -f, f, 2.2, 3.0)
        box(self, -5.5, 5.5, -2.5, 2.5, 5.0, self.TOP)
        self.add_anchor(make_anchor("board", z_down=True))
        self.add_anchor(make_anchor("cap", (0.0, 0.0, self.TOP)))
        self.paint("#2a2b2e")


class Keycap(Part):
    """MBK low profile keycap envelope, 17.5 x 16.5 mm; height estimated."""

    def __init__(self, width: float = 17.5, depth: float = 16.5, height: float = 3.5):
        box(self, -width / 2, width / 2, -depth / 2, depth / 2, 0.0, height)
        self.add_anchor(make_anchor("stem", z_down=True))
        self.paint("#e9e6de")


class HingeCartridge(Part):
    """Game Boy Advance SP hinge as a plain cartridge on the X axis. No size is
    published: the diameter and the plug follow the bores of the case, and the
    body length is estimated. X = 0 is the face of the chassis lug."""

    BODY_L = 14.0

    def __init__(self, play: float = 0.1):
        r = HINGE_R - play
        rod(self, r, 0.0, self.BODY_L, 0.0)
        rod(self, r, -LUG_BORE + play, 0.0, 0.0)
        axis_anchor(self, "plug", 0.0, 0.0, -1)
        axis_anchor(self, "body", 0.0, 0.0, 1)
        self.paint("#4b4e53")


if __name__ == "__main__":
    show(DisplayModule())
