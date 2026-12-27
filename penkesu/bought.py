"""Bought parts. The display and the boards are the makers' own, from their
CADbuildr vendor libraries. The battery, hinges, keyboard board, switches and
keycaps have no library: they are simple envelopes, with published sizes where
there are any. Sizes with no published source are marked *estimated*.

``bom/bom.csv`` names the class and the source of every size.
"""

from __future__ import annotations

from cadbuildr.electronics.interfaces import ConnectorPort
from cadbuildr.foundation import Part, make_anchor, show
from cadbuildr.foundation.interfaces import PivotPin, ShaftEnd
from cadbuildr.vendors.adafruit import PowerBoostBoard
from cadbuildr.vendors.raspberrypi import RaspberryPiZero2W
from cadbuildr.vendors.sparkfun import ProMicro
from cadbuildr.vendors.waveshare import HDMILCD79

from ._geom import axis_anchor, box, pin, rod
from .dims import DEFAULT, HINGE_D, HINGE_R, LUG_BORE, SCREW_SIZE, SIDE_GAP, Display, Keyboard
from .interfaces import face, screw_hole


def PiZero2W():
    """Raspberry Pi Zero 2 W, its GPIO holes bare: a header would not fit under
    the keyboard."""
    return RaspberryPiZero2W(header=False)


def PowerBoost():
    """Adafruit PowerBoost 1000 Charger, wires soldered to its output pads."""
    return PowerBoostBoard("2465")


def display_module(display: Display = DEFAULT.display):
    """The Waveshare 7.9inch HDMI LCD, or a plain envelope of any other size."""
    return HDMILCD79() if display == DEFAULT.display else DisplayEnvelope(display)


class Battery(Part):
    """Flat Li-Po pack. The 606090 name gives 6 x 60 x 90 mm; long side on X."""

    def __init__(self, thickness: float = 6.0, width: float = 60.0, length: float = 90.0):
        box(self, -length / 2, length / 2, -width / 2, width / 2, 0.0, thickness)
        face(self, "bottom", z_down=True)
        self.add_anchor(make_anchor("top", (0.0, 0.0, thickness)))
        # its two wires come out of one end, near a corner (estimated)
        lead = make_anchor("lead", (length / 2, width / 2 - 7.6, thickness / 2),
                           z_axis=(1, 0, 0), x_axis=(0, 1, 0))  # fmt: skip
        self.add_interface(ConnectorPort(kind="wire-pair", width=4.0, height=2.0),
                           self.add_anchor(lead))  # fmt: skip
        self.paint("#c8ccd0")


class DisplayEnvelope(Part):
    """Stand-in for a display of another size, to try a case around it: glass
    face on Z = 0, looking along +Z, its HDMI socket on the hinge side (-Y). The
    driver board and the socket are where the 7.9 inch module has them."""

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
        face(self, "glass")
        self.paint("#101114")


class KeyboardBoard(Part):
    """Bare keyboard board: outline, mounting holes and one seat per key.
    An envelope only; the circuit is not reproduced.

    ``mount_<row>_<column>`` are the holes, row 0 at the front. The two front
    corners are the group ``corners``, the other thirteen the group ``spare``."""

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
                corner = r == 0 and c in (0, self.HOLE_COLUMNS - 1)
                screw_hole(self, f"mount_{r}_{c}", (x0 + c * dx, y, t), t,
                           "corners" if corner else "spare", SCREW_SIZE)  # fmt: skip
        self.keys = {}
        for r in range(k.rows):
            for c in range(k.columns):
                x, y = -w + k.first_key[0] + c * k.pitch, -h + k.first_key[1] + r * k.pitch
                self.keys[r, c] = face(self, f"key_{r}_{c}", (x, y, t))
        face(self, "bottom", z_down=True)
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
        face(self, "board", z_down=True)
        face(self, "cap", (0.0, 0.0, self.TOP))
        self.paint("#2a2b2e")


class Keycap(Part):
    """MBK low profile keycap envelope, 17.5 x 16.5 mm; height estimated."""

    def __init__(self, width: float = 17.5, depth: float = 16.5, height: float = 3.5):
        box(self, -width / 2, width / 2, -depth / 2, depth / 2, 0.0, height)
        face(self, "stem", z_down=True)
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
        self.add_interface(ShaftEnd(d=HINGE_D), axis_anchor(self, "plug", 0.0, 0.0, -1))
        self.add_interface(PivotPin(d=HINGE_D), axis_anchor(self, "pivot", SIDE_GAP, 0.0, 1))
        self.paint("#4b4e53")


if __name__ == "__main__":
    show(display_module())
