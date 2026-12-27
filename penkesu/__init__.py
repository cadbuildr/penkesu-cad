"""The Penkesu handheld computer as parametric CAD."""

from .assembly import CLOSED, FLAT, OPEN, Penkesu
from .bought import (
    Battery,
    ChocSwitch,
    DisplayEnvelope,
    HingeCartridge,
    KeyboardBoard,
    Keycap,
    PowerBoost,
    ProMicro,
    PiZero2W,
    display_module,
)
from .chassis import Chassis
from .covers import MidHingeCover, SideHingeCover
from .dims import DEFAULT, FITTED, Case, Display, Keyboard, ScrewHoles
from .screen import ScreenCase, ScreenPanel

__all__ = [
    "Battery", "CLOSED", "Case", "Chassis", "ChocSwitch", "DEFAULT", "Display", "DisplayEnvelope",
    "FITTED", "FLAT",
    "HingeCartridge", "Keyboard", "KeyboardBoard", "Keycap", "MidHingeCover", "OPEN", "Penkesu",
    "PiZero2W", "PowerBoost", "ProMicro", "ScreenCase", "ScreenPanel", "ScrewHoles",
    "SideHingeCover", "display_module",
]  # fmt: skip
