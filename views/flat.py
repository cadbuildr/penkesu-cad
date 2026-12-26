"""Open flat, without the keys."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from penkesu import FLAT, Penkesu

show(Penkesu(FLAT, keys=False))
