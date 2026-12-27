"""LIMEN L1. A headless simulator for the level sets in BASIS.md.

    python limen.py                     # the whole lifetime, including exterior
    python limen.py sweep --json       # time-parametric, lossless atlas
    python limen.py at 3000001/1000000 # one exact state
    python limen.py bench              # dense replay, requires NumPy

An atlas consists of point strata and open intervals. Every vertex of the
box section moves affinely on its interval. Eight copies of the convex
section are glued coordinate by coordinate, even at the singular instants.
There is no assumed temporal step size. Dense replay is an additional
integer-grid evaluation of this atlas.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import re
import statistics
import sys
import time
import zlib
from dataclasses import dataclass, replace
from fractions import Fraction as Q
from itertools import product
from typing import TYPE_CHECKING, Iterator

if TYPE_CHECKING:
    import numpy as np


WEIGHTS = (3, 4, 5)
Weights = tuple[int, int, int]
Vertex = tuple[Q, Q, Q]
Clock = int | Q | str
AXES = range(3)
MAX_TICKS = 250_000

CONVENTIONS = {
    "coordinates": "0,1,2 in the order of the weights. Rational strings are exact.",
    "world": "Convex hull of the listed y vertices on each of eight sheets.",
    "lift": "theta_i = (-1)^bit_i * 2 asin(sqrt(y_i / w_i)) modulo 2pi.",
    "sheets": "Integers 0..7. Bit i has value 2^i. At any y, signs of every "
              "coordinate equal to 0 or w_i are identified. Sheet labels agree "
              "there iff they agree outside those bits.",
    "masks": "Vertex masks give all identified bits, including the third at "
             "a corner. Edge mask j is for the open edge j to j+1 cyclically.",
    "genus": "Per component. Undefined on empty, point or singular levels. "
             "Normalization separates the two local branches of each cone.",
    "cdf": "Independent uniform box coordinates. C(t) = sum over subsets A "
           "of (-1)^|A| max(t - sum(w_i in A),0)^3 / (6 w_0 w_1 w_2).",
}


def _clock(t: Clock) -> Q:
    if isinstance(t, bool) or not isinstance(t, (int, Q, str)):
        raise TypeError("Use an integer, Fraction, decimal string or rational string.")
    # Fraction can retain machine-sized numpy scalars even though its type
    # is rational. Promote both components before any arithmetic or hashing.
    if isinstance(t, Q):
        if type(t.numerator) is int and type(t.denominator) is int:
            return t
        return Q(int(t.numerator), int(t.denominator))
    if isinstance(t, str):
        # Bound expansion before Fraction sees scientific notation. No changes
        # to the interpreter's process-wide decimal conversion settings.
        if len(t) > 4096:
            raise ValueError("Clock text exceeds 4096 characters.")
        exp = re.search(r"[eE]([+-]?[\d_]+)\s*$", t)
        if exp and abs(int(exp[1])) > 4096:
            raise ValueError("Absolute clock exponent exceeds 4096.")
    return Q(t)


def _rational_text(value: Q) -> str:
    """Allow exact outputs whose cube outgrows the interpreter's str limit."""
    try:
        return str(value)
    except ValueError:
        from decimal import Decimal
        def digits(n):
            if n.bit_length() > 100_000:
                raise ValueError("Rational exceeds the fallback output budget.")
            return format(Decimal(n), "f")
        a = digits(value.numerator)
        return a if value.denominator == 1 else a + '/' + digits(value.denominator)


def _weights(w: Weights) -> Weights:
    if len(w) != 3 or any(type(a) is not int or a < 1 for a in w):
        raise ValueError("Three positive integer widths are required.")
    return tuple(w)


def _corners(w: Weights):
    return product(*((0, a) for a in w))


def cdf(t: Clock, weights: Weights = WEIGHTS) -> Q:
    """Exact CDF of the box clock, not a fraction of angular volume."""
    t, w = _clock(t), _weights(weights)
    if t <= 0:
        return Q(0)
    if t >= sum(w):
        return Q(1)
    # Translate each subset of violated faces back to the positive orthant.
    volume6 = sum((-1) ** sum(a > 0 for a in corner)
                  * max(t - sum(corner), 0) ** 3 for corner in _corners(w))
    return volume6 / (6 * math.prod(w))


