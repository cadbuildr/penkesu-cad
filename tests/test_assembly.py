"""The assembly: everything lands where it should, and the lid turns freely."""

from functools import lru_cache
from itertools import combinations

import castiron
import numpy as np
import pytest
from cadbuildr.foundation.interference import solid_overlap

import penkesu as p

# mm3 of plastic two parts may share. The end discs of the screen case graze the
# chassis as the lid closes (0.6 each side), as they do in the original.
ALLOWED = {("chassis", "screen_case"): 1.25}
# An M2 pan head is 4.0 mm wide in the original's 3.5 mm pockets, and a 6 mm screw
# reaches 1.2 mm past the insert holes under the middle cover.
SCREW_BITE = 3.2


@lru_cache(maxsize=None)
def bodies(angle, keys=True):
    """Every part as a (vertices, triangles) solid, where the assembly puts it."""
    return {
        d["name"]: (np.reshape(d["vertices"], (-1, 3)), np.reshape(d["triangles"], (-1, 3)))
        for d in castiron.compile_meshes(p.Penkesu(angle, keys=keys))
    }


def box(body):
    return body[0].min(axis=0), body[0].max(axis=0)


def clashes(solids):
    found = {}
    for a, b in combinations(sorted(solids), 2):
        (lo_a, hi_a), (lo_b, hi_b) = box(solids[a]), box(solids[b])
        if (np.minimum(hi_a, hi_b) - np.maximum(lo_a, lo_b) > 1e-3).all():
            volume = solid_overlap(solids[a], solids[b])[0]
            if volume > 1e-3:
                found[a, b] = round(volume, 2)
    return found


@pytest.mark.parametrize("angle", [p.FLAT, 45.0, 90.0, 120.0, 135.0, 150.0, 165.0, p.CLOSED])
def test_nothing_clashes_while_the_lid_turns(angle):
    found = clashes(bodies(angle, keys=angle in (p.FLAT, p.CLOSED)))
    for pair, volume in found.items():
        limit = SCREW_BITE if any("screw_" in name for name in pair) else ALLOWED.get(pair, 0.05)
        assert volume <= limit, (pair, volume)


def test_the_closed_lid_clears_the_keys():
    solids = bodies(p.CLOSED)
    panel = box(solids["screen_panel"])[0][2]
    keys = [box(solids[n])[1][2] for n in solids if n.startswith("keycap_")]
    assert len(keys) == 48
    # the panel's rear edge reaches lowest, at the hinge barrel; the bezel itself is higher
    bezel = box(solids["display"])[0][2]
    assert max(keys) < bezel - 1.5
    assert panel > box(solids["keyboard"])[1][2]


def test_boards_sit_on_the_floor_and_the_charging_port_faces_its_opening():
    solids = bodies(p.FLAT, keys=False)
    for name in ("battery", "computer", "power_board"):
        assert box(solids[name])[0][2] == pytest.approx(0.0, abs=1e-6)
    right = box(solids["power_board"])[1][0]
    assert 0 <= p.DEFAULT.pocket[0] / 2 - right < 1.0


def test_the_hinge_stops_at_flat_and_closed():
    with pytest.raises(Exception):
        p.Penkesu(200.0, keys=False)
