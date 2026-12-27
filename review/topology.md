# Why the six pinches are self-contacts

**Finding.** The topology claim in [L1](../BASIS.md), question 1, is **SUPPORTED_IN_SCOPE** for the stated product of three circles. Each interior critical world is a connected closed orientable surface with two distinct points identified. The genus below belongs to the surface *before* that identification. A reflected seam defeats the stronger inference that a clock distribution by itself determines topology.

## Direct proof

The derivative in direction i is (wᵢ/2) sin θᵢ. Each critical coordinate must be 0 or π, yielding the eight distinct subset sums of 3, 4 and 5. Near each such point use local coordinates uᵢ = √wᵢ sin((θᵢ − θᵢ*)/2). The derivative of this coordinate change at the point is invertible. The clock difference is exactly a sum of signed squares uᵢ² with a minus sign precisely at the π coordinates. Its zero level is a point at either extremum. At an interior critical point its link consists of two disjoint circles.

The local picture leaves a question. Could the circles belong to separate worlds meeting at one point? In the box 0 ≤ yᵢ ≤ wᵢ, the plane Σyᵢ = t cuts out a convex polygon for 0 < t < 12. Take its eight inverse sign sheets. Crossing a side at yᵢ = 0 or wᵢ glues opposite choices of sign i. A lower side has positive length exactly when 0 < t < 12 − wᵢ. An upper side has positive length exactly when wᵢ < t < 12. Since every wᵢ < 6, at least one side for **each** sign occurs, even at a pinch. Thus all eight sheet interiors communicate through open sides, without using any vertex. Separating the two branches at a pinch leaves a connected surface.

