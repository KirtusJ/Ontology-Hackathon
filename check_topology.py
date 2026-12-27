"""LIMEN L1 topology check. Only the Python standard library is needed.

Run python check_topology.py, or use --json for the full set of tested cases.
No imports from the simulator. The clock is exactly piecewise linear in three
folded circle coordinates. See review/topology.md for the finite reduction.
"""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from fractions import Fraction as Q
from itertools import combinations, permutations, product
import json


def require(condition, context):
    if not condition:
        raise ValueError(context)


def history(weights=(3, 4, 5), seam="product", half=2):
    """Return integer heights half*T and a compatible periodic triangulation.

    Each half circle has 'half' equal q-intervals. In each small cube, start
    at its even corner and step to odd coordinates in all six axis orders.
    The resulting diagonals agree on common faces, even under reflection.
    """
    require(type(half) is int and half >= 2, half)
    require(len(weights) == 3 and all(type(w) is int and w > 0 for w in weights), weights)
    require(seam in ("product", "cut", "twist", "double"), seam)
    n = 2 * half
    nx = 2 * n if seam == "double" else n

    def vertex(x, y, z):
        if x == nx and seam != "cut":
            x = 0
            if seam == "twist":
                y = -y
        return x, y % n, z % n

    heights = {}
    tetrahedra = set()
    for base in product(range(nx), range(n), range(n)):
        for order in permutations(range(3)):
            p = [b + b % 2 for b in base]
            tet = [vertex(*p)]
            for axis in order:
                p[axis] += 1 - 2 * (base[axis] % 2)
                tet.append(vertex(*p))
            tetrahedra.add(tuple(sorted(tet)))
            for v in tet:
                heights[v] = sum(w * min(i % n, (-i) % n) for w, i in zip(weights, v))
    require(len(tetrahedra) == 6 * nx * n * n, "lost a tetrahedron")
    require(len(heights) == (nx + int(seam == "cut")) * n * n, "wrong period")
    facets = Counter(face for tet in tetrahedra for face in combinations(tet, 3))
    if seam == "cut":
        require(set(facets.values()) == {1, 2}, "control cut failed")
    else:
        require(set(facets.values()) == {2}, "incompatible grid diagonals")
    return half, heights, sorted(tetrahedra)


def slice_complex(grid, t):
    """Vertices are identified by the minimal ambient simplex containing them.

    A cut point on a strict crossing edge is uniquely determined by that edge
    and t. A vertex hit exactly is represented once, even if many tetrahedra
    contain it. No coordinate rounding, welding tolerance or floating point.
    """
    require(type(t) in (int, Q), "pass an integer or Fraction")
    half, heights, cells = grid
    delta = {v: h * t.denominator - half * t.numerator for v, h in heights.items()}
    vertices, edges, faces = set(), set(), set()
    for cell in cells:
        pts = [(v,) for v in cell if delta[v] == 0]
        pts += [(v, w) for v, w in combinations(cell, 2) if delta[v] * delta[w] < 0]
        vertices.update(pts)
        if len(pts) == 2:
            edges.add(tuple(sorted(pts)))
        elif len(pts) == 3:
            faces.add(tuple(sorted(pts)))
        elif len(pts) == 4:
            # Opposite vertices in a section quadrilateral lie on disjoint edges.
            require(all(len(v) == 2 for v in pts), "constant tetrahedron")
            a = pts[0]
            opposite = [b for b in pts[1:] if set(a).isdisjoint(b)]
            require(len(opposite) == 1, "bad quadrilateral")
            b = opposite[0]
            for c in pts[1:]:
                if c != b:
                    faces.add(tuple(sorted((a, b, c))))
        else:
            require(len(pts) <= 1, "unexpected section")
    edges.update(e for f in faces for e in combinations(f, 2))
    return vertices, edges, faces


def components(vertices, edges):
    graph = {v: set() for v in vertices}
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)
    remaining = set(vertices)
    while remaining:
        todo = [remaining.pop()]
        seen = set()
        while todo:
            v = todo.pop()
            seen.add(v)
            new = graph[v] & remaining
            remaining -= new
            todo.extend(new)
        yield seen


def rank(columns):
    """Binary Gaussian elimination with a bit for each row."""
    basis = {}
    for column in columns:
        while column:
            pivot = column.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = column
                break
            column ^= basis[pivot]
    return len(basis)


