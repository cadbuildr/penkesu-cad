"""The computer closed: the lid on the keys."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from penkesu import CLOSED, Penkesu

show(Penkesu(CLOSED))