def _section(t: Q, w: Weights) -> tuple[Vertex, ...]:
    """Intersect all twelve box edges, then order the distinct points exactly."""
    points = set()
    for i in AXES:
        j, k = (i + 1) % 3, (i + 2) % 3
        for a, b in product((0, w[j]), (0, w[k])):
            y = [Q(0)] * 3
            y[j], y[k], y[i] = Q(a), Q(b), t - a - b
            if 0 <= y[i] <= w[i]:
                points.add(tuple(y))
    if len(points) <= 1:
        return tuple(points)

    # Projection to (y0,y1) is injective on sum(y)=t. Monotone chains
    # need only signed areas, avoiding trigonometry and floating tolerances.
    def chain(seq):
        stack = []
        for v in seq:
            while len(stack) >= 2:
                a, b = stack[-2:]
                area2 = ((b[0] - a[0]) * (v[1] - a[1])
                         - (b[1] - a[1]) * (v[0] - a[0]))
                if area2 > 0:
                    break
                stack.pop()
            stack.append(v)
        return stack[:-1]

    sorted_points = sorted(points)
    return tuple(chain(sorted_points) + chain(reversed(sorted_points)))


def _mask(v: Vertex, w: Weights) -> int:
    return sum(1 << i for i in AXES if v[i] in (0, w[i]))


def _components(masks: tuple[int, ...]) -> int:
    # Each encountered bit flip is attainable within a connected polygon.
    # Each missing bit labels a separate component.
    seen = 0
    for mask in masks:
        seen |= mask
    return 1 << (3 - seen.bit_count())


@dataclass(frozen=True)
class State:
    """Exact time, section, sheet quotient, and its derived observables."""
    t: Q
    weights: Weights
    kind: str
    vertices: tuple[Vertex, ...]
    vertex_masks: tuple[int, ...]
    edge_masks: tuple[int, ...]
    cells: tuple[int, int, int]
    components: int
    genus: int | None
    normalization: tuple[int, int] | None
    probability: Q

    @property
    def chi(self) -> int:
        v, e, f = self.cells
        return v - e + f

    @property
    def critical(self) -> tuple[tuple[int, int], ...]:
        """Return (vertex index, Morse index) pairs, including the endpoints."""
        return tuple((j, sum(x != 0 for x in self.vertices[j]))
                     for j, mask in enumerate(self.vertex_masks) if mask == 7)

    def as_dict(self):
        return {
            "time": _rational_text(self.t), "kind": self.kind, "weights": self.weights,
            "vertices": [[_rational_text(a) for a in v] for v in self.vertices],
            "vertex_masks": self.vertex_masks, "edge_masks": self.edge_masks,
            "critical": [{"vertex": j, "index": i} for j, i in self.critical],
            "cells_VEF": self.cells, "chi": self.chi, "components": self.components,
            "genus": self.genus, "cdf": _rational_text(self.probability),
            "normalization_components_and_genus": self.normalization,
        }


def state_at(t: Clock, weights: Weights = WEIGHTS) -> State:
    """Construct the full level at an exact rational clock value.

    Changing weights is an explicitly different model for sensitivity tests.
    """
    t, w = _clock(t), _weights(weights)
    p = _section(t, w)
    vm = tuple(_mask(v, w) for v in p)
    if len(p) < 2:
        # Outside life the level is empty. At either extremum all eight
        # lifts meet in one point, without any positive-dimensional face.
        return State(t, w, "point" if p else "empty", p, vm, (),
                     (len(p), 0, 0), len(p), None, None, cdf(t, w))
    em = tuple(_mask(tuple((x + y) / 2 for x, y in zip(a, b)), w)
               for a, b in zip(p, p[1:] + p[:1]))
    if any(m.bit_count() != 1 for m in em):
        raise ArithmeticError("A polygon edge must lie on exactly one box face.")
    # In the relative interior of each cell, all unpinned signs are free.
    v = sum(8 >> m.bit_count() for m in vm)
    e, f = 4 * len(em), 8
    pinches = vm.count(7)
    # Separating the two cone branches adds one vertex per pinch. The
    # normalized surface only permits flips from positive-length edges.
    # All components are congruent by the coordinate sign action.
    n = _components(em)
    chi_normal = v - e + f + pinches
    if chi_normal % (2 * n) or chi_normal > 2 * n:
        raise ArithmeticError("Inconsistent closed orientable normalization.")
    g = 1 - chi_normal // (2 * n)
    return State(t, w, "pinch" if pinches else "surface", p, vm, em,
                 (v, e, f), _components(vm), None if pinches else g,
                 (n, g), cdf(t, w))


