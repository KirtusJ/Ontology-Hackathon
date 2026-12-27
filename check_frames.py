"""Check every frame of the 84-second edit against the exact L1 clock.

    python check_frames.py

Tests CPU geometry and the packed triangle anchors sent to the renderer.
No OpenGL context or video file is needed. This does not check shader
evaluation, screen-space geometry, legibility or media encoding.
"""
from fractions import Fraction as Q
import json
import math
import platform

import numpy as np

import geometry as film
import limen


def require(ok, *context):
    if not ok:
        raise ValueError(context)


def distance(measured, target):
    """Subtract from the rational target before rounding the error for reports."""
    return abs(Q.from_float(float(measured)) - target)


def reference(frame):
    """Exact clock at zero-based 30 fps frame. Hold both points for titles."""
    sec = Q(frame, 30)
    s = min(sec, 84 - sec)
    if s <= 4:
        r = Q(0)
    elif s < 30:
        u = (s - 4) / 26
        # Quintic onset, matched to the middle ramp at slope 1/4.
        r = u**5 * (23 - 17 * u) / 2
    else:
        r = (s - 18) / 4
    return (r if sec <= 42 else 12 - r), r


def check():
    require((film.COUNT, film.FPS, film.OPEN, film.END) == (2520, 30, 120, 2400),
            "edit timing changed")
    require(tuple(film.W) == limen.WEIGHTS, "weights")
    # Empirical acceptance thresholds, not rigorous floating-point enclosures.
    eps64 = float(np.finfo(np.float64).eps)
    eps32 = float(np.finfo(np.float32).eps)
    limits = {"clock": 32 * eps64, "section": 32 * eps64,
              "anchor_clock": 16 * eps32, "offset_radians": 16 * eps32}
    worst = {name: 0.0 for name in limits}
    gates = []
    counts = {"point": 0, "surface": 0, "pinch": 0}
    previous = None
    triangle_count = 0

    def observe(name, error):
        require(0 <= error <= limits[name], "frame", f, name, error)
        worst[name] = max(worst[name], float(error))

    for f in range(2520):
        t, exact_r = reference(f)
        model = limen.state_at(t)
        counts[model.kind] += 1
        if model.critical and 120 <= f <= 2400:
            gates.append((f, int(t)))
        r, second = film.clock(f)
        require(second == (t > 6), "chart", f)
        if 120 < f <= 2400:
            require(previous < t, "non-increasing clock", f)
        previous = t
        if exact_r == 0:
            require(r == 0 and model.kind == "point", "hold", f)
            continue
        observe("clock", distance(r, exact_r) / exact_r)

        # A half-turn in all angles replaces each y_i with w_i - y_i.
        # The projected polygon keeps its orientation up to cyclic rotation.
        expected = [[w - y if second else y for w, y in zip(limen.WEIGHTS, v)]
                    for v in model.vertices]
        mean = [sum(column) / len(expected) for column in zip(*expected)]
        centroid, actual = film.section(r)
        require(actual.shape == (len(expected), 3), "vertex count", f)
        first = np.argmin(np.max(np.abs(actual - np.array(expected[0], float)), axis=1))
        ordered = np.roll(actual, -first, axis=0)
        error = max(distance(a, b) for v, u in zip(ordered, expected) for a, b in zip(v, u))
        center_error = max(distance(a, b) for a, b in zip(centroid, mean))
        observe("section", max(error, center_error) / exact_r)

        # Check the packed input, including periodic copies. All three anchors
        # of every fan triangle must still satisfy the local clock.
        center, height, _ = film.camera(r, second, f / 30)
        packed = film.instances(r, center, height)
        require(packed.dtype == np.float32 and len(packed) and packed.shape[1] == 15,
                "instance format", f)
        triangle_count += len(packed)
        anchors = packed[:, :9].astype(float).reshape(-1, 3)
        require(np.all((anchors >= 0) & (anchors <= 1)), "box violation", f)
        heights = anchors @ limen.WEIGHTS  # float32 inputs evaluated in float64
        error = max(distance(heights.min(), exact_r), distance(heights.max(), exact_r))
        observe("anchor_clock", error / exact_r)
        require(np.all(np.abs(packed[:, 9:12]) == 1), "sheet sign", f)
        offset = packed[:, 12:15].astype(float) + center
        observe("offset_radians", np.max(np.abs(offset - np.rint(offset / math.tau) * math.tau)))

    require(gates == [(120, 0), (900, 3), (1020, 4), (1140, 5),
                      (1380, 7), (1500, 8), (1620, 9), (2400, 12)], "event coverage", gates)
    require(tuple(t for _, t in gates) == tuple(film.GATES), "labels")
    return {
        "passed": True, "python": platform.python_version(), "numpy": np.__version__,
        "frames": 2520, "fps": 30, "kinds_including_title_holds": counts,
        "gate_frames_and_times": gates, "fan_triangles_including_copies": triangle_count,
        "metric": "Absolute clock and coordinate errors against rational targets, "
                  "divided by distance to nearest endpoint. Float32 anchors "
                  "evaluated in float64. Copy offset errors in radians against "
                  "float64 multiples of 2pi. CPU inputs only.",
        "tolerance": limits, "largest_observed": worst,
    }


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
