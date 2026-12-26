"""The tray of a computer with a wider display: the case follows."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from penkesu import Case, Chassis, Display

show(Chassis(Case(display=Display(width=230, height=75, active_width=213, active_height=60.4))))
