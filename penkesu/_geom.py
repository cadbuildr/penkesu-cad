"""Sketch and anchor helpers shared by the printed parts."""

from __future__ import annotations

import math

from cadbuildr.foundation import (
    Circle,
    CompactPolygon,
    Extrusion,
    Loft,
    Point,
    Sketch,
    make_anchor,
)
from cadbuildr.foundation.interfaces import ScrewHole

QUARTER = math.tan(math.pi / 8)  # bulge of a 90 degree fillet


def bulge(sweep_deg):
    """``tan(sweep / 4)`` of the edge leaving a vertex, + counter-clockwise."""
    return math.tan(math.radians(sweep_deg) / 4)


def arc(centre, r, a0, a1, end=True):
    """Outline vertices of an arc from ``a0`` to ``a1`` degrees, split so that
    no edge turns more than 90 degrees."""
    n = max(1, math.ceil(abs(a1 - a0) / 90 - 1e-9))
    step = (a1 - a0) / n
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + i * step)
        p = (centre[0] + r * math.cos(a), centre[1] + r * math.sin(a))
        pts.append((*p, bulge(step)) if i < n else p)
    return pts if end else pts[:-1]


def rounded(x0, x1, y0, y1, r):
    """Rounded rectangle; ``r`` is one radius or the (y0 side, y1 side) pair."""
    lo, hi = r if isinstance(r, tuple) else (r, r)
    out = []
    for cx, cy, q, a in ((x1, y0, lo, 270), (x1, y1, hi, 0), (x0, y1, hi, 90), (x0, y0, lo, 180)):
        if q:
            sx, sy = (-1 if cx == x1 else 1), (1 if cy == y0 else -1)
            out += arc((cx + sx * q, cy + sy * q), q, a, a + 90)
        else:
            out.append((cx, cy))
    return out


def slab(part, pts, z0, z1, cut=False):
    """Extrude an (x, y) outline between two heights."""
    part.add_operation(
        Extrusion(CompactPolygon.from_points(Sketch(part.xy()), pts), start=z0, end=z1, cut=cut)
    )


def box(part, x0, x1, y0, y1, z0, z1, cut=False):
    slab(part, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, cut)


def along_x(part, pts, x0, x1, cut=False):
    """Extrude a (y, z) outline between two X stations."""
    part.add_operation(
        Extrusion(CompactPolygon.from_points(Sketch(part.yz()), pts), start=x0, end=x1, cut=cut)
    )


def rod(part, r, x0, x1, z, cut=False):
    """Cylinder on the hinge axis (Y = 0, height ``z``) between two X stations."""
    part.add_operation(
        Extrusion(Circle(Point(Sketch(part.yz()), 0.0, z), r), start=x0, end=x1, cut=cut)
    )


def pin(part, xy, d, z0, z1, cut=False):
    part.add_operation(
        Extrusion(Circle(Point(Sketch(part.xy()), *xy), d / 2), start=z0, end=z1, cut=cut)
    )


def chamfered_floor(part, x0, x1, y0, y1, r, z0, chamfer):
    """Bottom ``chamfer`` mm of a rounded box, sloping in at 45 degrees."""
    rings = []
    for z, c in ((z0, chamfer), (z0 + chamfer, 0.0)):
        sk = Sketch(part.xy().get_parallel_plane(float(z)))
        pts = rounded(x0 + c, x1 - c, y0 + c, y1 - c, r - c)
        rings.append(CompactPolygon.from_points(sk, pts))
    part.add_operation(Loft(rings, ruled=True))


def screw_anchor(part, name, xyz, depth, thread, group, z_down=False):
    a = part.add_anchor(make_anchor(name, xyz, z_down=z_down))
    part.add_interface(ScrewHole(size="M2", depth=depth, thread=thread), a, group=group)
    return a


def axis_anchor(part, name, x, z, outward=1):
    """Anchor on the hinge axis, +Z along the axis."""
    return part.add_anchor(
        make_anchor(name, (x, 0.0, z), z_axis=(outward, 0, 0), x_axis=(0, 1, 0))
    )
