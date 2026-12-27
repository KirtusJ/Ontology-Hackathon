"""Regression and adverse tests for LIMEN. Run python -m unittest -v test_limen.

Exact tests use only the standard library. Dense replay tests skip explicitly
if NumPy is unavailable. For a separate topology construction see the review.
"""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, permutations
from math import prod
import unittest

import limen as lm

try:
    import numpy as np
except ImportError:
    np = None


def projected_area(s):
    """Positive oriented shoelace area of the section in the y0,y1 plane."""
    p = s.vertices
    return sum((a[0] * b[1] - a[1] * b[0]
                for a, b in zip(p, p[1:] + p[:1])), Q(0)) / 2


def sheet_lifts(y, weights):
    """Exact sign representatives using +w for both choices at the upper seam."""
    return [tuple(x if x == w or (sheet >> i) & 1 == 0 else -x
                  for i, (x, w) in enumerate(zip(y, weights)))
            for sheet in range(8)]


class HistoryTests(unittest.TestCase):
    def test_complete_map(self):
        atlas = lm.sweep()
        self.assertEqual(len(atlas), 17)
        self.assertEqual([p.lo for p in atlas[1::2]], [0, 3, 4, 5, 7, 8, 9, 12])
        self.assertEqual([p.sample.critical[0][1] for p in atlas[1::2]],
                         [0, 1, 1, 1, 2, 2, 2, 3])
        self.assertEqual([p.sample.genus for p in atlas[2:-1:2]], [0, 1, 2, 3, 2, 1, 0])
        self.assertEqual([p.sample.chi for p in atlas],
                         [0, 1, 2, 1, 0, -1, -2, -3, -4, -3, -2, -1, 0, 1, 2, 1, 0])
        for piece in (atlas[0], atlas[-1]):
            self.assertEqual(piece.sample.kind, "empty")
            self.assertFalse(piece.sample.vertices)
            self.assertEqual(piece.sample.components, 0)
        for piece in atlas[1:-1]:
            self.assertEqual(piece.sample.components, 1)
        for piece in (atlas[1], atlas[-2]):
            self.assertEqual(piece.sample.kind, "point")
            self.assertEqual(piece.sample.cells, (1, 0, 0))
            self.assertIsNone(piece.sample.genus)
        for piece, g in zip(atlas[3:-2:2], [0, 1, 2, 2, 1, 0]):
            s = piece.sample
            self.assertEqual(s.kind, "pinch")
            self.assertEqual(s.normalization, (1, g))
            self.assertIsNone(s.genus)
            self.assertEqual(len(s.critical), 1)

    def test_vertex_identification_matters(self):
        s = lm.state_at(3)
        self.assertEqual(len(s.critical), 1)
        j, _ = s.critical[0]
        self.assertEqual(s.vertices[j], (3, 0, 0))
        self.assertEqual(s.vertex_masks[j], 7)
        wrong = s.edge_masks[j - 1] | s.edge_masks[j]
        # Gluing only the two incident seams would leave two lifts here.
        self.assertEqual(8 >> wrong.bit_count(), 2)
        self.assertEqual(len(set(sheet_lifts(s.vertices[j], s.weights))), 1)
        self.assertEqual(s.cells, (5, 12, 8))

    def test_long_exact_output(self):
        record = lm.state_at("1e-1433").as_dict()
        self.assertEqual(record["cdf"], "1/36" + "0" * 4300)
        self.assertEqual(record["genus"], 0)
        with self.assertRaises(ValueError):
            lm.state_at("1e-4097")
        with self.assertRaises(ValueError):
            lm.state_at("3" * 4097)

    def test_no_floating_gate_snap(self):
        eps = Q(1, 10**100)
        self.assertEqual(float(3 + eps), 3.0)  # adverse binary64 control
        self.assertEqual(lm.state_at(3 - eps).genus, 0)
        self.assertEqual(lm.state_at("3." + "0" * 99 + "1").genus, 1)
        self.assertEqual(lm.cdf(12 - eps), 1 - eps**3 / 360)
        for a in (True, False, 3.0, float("nan"), None):
            with self.assertRaises(TypeError):
                lm.state_at(a)
        for w in ((0, 1, 1), (1, -2, 3), (1, 2), (1, 2, True), (1, 2, 3.1)):
            with self.assertRaises(ValueError):
                lm.sweep(w)

    def test_every_piece_matches_direct_solver(self):
        eps = Q(1, 10**30)
        for p in lm.sweep():
            values = [p.sample.t]
            if p.lo != p.hi:
                for bound, direction in [(p.lo, 1), (p.hi, -1)]:
                    if bound is not None:
                        with self.assertRaises(ValueError):
                            p.at(bound)
                        values.extend([bound + direction * eps, bound + direction * Q(2, 7)])
            else:
                with self.assertRaises(ValueError):
                    p.at(p.lo + eps)
            for t in values:
                self.assertEqual(p.at(t), lm.state_at(t))

    def test_lifts_area_and_cdf(self):
        # Additional width triples deliberately change the premise.
        widths = set(combinations_with_replacement(range(1, 6), 3))
        widths.update(permutations(lm.WEIGHTS))
        widths.update([(3, 4, 7), (3, 4, 8)])
        for w in sorted(widths):
            atlas = lm.sweep(w)
            cumulative = Q(0)
            for p in atlas[1:-1]:
                s = p.sample
                vertices = set()
                for v, mask in zip(s.vertices, s.vertex_masks):
                    self.assertEqual(sum(v), s.t)
                    self.assertTrue(all(0 <= x <= a for x, a in zip(v, w)))
                    labels = sheet_lifts(v, w)
                    vertices.update(labels)
                    self.assertEqual(len(set(labels)), 8 >> mask.bit_count())
                    self.assertTrue(all(labels[k] == labels[k & ~mask] for k in range(8)))
                self.assertEqual(len(vertices), s.cells[0])
                if s.kind != "point":
                    self.assertGreater(projected_area(s), 0)
                    for a, b, mask in zip(s.vertices, s.vertices[1:] + s.vertices[:1], s.edge_masks):
                        mid = tuple((x + y) / 2 for x, y in zip(a, b))
                        labels = sheet_lifts(mid, w)
                        self.assertEqual(len(set(labels)), 4)
                        self.assertEqual(mask.bit_count(), 1)
                        self.assertTrue(all(labels[k] == labels[k ^ mask] for k in range(8)))
                if p.lo == p.hi:
                    self.assertEqual(s.probability, cumulative)
                    continue
                third = Q(p.lo * 2 + p.hi, 3)
                self.assertEqual(p.at(third), lm.state_at(third, w))
                # Unit Jacobian for (y0,y1,y2) -> (y0,y1,T). The projected area
                # is quadratic on each interval by the affine vertex rule.
                # Simpson integration is exact here and uses no signed subset sum.
                def integral(a, b):
                    values = [projected_area(lm.state_at(t, w)) for t in (a, (a + b) / 2, b)]
                    return (b - a) * (values[0] + 4 * values[1] + values[2]) / (6 * prod(w))

                self.assertEqual(cumulative + integral(Q(p.lo), s.t), s.probability)
                cumulative += integral(Q(p.lo), Q(p.hi))
            self.assertEqual(cumulative, 1)

    def test_changed_premises(self):
        tied = lm.state_at(3, (3, 3, 3))
        self.assertEqual(len(tied.critical), 3)
        self.assertEqual(tied.normalization, (1, 0))
        self.assertEqual(len(lm.sweep((3, 3, 3))), 9)
        dominant = (3, 4, 8)
        for t in (7, 8):
            singular = lm.state_at(t, dominant)
            self.assertEqual(singular.components, 1)
            self.assertEqual(singular.normalization, (2, 1))
        split = lm.state_at("7.5", dominant)
        self.assertEqual((split.components, split.genus), (2, 1))
        doubly_pinched = lm.state_at(7, (3, 4, 7))
        self.assertEqual(len(doubly_pinched.critical), 2)
        self.assertEqual(doubly_pinched.normalization, (2, 1))


