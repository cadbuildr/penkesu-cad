"""The Penkesu handheld computer as parametric CAD."""

from .assembly import CLOSED, FLAT, OPEN, Penkesu
from .bought import (
    Battery,
    ChocSwitch,
    DisplayModule,
    HingeCartridge,
    KeyboardBoard,
    Keycap,
    PowerBoost,
    ProMicro,
    PiZero2W,
)
from .chassis import Chassis
from .covers import MidHingeCover, SideHingeCover
from .dims import DEFAULT, Case, Display, Keyboard
from .screen import ScreenCase, ScreenPanel

__all__ = [
    "Battery", "CLOSED", "Case", "Chassis", "ChocSwitch", "DEFAULT", "Display", "DisplayModule", "FLAT",
    "HingeCartridge", "Keyboard", "KeyboardBoard", "Keycap", "MidHingeCover", "OPEN", "Penkesu",
    "PiZero2W",    "PowerBoost", "ProMicro", "ScreenCase", "ScreenPanel", "SideHingeCover",
]  # fmt: skip
