"""The computer open flat, without the keys, in a case whose holes fit the screws."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from penkesu import FITTED, FLAT, Case, Penkesu

show(Penkesu(FLAT, Case(holes=FITTED), keys=False))