@unittest.skipIf(np is None, "install NumPy to check fixed-point dense replay")
class DenseTests(unittest.TestCase):
    def test_fraction_backed_by_machine_integers(self):
        a,b=11_999_999,1_000_000
        native=Q(a,b)
        answer=1-Q(1,360*b**3)
        for x,y in [(np.int64(a),b),(a,np.int64(b)),(np.int64(a),np.int64(b))]:
            foreign=Q(x,y)
            self.assertEqual(lm.cdf(foreign),answer)
            self.assertEqual(lm.state_at(foreign),lm.state_at(native))
            self.assertEqual(lm.sweep()[-3].at(foreign),lm.state_at(native))
            self.assertIs(type(lm.cdf(foreign).numerator),int)

    def test_all_rows_on_short_grids(self):
        for d, block_size in ((1, 1), (2, 1), (7, 3), (101, 29)):
            k = 0
            for block in lm.dense(d, block_size):
                self.assertLessEqual(len(block.k), block_size)
                self.assertEqual(block.y.dtype, np.int64)
                self.assertEqual(block.cdf_numerators.dtype, np.int64)
                for tick, y, numerator in zip(block.k, block.y, block.cdf_numerators):
                    self.assertEqual(tick, k)
                    t = Q(k, d)
                    expected = lm.state_at(t)
                    self.assertEqual(block.piece.at(t), expected)
                    self.assertEqual(y.tolist(), [[x * d for x in v] for v in expected.vertices])
                    self.assertEqual(Q(int(numerator), block.cdf_denominator), expected.probability)
                    k += 1
            self.assertEqual(k, 12 * d + 1)

    def test_fixed_point_limits(self):
        d = lm.MAX_TICKS
        self.assertLess(360 * d**3, 2**63)
        for invalid in (False, 0, -1, d + 1, 2.0):
            with self.assertRaises(ValueError):
                next(lm.dense(invalid))
        with self.assertRaises(ValueError):
            next(lm.dense(1, 0))
        previous, total = -1, 0
        for block in lm.dense(d):
            self.assertTrue(np.all(block.y.sum(axis=2) == block.k[:, None]))
            self.assertTrue(np.all(np.diff(block.cdf_numerators) > 0))
            self.assertGreater(block.cdf_numerators[0], previous)
            for i in (0, -1):
                t = Q(int(block.k[i]), d)
                self.assertEqual(lm.cdf(t), Q(int(block.cdf_numerators[i]), block.cdf_denominator))
            previous = int(block.cdf_numerators[-1])
            total += len(block.k)
        self.assertEqual(previous, 360 * d**3)
        self.assertEqual(total, 12 * d + 1)


if __name__ == "__main__":
    unittest.main()