For m sides and k box corners on the polygon, there are 8 faces, 4m edges and 2m − k vertices in the quotient. Each ordinary polygon vertex has two preimages and each box corner has one. Resolving each pinch separates one vertex into two, giving Euler characteristic 8 − 2m. The regular part is oriented by the increasing clock normal in the oriented history. That orientation extends over the separated disk centers. Applying [Lurie, Lecture 33, Theorem 1](https://www.math.ias.edu/~lurie/937notes/937Lecture33.pdf) to the resulting connected compact oriented surface gives genus m − 3. Identifying the two centers recovers the original singular fiber.

## A separate exact check

Run `python check_topology.py` in the repository root. Add `--json` for cell counts at every subdivision case. [The checker](../check_topology.py) imports no simulator code. It works in the history *before* taking slices.

1. Parameterize each circle by r from 0 to 2 with its ends identified. On the first semicircle r = q and on the second r = 2 − q, where q = sin²(θ/2). Strict monotonicity on each half makes this an exact homeomorphism. Its inverse need not preserve distances. The clock is affine in each half-circle box.
2. Divide each half into two equal r intervals. Each small cube is partitioned by the six orders of stepping from its all-even grid corner to its all-odd corner. These are the six tetrahedra obtained by ordering local coordinates measured from the even corner. Shared faces have the same diagonal, including across the periodic seam. The checker counts 64 vertices and 384 tetrahedra and tests every triangular facet for two neighbors.
3. A section vertex is a grid vertex at the requested height or the unique cut of a strictly crossing grid edge. The edge identity fixes that intersection exactly. Each quadrilateral section is split at a diagonal between disjoint supporting edges. All other nonempty sections are triangles, segments or points. Identical simplices on shared faces count once. The sign of each vertex height relative to t fixes all these incidence decisions. Consequently the **21 distinct grid heights and 22 complementary intervals** cover every real t. A witness in each interval suffices because its entire abstract complex stays fixed.
4. The two binary boundary ranks give the three ordinary Betti numbers over F₂. Separately the checker traverses the edge graph, verifies two triangles per surface edge, decomposes every vertex link into cycles and propagates integer face orientations across all shared edges. At each disconnected link, split the vertex by link component. Recheck closedness, circular links, component count and orientation before assigning genus.

### Executed ledger

The triangle counts belong to the listed witness only. The topological columns hold throughout its stratum. A dash means genus does not apply.

| Time stratum | Witness | Vertices, edges, triangles | b₀, b₁, b₂ | χ | Pinches | Genus after splitting |
|---|---:|---:|---:|---:|---:|---:|
| t < 0 | −1 | 0, 0, 0 | 0, 0, 0 | 0 | 0 | — |
| 0 | 0 | 1, 0, 0 | 1, 0, 0 | 1 | 0 | — |
| (0, 3) | 3/2 | 26, 72, 48 | 1, 0, 1 | 2 | 0 | 0 |
| 3 | 3 | 73, 216, 144 | 1, 1, 1 | 1 | 1 | 0 |
| (3, 4) | 7/2 | 84, 252, 168 | 1, 2, 1 | 0 | 0 | 1 |
| 4 | 4 | 87, 264, 176 | 1, 3, 1 | −1 | 1 | 1 |
| (4, 5) | 9/2 | 114, 348, 232 | 1, 4, 1 | −2 | 0 | 2 |
| 5 | 5 | 121, 372, 248 | 1, 5, 1 | −3 | 1 | 2 |
| (5, 7) | 6 | 68, 216, 144 | 1, 6, 1 | −4 | 0 | 3 |
| 7 | 7 | 121, 372, 248 | 1, 5, 1 | −3 | 1 | 2 |
| (7, 8) | 15/2 | 114, 348, 232 | 1, 4, 1 | −2 | 0 | 2 |
| 8 | 8 | 87, 264, 176 | 1, 3, 1 | −1 | 1 | 1 |
| (8, 9) | 17/2 | 84, 252, 168 | 1, 2, 1 | 0 | 0 | 1 |
| 9 | 9 | 73, 216, 144 | 1, 1, 1 | 1 | 1 | 0 |
| (9, 12) | 21/2 | 26, 72, 48 | 1, 0, 1 | 2 | 0 | 0 |
| 12 | 12 | 1, 0, 0 | 1, 0, 0 | 1 | 0 | — |
| t > 12 | 13 | 0, 0, 0 | 0, 0, 0 | 0 | 0 | — |

## Attacks that distinguish nearby models

**Reflect a seam.** Replace the product gluing at θ₁ = 2π by θ₂ ↦ −θ₂. This changes the history manifold. The clock descends unchanged and the joint readout law in the cut cylinder is the same, since only a measure-zero boundary is reglued. Both endpoints remain singletons.

For 3 < t < 4 set x = θ₁, u = 2 sin(θ₂/2), v = √5 sin(θ₃/2) in principal charts. The equation is u² + v² = t − 3 sin²(x/2), strictly between 0 and 4. Dividing by the positive circle radius gives a cylinder. The L1 ends are glued by the identity. The rival ends are glued by (u,v) ↦ (−u,v). A local orientation reverses around the base loop through a fixed point of that reflection. Its mapping torus is a Klein bottle, as in [Hatcher, Example 2.48](https://pi.math.cornell.edu/~hatcher/AT/AT.pdf#page=160). At t = 7/2 **both** checks gave 84 vertices, 252 edges, 168 triangles and Betti numbers (1,2,1) over F₂. Only the reflected seam failed the orientation test.

**Change the widths.** With (3,4,8) at t = 7 the two signs of θ₃ give two tori meeting only where θ₁ = θ₂ = π. The checker found (1,4,2) and two components after splitting. At t = 15/2 the tori separate, yielding (2,4,2). Equal widths (3,3,3) at t = 3 instead yield three pinches on one resolved sphere and (1,3,1).

**Change the wrap.** Traversing the first coordinate twice gives two spheres at t = 1 and one genus-five surface at t = 6. The measured triples were (2,0,2) and (1,10,1). Cutting the first seam entirely at t = 1 exposed 16 edges without paired triangles.

## Check boundary

LH-01, relayed topology assignment, 27 December 2026. Executed with CPython 3.14.7 on Windows. All 43 exact subdivision cases passed. A second grid of 1,296 tetrahedra passed at the 17 ledger witnesses. The first grid passed exact offsets of ±10⁻⁴⁰ at every gate. Controls changed the premises deliberately. The code uses integer signs and rational times, with no tolerance. This is an exposed AI check of the mathematical model, with no empirical, rendering or proof-assistant assurance. The external anchors were inspected as lecture notes and a textbook. [Hatcher’s corrections](https://pi.math.cornell.edu/~hatcher/AT/corrections.html) listed no match for Example 2.48 or the Klein bottle. No exhaustive notice search was performed.