@dataclass(frozen=True)
class Piece:
    """A singleton or open interval. None denotes an unbounded end."""
    lo: int | None
    hi: int | None
    sample: State

    @property
    def label(self) -> str:
        if self.lo == self.hi:
            return "{" + str(self.lo) + "}"
        return f"({self.lo if self.lo is not None else '-inf'},{self.hi if self.hi is not None else 'inf'})"

    @property
    def moving_axes(self) -> tuple[int | None, ...]:
        if self.lo == self.hi:
            return (None,) * len(self.sample.vertices)
        return tuple(next(i for i in AXES if not (m & (1 << i)))
                     for m in self.sample.vertex_masks)

    def at(self, t: Clock) -> State:
        """Evaluate this piece without re-intersecting the box."""
        t = _clock(t)
        if self.lo == self.hi and t == self.lo:
            return self.sample
        if ((self.lo is not None and t <= self.lo)
                or (self.hi is not None and t >= self.hi)):
            raise ValueError(f"Clock value outside {self.label}")
        dt = t - self.sample.t
        p = tuple(tuple(x + dt if i == axis else x for i, x in enumerate(v))
                  for v, axis in zip(self.sample.vertices, self.moving_axes))
        return replace(self.sample, t=t, vertices=p, probability=cdf(t, self.sample.weights))

    def as_dict(self):
        return {"domain": self.label, "moving_axes": self.moving_axes,
                "sample": self.sample.as_dict()}


def sweep(weights: Weights = WEIGHTS) -> tuple[Piece, ...]:
    """Produce a continuous-time atlas via a finite event sweep.

    A box edge appears or disappears only at the clock of an endpoint.
    Between such values each section vertex stays on its own box edge,
    moving at speed one in its free coordinate. Edge order and all gluing
    data persist. At a threshold we intersect afresh, merging coincident
    vertices before counting their lifts.
    """
    w = _weights(weights)
    events = sorted({sum(corner) for corner in _corners(w)})
    pieces = [Piece(None, 0, state_at(-1, w))]
    for j, b in enumerate(events):
        if j:
            a = events[j - 1]
            pieces.append(Piece(a, b, state_at(Q(a + b, 2), w)))
        pieces.append(Piece(b, b, state_at(b, w)))
    pieces.append(Piece(events[-1], None, state_at(events[-1] + 1, w)))
    return tuple(pieces)


@dataclass(frozen=True)
class Block:
    """Rows share all topological data from piece.sample.

    Divide k and y by ticks and the CDF numerators by cdf_denominator.
    Arrays are indexed [row], [row,vertex,coordinate], [row] respectively.
    """
    piece: Piece
    ticks: int
    k: np.ndarray
    y: np.ndarray
    cdf_numerators: np.ndarray

    @property
    def cdf_denominator(self) -> int:
        return 360 * self.ticks ** 3


def dense(ticks: int = 100_000, block_size: int = 16_384) -> Iterator[Block]:
    """Stream all L1 states for k/ticks, k=0..12*ticks, in bounded memory.

    This optional path needs NumPy. All arithmetic is exact int64. Fold
    at t=6 by complement symmetry. For 0 <= t <= 6 only the empty set
    and singletons contribute to the inclusion-exclusion sum. Each
    partial subtraction is nonnegative since the result is a volume.
    The largest intermediate is at most 360*ticks**3 <= 5.625e18.
    """
    import numpy as np

    if type(ticks) is not int or not 1 <= ticks <= MAX_TICKS:
        raise ValueError(f"ticks must be an integer from 1 through {MAX_TICKS}")
    if type(block_size) is not int or block_size < 1:
        raise ValueError("block_size must be a positive integer")
    d = ticks
    for piece in sweep()[1:-1]:
        offset = int(piece.lo != piece.hi)
        start, stop = piece.lo * d + offset, piece.hi * d + 1 - offset
        # y = intercept + e_axis * t on each open stratum.
        axes = piece.moving_axes
        base = np.array([[int(x - piece.sample.t if i == axis else x)
                          for i, x in enumerate(v)]
                         for v, axis in zip(piece.sample.vertices, axes)], dtype=np.int64) * d
        for a in range(start, stop, block_size):
            k = np.arange(a, min(a + block_size, stop), dtype=np.int64)
            y = np.broadcast_to(base, (len(k), *base.shape)).copy()
            for j, axis in enumerate(axes):
                if axis is not None:
                    y[:, j, axis] += k
            u = np.minimum(k, 12 * d - k)
            c = u ** 3
            for w in WEIGHTS:
                c -= np.maximum(u - w * d, 0) ** 3
            c = np.where(k <= 6 * d, c, 360 * d ** 3 - c)
            yield Block(piece, d, k, y, c)