def betti(vertices, edges, faces):
    vbit = {v: 1 << i for i, v in enumerate(vertices)}
    ebit = {e: 1 << i for i, e in enumerate(edges)}
    r1 = rank(vbit[a] ^ vbit[b] for a, b in edges)
    r2 = rank(ebit[a, b] ^ ebit[b, c] ^ ebit[a, c] for a, b, c in faces)
    b = (len(vertices) - r1, len(edges) - r1 - r2, len(faces) - r2)
    require(b[0] == sum(1 for _ in components(vertices, edges)), "component mismatch")
    return b


class BoundaryError(ValueError):
    """At least one edge fails the closed surface incidence test."""


def check_links(vertices, edges, faces):
    """Check every edge and every vertex link. Return the branch decomposition."""
    incidences = Counter()
    links = {v: set() for v in vertices}
    for face in faces:
        for v in face:
            opposite = tuple(x for x in face if x != v)
            incidences[opposite] += 1
            links[v].add(opposite)
    bad = sum(incidences[e] != 2 for e in edges)
    if bad:
        raise BoundaryError(f"{bad} edges with incidence other than two")
    require(set(incidences) == edges, "missing edge")
    branches = {}
    for v, link in links.items():
        degree = Counter(u for edge in link for u in edge)
        require(set(degree.values()) == {2}, ("link is not a union of cycles", v))
        branches[v] = list(components(degree, link))
    return branches


def coherent_orientation(faces):
    """Can all faces be signed so shared oriented edges cancel over Z?"""
    joins = defaultdict(list)
    for f in faces:
        a, b, c = f
        for edge, sign in (((a, b), 1), ((b, c), 1), ((a, c), -1)):
            joins[edge].append((f, sign))
    graph = defaultdict(list)
    for (u, su), (v, sv) in joins.values():
        graph[u].append((v, -su * sv))
        graph[v].append((u, -su * sv))
    orientation = {}
    for seed in faces:
        if seed in orientation:
            continue
        orientation[seed] = 1
        todo = [seed]
        while todo:
            f = todo.pop()
            for g, relation in graph[f]:
                value = orientation[f] * relation
                if g not in orientation:
                    orientation[g] = value
                    todo.append(g)
                elif orientation[g] != value:
                    return False
    return True


def normalize(faces, branches):
    """Separate a vertex into one vertex per link cycle and reconstruct all faces."""
    branch = {(v, u): i for v, groups in branches.items()
              for i, group in enumerate(groups) for u in group}
    normal = set()
    for face in faces:
        lifted = []
        for v in face:
            labels = {branch[v, u] for u in face if v != u}
            require(len(labels) == 1, "face crosses a cut")
            lifted.append((v, labels.pop()))
        normal.add(tuple(lifted))
    vertices = {v for f in normal for v in f}
    edges = {e for f in normal for e in combinations(f, 2)}
    return vertices, edges, normal


@dataclass(frozen=True)
class Result:
    cells: tuple
    betti_F2: tuple
    chi: int
    pinches: int
    orientable_after_split: bool | None
    genera_after_split: tuple | None


