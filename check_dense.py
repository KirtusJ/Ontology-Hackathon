"""Check EVERY dense polygon and probability numerator on a specified L1 grid.

Uses the simulator only to stream the objects under test. The oracle is a
strip cut from a rectangle and a discrete integral. It does not call the
simulator's sweep, section solver, probability routine or folding formula.

    python check_dense.py                # all 3,000,001 rows at maximum density
    python check_dense.py --ticks 100000 # the timed grid
"""
import argparse
from dataclasses import replace
import json
from itertools import combinations

import numpy as np

from limen import dense


def require(ok, message):
    if not ok:
        raise ValueError(message)


def area2(k, d):
    """Twice the projection area in integer lattice units.

    In the rectangle of size 3d by 4d, retain points k-5d <= x+y <= k.
    Below x+y=z we first have a triangle, then a trapezoid, then the
    complement of a triangle. All branches are quadratic or affine.
    """
    def below(z):
        return np.select([z <= 0, z <= 3*d, z <= 4*d, z <= 7*d],
                         [0, z*z, 6*d*z-9*d*d, 24*d*d-(7*d-z)**2], 24*d*d)
    return below(k) - below(k-5*d)


def increment(k, d):
    """One numerator difference by exact integration of the projected area.

    For x=k/d, the CDF derivative is the projected area divided by 60.
    With the dense denominator 360 d^3, the mass between grid points is
    six times the integral of the scaled area over [k-1,k]. No breakpoint
    lies in the open unit step. Simpson weights (1,4,1) are exact here.
    Doubling both the midpoint coordinate and d folds in the factor 4.
    """
    twice = area2(k-1, d) + area2(2*k-1, 2*d) + area2(k, d)
    require(np.all(twice % 2 == 0), "nonintegral mass")
    return twice // 2


def polygon(block, d):
    k, y = block.k, block.y
    s = block.piece.sample
    m = len(s.vertex_masks)
    require(y.shape == (len(k), m, 3) and y.dtype == np.int64, "polygon storage")
    bounds = np.array([3*d, 4*d, 5*d], dtype=np.int64)
    require(np.all((0 <= y) & (y <= bounds)), "out-of-box vertex")
    require(np.all(y.sum(axis=2) == k[:, None]), "vertex off the plane")
    bits = np.array([1, 2, 4], dtype=np.int64)
    on = (y == 0) | (y == bounds)
    require(np.all(on.sum(axis=2) >= 2), "non-extreme point")
    require(np.all(on @ bits == s.vertex_masks), "wrong vertex mask")
    if m == 1:
        require(not s.edge_masks and np.all((k == 0) | (k == 12*d)), "unexpected point")
        return
    require(3 <= m <= 6 and np.all((0 < k) & (k < 12*d)), "polygon order")
    for i, j in combinations(range(m), 2):
        require(not np.any(np.all(y[:, i] == y[:, j], axis=1)), "repeated vertex")
    following = np.roll(y, -1, axis=1)
    common = on & (y == following)
    require(np.all(common.sum(axis=2) == 1), "side off the boundary")
    require(np.all(common @ bits == s.edge_masks), "wrong side mask")
    # Distinct extreme points joined along supporting lines form a simple
    # cycle. Equality with the full strip area excludes a missing region.
    signed = (y[:,:,0]*following[:,:,1] - following[:,:,0]*y[:,:,1]).sum(axis=1)
    require(np.all(signed == area2(k, d)), "cross-section area or orientation")


def topology(block, d):
    """Check every block's time domain and labels against the proved L1 ledger.

    This is a transmission check. The separate topological reconstruction is
    in check_topology.py. A polygon test alone cannot see a mislabeled genus.
    """
    k, piece = block.k, block.piece
    a, b = int(k[0]), int(k[-1])
    events = (0, 3, 4, 5, 7, 8, 9, 12)
    regular = (0, 1, 2, 3, 2, 1, 0)
    s = piece.sample
    require(s.weights == (3, 4, 5) and s.components == 1, "model or components")
    if a in {d*t for t in events}:
        lo = hi = a//d
        require(a == b and s.t == lo, "merged critical time")
        i = events.index(lo)
        if lo in (0, 12):
            expected = ("point", None, None, (1, 0, 0))
        else:
            g = min(regular[i-1], regular[i])
            m = g + 3
            expected = ("pinch", None, (1, g), (2*m-1, 4*m, 8))
        require(len(s.critical) == 1 and s.critical[0][1] == (0,1,1,1,2,2,2,3)[i],
                "critical index")
    else:
        i = sum(a > d*t for t in events) - 1
        require(0 <= i < len(regular), "exterior tick")
        lo, hi = events[i:i+2]
        require(lo*d < a <= b < hi*d and lo < s.t < hi and not s.critical,
                "block crosses an event")
        g = regular[i]
        m = g + 3
        expected = ("surface", g, (1, g), (2*m, 4*m, 8))
    require((lo, hi) == (piece.lo, piece.hi), "interval label")
    require((s.kind, s.genus, s.normalization, s.cells) == expected, "topological label")


def check(block, d, start, previous):
    k, c = block.k, block.cdf_numerators
    require(block.ticks == d and block.cdf_denominator == 360*d**3, "grid denominator")
    require(k.dtype == np.int64 and np.array_equal(k, np.arange(start, start+len(k))),
            "missing, reordered or duplicated tick")
    require(c.shape == k.shape and c.dtype == np.int64, "mass storage")
    polygon(block, d)
    topology(block, d)
    expected = previous + np.cumsum(increment(k, d), dtype=np.int64)
    require(np.array_equal(c, expected), "integrated CDF")
    return start + len(k), int(expected[-1])


def controls():
    """Reject mutations invisible to a final-row-only check."""
    b = next(b for b in dense(8) if len(b.k) >= 3)
    require(b.k[0] == 1, "control changed")
    y = b.y.copy()
    y[1, 0, 1] += 1
    mass = b.cdf_numerators.copy()
    mass[1] += 1
    bad_k = b.k.copy()
    bad_k[1] = bad_k[0]
    wrong = replace(b.piece, sample=replace(b.piece.sample, genus=99))
    for damaged, message in ((replace(b, piece=wrong), "topological label"),
                             (replace(b, y=y), "vertex off the plane"),
                             (replace(b, cdf_numerators=mass), "integrated CDF"),
                             (replace(b, k=bad_k), "missing, reordered or duplicated tick")):
        try:
            check(damaged, 8, 1, 0)
        except ValueError as exc:
            require(str(exc) == message, ("unexpected failure", str(exc)))
        else:
            raise ValueError("undetected mutation")


def verify(d):
    require(1 <= d <= 250_000, "outside declared range")
    # Largest accumulation is 360*d^3 <= 5.625e18. Polynomial intermediates
    # use |z| <= 24*d+1 and |7*d'-z| <= 34*d+1, with d' in {d,2d}.
    controls()
    start = previous = vertices = blocks = 0
    for b in dense(d):
        start, previous = check(b, d, start, previous)
        vertices += len(b.k) * b.y.shape[1]
        blocks += 1
    require(start == 12*d+1 and previous == 360*d**3, "incomplete stream")
    return dict(ticks=d, rows=start, vertices=vertices, blocks=blocks,
                final_numerator=previous, detected_mutations=4)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticks", default=250_000, type=int)
    print(json.dumps(verify(parser.parse_args().ticks), indent=2))