def _consume(ticks: int):
    """Read every generated row. CRCs are replay markers only."""
    count = 0
    checks = [0, 0, 0]
    for block in dense(ticks):
        count += len(block.k)
        for j, a in enumerate((block.k, block.y, block.cdf_numerators)):
            checks[j] = zlib.crc32(a.astype("<i8", copy=False), checks[j])
    if count != 12 * ticks + 1:
        raise ArithmeticError("Incomplete dense replay.")
    return count, [f"{n:08x}" for n in checks]


def benchmark(ticks: int = 100_000, repeat: int = 5):
    """Single-process wall times after a full warm-up, excluding output."""
    import numpy as np

    if type(repeat) is not int or repeat < 1:
        raise ValueError("repeat must be a positive integer")
    reference = _consume(ticks)
    times = []
    for _ in range(repeat):
        start = time.perf_counter_ns()
        result = _consume(ticks)
        times.append(time.perf_counter_ns() - start)
        if result != reference:
            raise ArithmeticError("Replay mismatch.")
    count, checks = reference
    seconds = statistics.median(times) / 1e9
    return {
        "model": "LIMEN L1", "python": platform.python_version(),
        "numpy": np.__version__, "system": platform.system(), "machine": platform.machine(),
        "method": "one warm-up, then atlas construction, integer state blocks "
                  "and CRCs per run. No rendering, file I/O or interpreter startup.",
        "ticks_per_unit": ticks, "samples_per_run": count, "block_size": 16_384,
        "wall_ns": times, "median_seconds": seconds,
        "samples_per_second_at_median": round(count / seconds),
        "crc32_le_i64_k_y_cdf": checks,
    }


def main():
    parser = argparse.ArgumentParser(description="LIMEN / exact headless history")
    commands = parser.add_subparsers(dest="command")
    atlas = commands.add_parser("sweep", help="continuous-time atlas (default)")
    atlas.add_argument("--json", action="store_true", help="emit lossless atlas")
    query = commands.add_parser("at", help="one exact state with gluing data")
    query.add_argument("time", help="integer, decimal, or fraction. Use -- before a negative fraction.")
    bench = commands.add_parser("bench", help="time a dense replay with NumPy")
    bench.add_argument("--ticks", type=int, default=100_000, help="samples per unit clock")
    bench.add_argument("--repeat", type=int, default=5, help="timed runs after one warm-up")
    args = parser.parse_args()
    try:
        if args.command == "at":
            record = {"conventions": CONVENTIONS, "state": state_at(args.time).as_dict()}
        elif args.command == "bench":
            record = benchmark(args.ticks, args.repeat)
        elif getattr(args, "json", False):
            record = {
                "conventions": CONVENTIONS,
                "rule": "On each open interval add t - sample.time to the moving "
                        "coordinate of each corresponding vertex. All gluing and "
                        "topology stay fixed. Re-evaluate the CDF at t.",
                "atlas": [piece.as_dict() for piece in sweep()],
            }
        else:
            print("LIMEN   /   3 : 4 : 5    |    {} singleton, () open interval")
            print("TIME       WORLD      V   E   F   CHI   COMPONENTS   GENUS    C(t) at sample")
            for piece in sweep():
                s = piece.sample
                v, e, f = s.cells
                g = "-" if s.genus is None else str(s.genus)
                print(f"{piece.label:10} {s.kind:8} {v:3} {e:3} {f:3} {s.chi:5}"
                      f" {s.components:12} {g:>7}    C({s.t})={s.probability}")
            return
        print(json.dumps(record, indent=2))
    except (ValueError, ZeroDivisionError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
