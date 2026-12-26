"""The assembly: everything lands where it should, and the lid turns freely."""

from functools import lru_cache
from itertools import combinations

import castiron
import numpy as np
import pytest
from cadbuildr.foundation.interference import solid_overlap

import penkesu as p

# mm3 of plastic two parts may share. The end discs of the screen case graze the
# chassis as the lid closes, 0.6 each side.
ALLOWED = {("chassis", "screen_case"): 1.25}
# An M2 pan head is 4.0 mm wide in a 3.5 mm pocket, and a 6 mm screw reaches
# 1.2 mm past the insert holes under the middle cover.
SCREW_BITE = 3.2
# The knurls of a 3.6 mm insert bite into its 3.5 mm hole.
INSERT_BITE = 1.7


def owners(assembly):
    """For every body, in mesh order, the part or board of the computer it belongs to."""
    for child in reversed(assembly.components):
        nested = list(owners(child)) if hasattr(child, "components") else [None]
        yield from [child.name.value] * len(nested)


@lru_cache(maxsize=None)
def bodies(angle, keys=True):
    """Solids of every part, where the assembly puts it, as (vertices, triangles).
    A board is a list of bodies: the bare board and each component."""
    computer = p.Penkesu(angle, keys=keys)
    meshes = castiron.compile_meshes(computer)
    names = list(owners(computer))
    assert len(names) == len(meshes)
    solids = {}
    for name, d in zip(names, meshes):
        solid = np.reshape(d["vertices"], (-1, 3)), np.reshape(d["triangles"], (-1, 3))
        solids.setdefault(name, []).append(solid)
        assert name in BOARDS or name == d["name"]
    return solids


BOARDS = ("computer", "power_board", "display")


def box(solids):
    points = np.vstack([v for v, _ in solids])
    return points.min(axis=0), points.max(axis=0)


def overlap(a, b):
    """Volume two solids share, 0 when their boxes are apart."""
    (lo_a, hi_a), (lo_b, hi_b) = box([a]), box([b])
    if (np.minimum(hi_a, hi_b) - np.maximum(lo_a, lo_b) <= 1e-3).any():
        return 0.0
    return solid_overlap(a, b)[0]


def clashes(solids):
    found = {}
    for a, b in combinations(sorted(solids), 2):
        (lo_a, hi_a), (lo_b, hi_b) = box(solids[a]), box(solids[b])
        if (np.minimum(hi_a, hi_b) - np.maximum(lo_a, lo_b) > 1e-3).all():
            volume = sum(overlap(x, y) for x in solids[a] for y in solids[b])
            if volume > 1e-3:
                found[a, b] = round(volume, 2)
    return found


def limit(pair):
    if any("screw_" in name for name in pair):
        return SCREW_BITE
    if any(name.startswith("insert_") for name in pair):
        return INSERT_BITE
    return ALLOWED.get(pair, 0.05)


@pytest.mark.parametrize("angle", [p.FLAT, 45.0, 90.0, 120.0, 135.0, 150.0, 165.0, p.CLOSED])
def test_nothing_clashes_while_the_lid_turns(angle):
    found = clashes(bodies(angle, keys=angle in (p.FLAT, p.CLOSED)))
    for pair, volume in found.items():
        assert volume <= limit(pair), (pair, volume)


def test_the_clash_check_sees_the_boards():
    solids = dict(bodies(p.FLAT, keys=False))
    lifted = [(v + (0.0, 0.0, 6.0), t) for v, t in solids["power_board"]]
    assert ("keyboard", "power_board") in clashes({**solids, "power_board": lifted})


def test_the_closed_lid_clears_the_keys():
    solids = bodies(p.CLOSED)
    panel = box(solids["screen_panel"])[0][2]
    keys = [box(solids[n])[1][2] for n in solids if n.startswith("keycap_")]
    assert len(keys) == 48
    # the panel's rear edge reaches lowest, at the hinge barrel; the bezel itself is higher
    bezel = box(solids["display"])[0][2]
    assert max(keys) < bezel - 1.5
    assert panel > box(solids["keyboard"])[1][2]


def test_boards_sit_on_the_floor_under_the_keyboard():
    solids = bodies(p.FLAT, keys=False)
    ceiling = box(solids["keyboard"])[0][2]
    for name in ("battery", "computer", "power_board"):
        low, high = box(solids[name])
        assert 0.0 <= low[2] + 1e-6 < 0.2
        assert high[2] < ceiling - 1.0


def test_the_charging_port_faces_its_opening():
    socket = max(bodies(p.FLAT, keys=False)["power_board"], key=lambda b: box([b])[1][0])
    low, high = box([socket])
    assert -1.0 < p.DEFAULT.pocket[0] / 2 - high[0] < 1.0  # at the inside of the wall
    opening = p.DEFAULT.keyboard_y - 3.6 - 23.0 / 2 + 0.1  # its middle
    assert abs((low[1] + high[1]) / 2 - opening) < 0.4
    assert low[2] > 1.0 and high[2] < 5.3


def test_the_hinge_stops_at_flat_and_closed():
    with pytest.raises(Exception):
        p.Penkesu(200.0, keys=False)
