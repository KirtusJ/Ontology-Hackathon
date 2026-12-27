"""Separate deterministic tests for BASIS.md, questions 3 and 4.

Run with Python 3.10+ and the standard library. Add --compare to test limen.cdf.
The optional --film check needs NumPy. Only that check uses floating point.
The continuum arguments and the scope of these tests are in review/observables.md.
"""

import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import prod, sqrt


W = (3, 4, 5)


def require(condition, witness):
    if not condition:
        raise AssertionError(witness)


def q(r):
    """The signed half-angle tangent r is finite except at pi (None)."""
    return F(1) if r is None else F(r*r, 1+r*r)


def clock(mark):
    return sum(w*q(r) for w, r in zip(W, mark, strict=True))


def rate(mark):
    return 2*sum(w*q(r)*(1-q(r)) for w, r in zip(W, mark, strict=True))


def advance(mark, scale):
    """Use exp(delta s) as the parameter, so rational scales remain exact."""
    if scale <= 0:
        raise ValueError("The scale must be positive.")
    return tuple(None if r is None else scale*r for r in mark)


def check_transport():
    grid = (None, -3, -1, F(-1, 3), 0, F(1, 3), 1, 3)
    moving = fixed = 0
    for mark in product(grid, repeat=3):
        lo = sum(w for w, r in zip(W, mark) if r is None)
        hi = sum(w for w, r in zip(W, mark) if r != 0)
        t = clock(mark)
        speed = rate(mark)
        left, right = advance(mark, F(1, 7)), advance(mark, F(7))
        require(advance(left, F(7)) == mark, mark)
        if lo == hi:
            fixed += 1
            require(speed == 0 and t == lo and left == mark == right, mark)
        else:
            moving += 1
            require(speed > 0 and lo < clock(left) < t < clock(right) < hi, mark)
    require((fixed, moving) == (8, 504), (fixed, moving))
    # The same gate time can name an equilibrium and a moving mark.
    saddle = (None, 0, 0)
    moving_at_three = (0, 1, F(1, 2))
    require(clock(saddle) == 3 and advance(saddle, 2) == saddle, saddle)
    require(clock(moving_at_three) == 3 and rate(moving_at_three) == F(18, 5),
            moving_at_three)
    print(f"Transport: {fixed} fixed, {moving} moving. Exact forward and reverse steps.")


def cdf_grid(widths):
    """Independently convolve unit cubes. Return C(k/3) up to the support end."""
    # For a unit cube, the entries are 162 times the CDF at 0, 1/3, ..., 3.
    # They come from integrating the triangular density of two uniforms.
    unit = (0, 1, 8, 27, 61, 101, 135, 154, 161, 162)
    counts = Counter(map(sum, product(*map(range, widths))))
    return tuple(
        F(sum(n*unit[max(0, min(9, k-3*j))] for j, n in counts.items()),
          162*prod(widths))
        for k in range(3*sum(widths)+1)
    )


def normalized_jumps(cdf):
    """Each unit interval carries a cubic. Its third difference gives C'''/27."""
    slabs = [F(0)]
    for k in range(0, len(cdf)-1, 3):
        a, b, c, d = cdf[k:k+4]
        slabs.append(27*(d-3*c+3*b-a))
    slabs.append(F(0))
    return tuple((v-u)/slabs[1] for u, v in zip(slabs, slabs[1:]))


def recover(coeff):
    """Inverse on the promised family of three integer widths, low powers first."""
    widths = []
    for _ in range(3):
        m = next((i for i in range(1, len(coeff)) if coeff[i]), None)
        if m is None or coeff[m] >= 0:
            raise ValueError("Expected a negative leading correction.")
        widths.append(m)
        # Exact division by 1 - z**m using the low-to-high recurrence.
        quotient = list(coeff)
        for j in range(m, len(coeff)):
            quotient[j] += quotient[j-m]
        if any(quotient[-m:]):
            raise ValueError("Nonzero remainder.")
        coeff = quotient[:-m]
    if coeff != [1]:
        raise ValueError("Expected exactly three factors.")
    return tuple(widths)


