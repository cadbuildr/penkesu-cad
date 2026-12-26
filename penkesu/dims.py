"""Every dimension two parts share, derived from the display and the keyboard.

Pass a :class:`Case` with another :class:`Display` or :class:`Keyboard` to any
printed part and the whole enclosure follows.

**Frame of the chassis, the screen case and the screen panel**: the computer
lies open flat. X runs along the hinge and is 0 in the middle, Y = 0 is the
hinge axis (keyboard at -Y, screen at +Y), Z = 0 is the chassis tray floor and
the outside face of the screen case; the hinge axis is at Z = ``HINGE_Z``.
Lengths in mm.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Display:
    """A display module: glass outline, lit area, and depth behind the glass.
    The defaults are the Waveshare 7.9inch HDMI LCD."""

    width: float = 207.78
    height: float = 69.80
    active_width: float = 191.08
    active_height: float = 60.40
    glass_depth: float = 7.8  # touch panel + LCD
    depth: float = 16.5  # to the back of the HDMI socket


@dataclass(frozen=True)
class Keyboard:
    """A keyboard board: outline, thickness, key grid, front corner holes. The
    defaults are the 4 x 12 Koda board."""

    width: float = 220.0
    height: float = 78.5
    thickness: float = 1.6
    columns: int = 12
    rows: int = 4
    pitch: float = 18.0
    first_key: tuple = (11.0, 13.55)  # from the front left corner
    hole_inset: tuple = (2.0, 2.5)
    hole_d: float = 2.03


# ── Hinge ────────────────────────────────────────────────────────────────────
HINGE_Z = 23.5  # height of the hinge axis
BARREL_R = 6.0  # outside of every hinge barrel
TROUGH_R = 6.2  # groove a barrel of the other half turns in
HINGE_R = 3.0  # bore for the hinge cartridge
COVER_R = 3.4  # its looser half in the side covers
LUG_W = 8.6  # chassis lug the hinge cartridge plugs into
LUG_BORE = 5.8  # how deep it plugs in
SPLIT_Z = 23.3  # where the screen case barrels stop and the side covers start

# ── Screws: M2 x 6 into M2 heat-set inserts ──────────────────────────────────
SCREW_SIZE = "M2"
SCREW_HOLE_D = 2.0
HEAD_D = 3.5
INSERT_D = 3.5

CORNER_R = 3.6
EDGE_CHAMFER = 2.0
POCKET_R = 1.8


@dataclass(frozen=True)
class Case:
    display: Display = field(default_factory=Display)
    keyboard: Keyboard = field(default_factory=Keyboard)

    # play around the bought parts, both sides together
    display_play: tuple = (0.02, 0.20)
    keyboard_play: tuple = (1.6, 0.5)
    window_play: tuple = (0.02, 0.20)

    screen_wall: float = 3.0
    chassis_wall: float = 2.0
    rib: float = 3.0  # ribs that hold the display
    rib_gap: tuple = (2.1, 3.7)  # rib to wall, left and right
    rib_gap_y: tuple = (3.4, 4.6)  # rib to rail, rib to far wall
    rail: float = 8.0  # screen case, hinge axis to cavity
    keyboard_y: float = -13.0  # rear edge of the keyboard pocket
    front_wall: float = 3.0

    @property
    def nest(self):
        """Pocket between the ribs that holds the display."""
        d, p = self.display, self.display_play
        return round(d.width + p[0], 3), round(d.height + p[1], 3)

    @property
    def window(self):
        d, p = self.display, self.window_play
        return round(d.active_width + p[0], 3), round(d.active_height + p[1], 3)

    @property
    def pocket(self):
        """Keyboard pocket of the chassis."""
        k, p = self.keyboard, self.keyboard_play
        return k.width + p[0], k.height + p[1]

    @property
    def screen_need(self):
        return self.nest[0] + 2 * self.rib + sum(self.rib_gap) + 2 * self.screen_wall

    @property
    def width(self):
        """Outside width: the wider of what the screen and the keyboard need."""
        return max(self.screen_need, self.pocket[0] + 2 * self.chassis_wall)

    @property
    def half(self):
        return self.width / 2

    @property
    def screen_depth(self):
        """Hinge axis to the far edge of the screen case, at least the chassis'."""
        screen = (self.rail + self.nest[1] + 2 * self.rib + sum(self.rib_gap_y)
                  + self.screen_wall)  # fmt: skip
        return max(screen, self.chassis_depth)

    @property
    def chassis_depth(self):
        return -self.keyboard_y + self.pocket[1] + self.front_wall

    @property
    def nest_centre(self):
        """Centre of the display: ``rib_gap`` sets it a little left of the middle."""
        return (
            (self.rib_gap[0] - self.rib_gap[1]) / 2,
            self.rail + self.rib_gap_y[0] + self.rib + self.nest[1] / 2,
        )

    # hinge stations along X, from the outside in
    @property
    def side_barrel(self):
        """Inner end of the screen case barrels; they start at the side walls."""
        return self.half - 42.8

    @property
    def lug(self):
        """(outer, inner) X of the chassis lugs."""
        outer = self.half - 43.2
        return outer, outer - LUG_W

    @property
    def tongue(self):
        """X range of the screen's middle barrel (case below, panel above)."""
        return -self.half + 52.2, 18.6

    @property
    def mid_cover(self):
        """X range of the middle hinge cover on the chassis."""
        return 19.0, self.lug[1] - 0.4

    @property
    def side_cover_length(self):
        return 39.6

    @property
    def screen_screws(self):
        """Panel screws, shared by the panel holes and the screen case posts."""
        x = self.half - 6.7
        return [(sx * x, y) for sx in (-1, 1) for y in (self.rail + 2.2, self.screen_depth - 5.6)]

    @property
    def cover_screws(self):
        """Middle hinge cover screws, shared by the cover and the chassis."""
        a, b = self.mid_cover
        return [(a + 2.3, -8.0), (b - 2.3, -8.0)]

    @property
    def keyboard_screws(self):
        """Optional keyboard screws in the front corners of the chassis."""
        x = self.pocket[0] / 2 - 1.8
        y = self.keyboard_y - self.pocket[1] + 1.8
        return [(-x, y), (x, y)]


DEFAULT = Case()