def inspect(grid, t):
    v, e, f = slice_complex(grid, t)
    cells = (len(v), len(e), len(f))
    b = betti(v, e, f)
    chi = len(v) - len(e) + len(f)
    require(chi == b[0] - b[1] + b[2], "Euler check failed")
    if not f:
        require(not e, "isolated edges")
        return Result(cells, b, chi, 0, None, None)
    branches = check_links(v, e, f)
    pinched = {x for x, groups in branches.items() if len(groups) != 1}
    require(all(len(branches[x]) == 2 for x in pinched), "more than two branches")
    # A disconnected link should occur exactly at the original circle extrema.
    half = grid[0]
    critical = {p for p in v if len(p) == 1 and all(i % half == 0 for i in p[0])}
    require(pinched == critical, ("incorrect singular locus", t, pinched, critical))
    oriented = coherent_orientation(f)
    if pinched:
        nv, ne, nf = normalize(f, branches)
        require((len(nv), len(ne), len(nf)) == (len(v) + len(pinched), len(e), len(f)),
                "splitting changed unintended cells")
        require(all(len(g) == 1 for g in check_links(nv, ne, nf).values()), "bad split")
        require(coherent_orientation(nf) == oriented, "inconsistent orientation test")
    else:
        nv, ne, nf = v, e, f
    comps = list(components(nv, ne))
    require(len(comps) == b[2], "split component count differs from b2")
    genera = []
    for part in comps:
        local_chi = len(part) - sum(a in part for a, _ in ne) + sum(a in part for a, _, _ in nf)
        if oriented:
            require(local_chi <= 2 and local_chi % 2 == 0, "invalid surface Euler value")
            genera.append(1 - local_chi // 2)
    return Result(cells, b, chi, len(pinched), oriented, tuple(sorted(genera)) if oriented else None)


# Expected L1 only. No target values enter the construction or the rank tests.
TIMES = (0, 3, 4, 5, 7, 8, 9, 12)
REGULAR = (0, 1, 2, 3, 2, 1, 0)
SPLIT = (0, 1, 2, 2, 1, 0)


def check_target(t, r):
    i = bisect_left(TIMES, t)
    if t < 0 or t > 12:
        require(r.cells == (0, 0, 0), ("exterior", t))
    elif t in (0, 12):
        require(r.cells == (1, 0, 0), ("endpoint", t))
    else:
        pinch = int(t == TIMES[i])
        g = SPLIT[i - 1] if pinch else REGULAR[i - 1]
        require(r.betti_F2 == (1, 2*g + pinch, 1) and r.pinches == pinch
                and r.genera_after_split == (g,), ("topology mismatch", t, r))
    return 2*i + int(t in TIMES)


def witnesses(levels):
    """Hit every vertex height and one representative per complementary interval."""
    levels = sorted(set(levels))
    yield levels[0] - 1
    for left, right in zip(levels, levels[1:]):
        yield left
        yield Q(left + right, 2)
    yield levels[-1]
    yield levels[-1] + 1


def controls():
    report = {}
    twisted = history(seam="twist")
    for t in (0, 12):
        require(inspect(twisted, t).cells == (1, 0, 0), ("twisted endpoint", t))
    for label, grid, t, b, pinches, genera in (
        ("unchanged", history(), Q(7, 2), (1, 2, 1), 0, (1,)),
        ("reflected seam", twisted, Q(7, 2), (1, 2, 1), 0, None),
        ("two-fold near birth", history(seam="double"), 1, (2, 0, 2), 0, (0, 0)),
        ("two-fold midpoint", history(seam="double"), 6, (1, 10, 1), 0, (5,)),
        ("dominant at saddle", history((3, 4, 8)), 7, (1, 4, 2), 1, (1, 1)),
        ("dominant after saddle", history((3, 4, 8)), Q(15, 2), (2, 4, 2), 0, (1, 1)),
        ("triple coincidence", history((3, 3, 3)), 3, (1, 3, 1), 3, (0,)),
    ):
        r = inspect(grid, t)
        require((r.betti_F2, r.pinches, r.genera_after_split) == (b, pinches, genera),
                ("control failed", label, t, r))
        require(r.orientable_after_split == (genera is not None), ("orientation", label))
        report[label] = {"t": str(t), **asdict(r)}
    try:
        inspect(history(seam="cut"), 1)
    except BoundaryError as exc:
        report["missing seam"] = {"t": "1", "detected": str(exc)}
    else:
        raise ValueError("lost seam went undetected")
    return report


def audit():
    g = history()
    half, heights, _ = g
    tested = {}
    strata = set()
    for t in witnesses(Q(h, half) for h in heights.values()):
        r = inspect(g, t)
        strata.add(check_target(t, r))
        tested[str(t)] = asdict(r)
    require(strata == set(range(17)), "incomplete coverage")
    public = {}
    finer = history(half=3)
    for t in witnesses(TIMES):
        r = inspect(g, t)
        check_target(t, r)
        check_target(t, inspect(finer, t))
        public[str(t)] = asdict(r)
    for gate in TIMES:
        for sign in (-1, 1):
            adjacent = gate + Q(sign, 10**40)
            check_target(adjacent, inspect(g, adjacent))
    return {"strata": public, "subdivision": tested, "controls": controls()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print all measured cell counts")
    args = parser.parse_args()
    result = audit()
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("    t        V   E   F    b0 b1 b2   chi   pinches   genera after split")
        for t, r in result["strata"].items():
            print(f"{t:>5}   %5d%4d%4d    %2d %2d %2d %5d %8d   %s" %
                  (*r["cells"], *r["betti_F2"], r["chi"], r["pinches"], r["genera_after_split"]))
        print(f"PASS  {len(result['subdivision'])} exact subdivision cases cover 17 strata.")
        print("PASS  Second grid at all 17 representatives and base grid at each gate +/- 10^-40.")
        print("PASS  Reflected seam shares both singleton endpoints.")
        for label, r in result["controls"].items():
            detail = r.get("detected") or (
                f"b={r['betti_F2']}  oriented={r['orientable_after_split']}  "
                f"pinches={r['pinches']}  split genera={r['genera_after_split']}")
            print(f"PASS  {label} at {r['t']}  {detail}")