def check_inverse(compare=False):
    if compare:
        from limen import cdf as simulator_cdf
    count = 0
    samples = 0
    for widths in combinations_with_replacement(range(1, 17), 3):
        cdf = cdf_grid(widths)
        coeff = normalized_jumps(cdf)
        require(recover(coeff) == widths, widths)
        count += 1
        if compare:
            for i, expected in enumerate(cdf):
                t = F(i, 3)
                actual = simulator_cdf(t, widths)
                require(actual == expected, (widths, t, actual, expected))
                samples += 1
    require(count == 816, count)
    original = cdf_grid(W)
    require(original[18] == F(1, 2), original[18])
    jumps = normalized_jumps(original)
    require(jumps == (1, 0, 0, -1, -1, -1, 0, 1, 1, 1, 0, 0, -1), jumps)
    tied = normalized_jumps(cdf_grid((1, 2, 3)))
    require(tied[3] == 0, tied)
    try:
        recover(jumps[:-1]+(0,))
    except ValueError:
        pass
    else:
        raise AssertionError("Missing final jump accepted.")
    print(f"Inverse: {count} triples recovered. Hidden tie at 3. Damaged jump rejected.")
    if compare:
        print(f"Simulator: {samples} exact CDF values agree with unit-cube integration.")


def regular_cover(k, t):
    """Count connected components and Euler characteristic of a regular fiber."""
    if type(k) is not int or k <= 0:
        raise ValueError("Expected a positive integer winding.")
    if not (0 < t < sum(W)) or t in (3, 4, 5, 7, 8, 9):
        raise ValueError("Expected a nonempty regular level.")
    sizes = (2*k, 2, 2)
    # On a facet, the remaining two coordinates lie in a rectangle.
    active = [(i, b) for i, w in enumerate(W) for b in (0, 1)
              if 0 < t-w*b < sum(W)-w]
    unseen = set(product(*map(range, sizes)))
    sheets = len(unseen)
    components = 0
    while unseen:
        components += 1
        todo = [unseen.pop()]
        while todo:
            s = todo.pop()
            for i, b in active:
                # Sector m meets boundary m on its left, m+1 on its right.
                step = -1 if s[i] % 2 == b else 1
                neighbor = s[:i] + ((s[i]+step) % sizes[i],) + s[i+1:]
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    todo.append(neighbor)
    sides = len(active)
    vertices, edges = sheets*sides//4, sheets*sides//2
    return components, vertices-edges+sheets


def check_cover():
    for k in (1, 2):
        for t in (1, 11):
            require(regular_cover(k, t) == (k, 2*k), (k, t))
        require(regular_cover(k, 6) == (1, -4*k), k)
    print("Cover: t=1,11 components 1 vs 2. At t=6 both connected, chi -4 vs -8.")


def scale_bracket(seed, t):
    """Bracket z=exp(2s) using exact integer signs in u=z/(1+z).

    For u=n/d and squared seed p/b, the coordinate q is np/(np+(d-n)b).
    Each q increases on [0,1]. Test the weighted sum against t by clearing
    positive denominators. This uses the original chart even at late times.
    """
    squares = [F(float(a))**2 for a in seed]
    require(len(squares) == 3 and min(squares) > 0 and 0 < t < sum(W), (seed, t))
    d = 1 << 160
    lo, hi = 0, d
    while hi-lo > 1:
        n = (hi+lo)//2
        nums = [n*c.numerator for c in squares]
        x, y, z = nums
        i, j, k = [v + (d-n)*c.denominator for v, c in zip(nums, squares)]
        if t.denominator*(3*x*j*k + 4*y*i*k + 5*z*i*j) < t.numerator*i*j*k:
            lo = n
        else:
            hi = n
    require(0 < lo < hi < d, (seed, t))
    return F(lo, d-lo), F(hi, d-hi)


def check_film():
    """Test the chart before projection. All errors here are sample observations."""
    import numpy as np
    from geometry import OPEN, FIRST, MID, FPS, camera, clock as schedule
    from tracers import launch, positions, pack

    def distance(a, b):
        require(np.isfinite(a).all() and np.isfinite(b).all(), "non-finite angle")
        return np.abs(np.remainder(a-b+np.pi, 2*np.pi)-np.pi)

    def world_time(angles):
        return np.sum((1-np.cos(angles))*W, axis=-1)/2

    # Prescribe signed rational tangents at a known s, then ask the solver
    # to find the position using only the clock. Test the reciprocal orbit too.
    angular = 0.
    for seed in ((1, -1, 1), (F(1, 3), -2, F(5, 4))):
        a = np.array([seed], dtype=float)
        for exponent in (-26, -10, -3, -1, 0, 1, 3, 10, 26):
            mark = advance(seed, F(2)**exponent)
            theta = 2*np.arctan(np.array(mark, dtype=float))
            t = clock(mark)
            r = float(min(t, 12-t))
            for vector, late, target in ((a, t > 6, theta),
                                         (-1/a, t <= 6, theta+np.pi)):
                phase, _ = positions(vector, r, late)
                angular = max(angular, distance(phase+late*np.pi, target).max())
    require(angular < 1e-8, angular)

    a = launch(6144)
    early, _ = positions(a, 6, False)
    late, _ = positions(a, 6, True)
    seam = distance(early, late+np.pi).max()
    # Omitting the chart translation preserves the clock at 6 but breaks position.
    require(seam < 1e-8 and distance(early, late).min() > 3., seam)
    require(np.abs(world_time(late)-6).max() < 1e-8, "midpoint control")

    first = (OPEN+1, OPEN+2, OPEN+FPS, OPEN+5*FPS, FIRST-1, FIRST,
             FIRST+1, FIRST+4*FPS, FIRST+8*FPS, MID-1, MID)
    frames = sorted(set(first) | {2*MID-i for i in first})
    # Every 384th row, the last row, the other equatorial neighbor and a
    # near-coordinate-plane stress case per dimension. Suppress repeated indices.
    indices = sorted(set(range(0, len(a), 384)) | {len(a)-1, len(a)//2-1}
                     | set(np.argmin(np.abs(a), axis=0)))
    relative = actual = packed = position = 0.
    copies = 0
    for frame in frames:
        r, second = schedule(frame)
        require(r > 0 and second == (frame > MID), frame)
        shift = np.pi if second else 0.
        t = 12-r if second else r
        phase, _ = positions(a, r, second)
        require(np.isfinite(phase).all() and
                np.all(np.sign(phase) == np.sign(-a if second else a)), frame)
        exact_t = 12-F(r) if second else F(r)
        for row in indices:
            lo, hi = scale_bracket(a[row], exact_t)
            require((hi-lo)*(1 << 60) < lo, (frame, row))
            expected = 2*np.arctan(a[row]*sqrt(float(lo)))
            position = max(position, distance(phase[row]+shift, expected).max())
        # A complementary phase measures distance to the last point.
        local = np.sum(W*np.sin(phase/2)**2, axis=1)
        relative = max(relative, np.max(np.abs(local-r)/r))
        actual = max(actual, np.max(np.abs(world_time(phase+shift)-t)))
        center, scale, _ = camera(r, second, frame/FPS)
        points = pack(a, r, second, center, scale)
        require(len(points) > 0 and points.dtype == np.float32 and
                np.isfinite(points).all(), frame)
        # Decode the camera-relative float32 positions before rotation.
        angles = points[:, :3].astype(float)*scale+center+shift
        packed = max(packed, np.max(np.abs(world_time(angles)-t)))
        copies += len(points)
    require(position < 1e-8 and relative < 1e-8 and actual < 1e-8 and packed < 1e-5,
            (position, relative, actual, packed))
    print(f"Film: {len(frames)} frames x {len(a)} marks, {copies} packed copies.")
    print(f"Position vs {len(indices)*len(frames)} bracketed scales: {position:.4g} rad.")
    print(f"Angular maxima (rad): known orbit/reversal {angular:.4g}, seam {seam:.4g}.")
    print(f"Clock maxima: relative to pole distance {relative:.4g}, "
          f"absolute before {actual:.4g} and after packing {packed:.4g}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true", help="also compare to limen.cdf")
    parser.add_argument("--film", action="store_true", help="sample the NumPy tracer charts")
    args = parser.parse_args()
    check_transport()
    check_inverse(args.compare)
    check_cover()
    if args.film:
        check_film()
