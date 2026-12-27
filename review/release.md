# LIMEN · Findings and release evidence

**LH-01 · 27 December 2026 · L1**

The [paper](../release/LIMEN.pdf), [film](../release/LIMEN.mp4) and [headless simulator](../limen.py) answer three different parts of one question. Can we specify the entire history of a world, show both ends, and know exactly where its topology changes? **Yes for this world.** A readout of its clock can nevertheless hide how space is joined.

## Decision by claim

The definitions are choices. The mathematical findings concern the consequences of those choices. The finite checks concern the identified implementations. The paper gives ordinary mathematical arguments without a proof assistant. This is a review under the stated method basis, without a cross-edition compliance claim.

| Opening question in [BASIS.md](../BASIS.md) | Finding | Decisive evidence and boundary |
|---|---|---|
| 1 · Is the list exhaustive? | SUPPORTED_IN_SCOPE | Pages 3–8. A compact torus, the gradient, the exact local quadratic form, all sign identifications and an explicit quotient establish the eight critical instants and seven regular intervals. The two exterior intervals complete the partition. A disconnected normalization would defeat the pinch account. [A second construction](topology.md) checks the links and the components after separation. |
| 2 · Does a finite representation cover every time? | SUPPORTED_IN_SCOPE | Page 16. The bounds of every active box edge are constant and its free coordinate has slope one. Re-intersection at each event handles the only possible changes. The representation describes real intervals symbolically. The CLI evaluates particular times rationally within its input limits. |
| 3 · Does a moving mark advance the clock? | SUPPORTED_IN_SCOPE | Page 11 and [the orbit calculation](observables.md). The derivative is positive along every nonconstant orbit. The inverse clock is defined only on that orbit’s open range. |
| 3 · Can a mark leave the initial equilibrium in finite path time? | REFUTED_IN_SCOPE | The sine field has unique solutions and the constant solution already passes through that point. A trajectory tending to it at negative infinity does not provide a finite departure. The level law supplies the history. |
| 4 · Can the widths be recovered? | SUPPORTED_IN_SCOPE | Pages 12–13. For exactly three independent box uniforms of positive integer widths, with calibrated model scale and the exact cumulative distribution function (CDF), divide out the least-degree factors of the jump polynomial. A single jump can vanish by cancellation. There is no claim about noisy data. |
| 4 · Does that distribution determine topology across seam choices? | NOT_IDENTIFIED_IN_SCOPE | Pages 14–15. A reflected seam preserves both singleton endpoints and the complete clock distribution. It reverses orientation around a loop. A doubled wrap also changes genus at time six. These are distinct histories with the same observation. |
| 5 · Do the outputs realize the stated example? | SUPPORTED_IN_SCOPE | The published sweep, release table and frame schedule agree. The moving image is a finite approximation in a repeating chart. Neither a pixel count nor a benchmark establishes the continuum result. |

The diameter argument on page 10 was added during review. For $0<r<3$ the whole early surface lies in a single ambient chart. The signed coordinates send it bijectively to a sphere of radius $\sqrt r$. Every connecting path pulls back. Antipodes in this sphere give a lower bound and shortest great-circle arcs an upper bound. Translation transfers these to the final surface. This is an intrinsic distance claim. The bounds give no sharp constant at the first saddle.

## From commission to judgment

The user directly requested adversarial review and publication to the named repository. The user owns the project decision. The coordinating OpenAI Codex agent relayed the assignment to three AI workers for the simulator, topology and observations. The coordinator also built the film and paper, inspected the submitted arguments and reran the checks. Participants saw the proposed answer and shared a model family. Authorship and evaluation overlapped. The desire to finish an attractive example could bias selection. Adverse controls and separate constructions reduce some shared implementation risk. No human review, enforced blindness, formal certification or claim about the efficacy of ACR follows.

| Gate | Work and evidence |
|---|---|
| G1 · Grounding | [Opening commission](https://github.com/KirtusJ/Ontology-Hackathon/tree/17b0498bb30ae5fba17e5842bb9b93312de9328e), [method and sources](../GROUNDING.md), [candidate](https://github.com/KirtusJ/Ontology-Hackathon/tree/e9589f0378e510861cf1f97b26df76b7ab4286df). The first ten minutes were for sources, instrument choice and setup. The construction and review window ran from 16:30 to 17:20 UTC. |
| G2 · Faithful case | Supply all events at a fixed reading in one chosen history. Separate a world from the accumulated past, optional marks, and probability measure. Keep both endpoint instants. |
| G3 · Challenge map | Before building, target an omitted time, a lost sign at a corner, a disconnected level, an ambiguous readout, a stalled trajectory and a numerically lost final surface. Record the candidate and attacks in Lattice baselines 01–02. |
| G4 · Construction | [Topology](topology.md), [simulation and rival histories](observables.md), the film and the first paper proof. Change the wiring, width order and winding. Lattice 03–05 track evidence, impact and integration. |
| G5 · Checking | Preserve the failed exactness probes and rerun the fixes. Check the typeset table and exported streams. Lattice 06–09 include the later diameter test, full-grid validation, source obligations and reconciliation. |
| G6 · Release | Verify the portable files against the actual assignment. Bind the delivery to content digests and retrieved repository objects. Keep private workbench data, intermediate renders and audio generation files outside this repository. |

This is theoretical construction and software verification. No observed universe, experimental subject, measured population or estimated sampling distribution is involved. There are no random trials. The rendering marks are a deterministic spiral sample. Reliability estimates for a population of machines cannot be inferred from this laptop. See [the method record](../GROUNDING.md) for the paired Core, Mathematics and Science editions, the separate public Core, access limits and literature.

### Continuous coverage and the external program

The mathematical event partition on page 7 and the six review gates above have different meanings. Page 18 separately maps all thirteen [Z29 obligations](https://github.com/KirtusJ/From-Prephysical-Hypotheses-to-Physical-Models/blob/c4a3b314c081640463c177d93b62db3d65b98f4a/edition/PROGRAM/registers/ONTOLOGY_GATE_MAP.json). All remain open. P3 and P10 retain their restricted status, P4 its sharpening, P5 and P6 conditional derivations, P7 a conditional construction and P9 a conditional instance. The fifteen prerequisite relations, with arrows pointing toward the dependent question, are

~~~text
P0 → P1 → P2 → P3 → P4 → P5 → P6 → P7 → P8 → P11 → P12
          P2 → P5                 P7 → P9 → P10 → P11
               P3 → P10
~~~

A mathematical counterexample inside a chosen class cannot by itself select that class as physical.


## Reproduction record

The [checked source tree](https://github.com/KirtusJ/Ontology-Hackathon/tree/dc5b99c92a39c417779f7ad7edb9ae04752a7375) contains the executable checks and both remote artifacts. Use the commands in the [guide](../README.md). Local execution used one Windows x64 laptop with an Intel Core i5-10210U and Intel UHD Graphics driver 31.0.101.2140. Unless otherwise indicated the checks used CPython 3.14.7, NumPy 2.5.5, OpenGL 3.3 and the [pinned packages](../requirements.txt) as needed. With third-party imports disabled, the JSON sweep also matched byte for byte on CPython 3.15.3. Rebuilding on another driver or encoder can change output bytes.

### Defects and contrary cases

* At time 3, gluing only the two incident sides gives two vertices at the corner. The fiber there contains one. Retain all three sign identifications. Cutting the first seam leaves 16 unpaired edges at time 1. Reflecting it preserves the cell counts but defeats the orientation test at 7/2.
* The earlier Python API could return a **negative probability** when a Fraction retained fixed-width NumPy fields. For the fraction 11999999/1000000, the correct result is $1-1/(360\times10^{18})$. The earlier text exporter also failed on the cubed denominator for the clock string `1e-1433`. [Repair and regression tests](https://github.com/KirtusJ/Ontology-Hackathon/commit/d9fb5cbabb9bc59109418cd42775d3efd5c1ea75) promote the fields to Python integers, bound clock text and handle long exact output. No change to the model or film inputs was needed. An interpreter with stricter custom input limits can reject a long request.
* The early paper conflated a narrowing neck with one opening after contact. Page 8 now follows the sign of the exact quadratic form. The first full PDF used absolute filenames to generate internal object names. A second checkout exposed a byte mismatch. Content-based names fixed it. Comparing both versions verified identical text, links, outlines and page renderings at 1440 × 1800 pixels.
* For widths 3,4,8 and $7<t<8$ the world consists of two separate tori. For 3,3,3 there are simultaneous singularities. For 1,2,3 a jump in the readout cancels. These are limits on generalization beyond L1.

### Tests of computation

The ten unit tests include rational offsets down to $10^{-100}$ and the two repaired failures. Additional CLI probes on Python 3.14 and 3.15 checked 4,096-character inputs immediately beside the gates, including both sides of each interior critical time. Both runtimes rejected invalid or over-budget examples without a traceback. The independent topology checker covers 21 distinct subdivision heights and 22 complementary intervals, then all 17 witnesses on a finer grid. The readout checker recovered 816 unordered positive integer triples with widths at most 16 and compared 63,240 rational probabilities. See the two linked reviews for the precise constructions.

[The full-grid checker](../check_dense.py) was added after benchmarking. It tests time order, extreme points, gluing masks and projected area for every polygon. In coordinates scaled by $d$ the projection is the strip $k-5d\le x+y\le k$ in a $3d$ by $4d$ rectangle. Its area is quadratic between successive integer ticks. With the denominator $360d^3$, the increase of the CDF numerator is exactly the sum of the left, middle and right areas with weights 1, 4 and 1. This follows by integrating the section along the clock, with unit Jacobian. It avoids the solver’s cubic formula. The largest grid covers 3,000,001 rows, 11,999,996 vertices and 195 blocks. The timed grid covers 1,200,001 rows, 4,799,996 vertices and 87 blocks. Both passed. An initial probe detected altered time, vertex and probability fields. A reviewer changed a genus label to 99, which the geometry test alone could not detect. The final version also checks each block’s interval and topology fields against the proved ledger. It detected all four mutations and passed both complete grids again. The independent basis for the ledger remains the separate reconstruction.

### Measured headless speed

One full warm-up per series, then single-process elapsed nanoseconds from the performance counter. Every pass includes the event sweep, 16,384-row blocks and three CRC32 reductions. They mark replay consistency without establishing correctness. Startup, file I/O, drawing and separate checking are excluded. No machine isolation or clock calibration was performed.

| Ticks per unit | Revision | Individual wall times in ns | Median, ms |
|---:|---|---|---:|
| 100,000 | Earlier, worker | 139067200, 104069600, 106832600, 103989000, 104312000 | 104.312 |
| 100,000 | Earlier, worker | 210668800, 217385700, 190673800, 242860900, 163123200 | 210.6688 |
| 100,000 | Earlier, coordinator | 114754500, 120477200, 149544900, 121734700, 118386200 | 120.4772 |
| 100,000 | Repaired, page 16 | 106318500, 103368200, 113095100, 104500900, 105520000 | 105.52 |
| 250,000 | Repaired, maximum | 261997400, 255784700, 256080600 | 256.0806 |

The solver in edd48f9 preceded the API repair in d9fb5cb. The dense algorithm was unchanged. Time, polygon and numerator checksums were 9a57a7f5 / f084c357 / a057e977 for every 100,000 series. The maximum grid gave c1d02919 / afeaa0dd / c1ae9b01. The timing range does not demonstrate a speed improvement due to the repair.

### What was checked on the screen

* [Clock and section](../check_frames.py) · 2,520 CPU inputs. The largest clock and section residuals, divided by distance to the nearer endpoint for positive distances, were both below $6.42\times10^{-16}$. The packed anchor residual was below $5.84\times10^{-8}$ and the copy-offset error below $2.39\times10^{-7}$ radians. The [path checks](observables.md) include 420 separately bracketed positions.
* [GPU geometry](../check_projection.py) · The production vertex shader was evaluated by transform feedback on one sign sheet for each distinct positive endpoint distance. Local clock symmetry removes the need to count identical copies. The 84-step calculation covered 1,140 distances, 15,131,700 vertex evaluations and 29,211,840 triangles. Largest observed relative errors were $5.491\times10^{-7}$ at vertices and $1.596\times10^{-4}$ at centroids, rounded up. An intentionally collapsed test triangle at nonzero time gave relative error one.
* For a triangle in local angular coordinates write $s_i$ for its span in coordinate $i$, $r>0$ for the target distance and $e$ for the maximum relative vertex error. Taylor expansion around any barycentric mean cancels the linear terms. Each second derivative has magnitude at most $w_i/2$ and each weighted coordinate variance is at most $s_i^2/4$. The relative error throughout the triangle is at most $e+\sum_i w_i s_i^2/(16r)$. The script uses separate maxima per distance. Its largest numerical estimate was 0.000375165 rounded up. This uses binary64 evaluation, with no certified rounding enclosure. It concerns angular positions before camera projection. Lighting, line thickness, clipping and encoded pixels are outside the inequality.

* As a later sensitivity check, repeat the shader test with stride 17 and 42, 84 or 168 subdivisions. At the same 76 distances the maximum relative centroid errors were approximately 0.000638, 0.000160 and 0.0000400. The decline is consistent with quadratic interpolation error on this sequence. Finite tests alone cannot establish an asymptotic rate.

### Media and file checks

The initial silent render took 633.11 seconds. The film shows the first and last instants at screen seconds 4 and 80. Frames 900, 1020, 1140, 1380, 1500 and 1620 land on the intervening singular times. The coordinator inspected a sequence of frames including all eight event instants from the completed master, checked the least-similar frame of the distribution encode at native scale, and auditioned the whole master audio in contiguous downmixed windows. The original instrumental track was generated with Sound. It is an artistic addition with no role in the mathematics.

Both scored files decoded without error. All 2,520 input presentation times and durations in each file matched the 30 fps grid. Both have 48 kHz stereo AAC audio. The compressed audio stream matched across the two files. FFmpeg volumedetect measured a sample peak of −9.4 dBFS and a mean of −24.3 dBFS. Comparing the decoded 3840 × 2160 screening copy with the master across all frames gave FFmpeg SSIM 0.996593 overall and a minimum 0.988389 at zero-based frame 1259. This measures compression differences and cannot validate the equations.

The master supplied locally is 188,273,784 bytes, SHA-256 **f8383f964f483734e06d4854cb7db571e5a97a6ab70e4d4d7bcc05b79caeaa57**. The Git copy uses 91,060,191 bytes. The local paper and simulator are identical to their Git copies. The [file manifest](../release/SHA256SUMS) includes all three Git deliverables and the cover. The standard-library checker matched the four files and rejected a separate copy with one byte added. A hash comparison alone cannot establish authorship or mathematical truth.

A fresh clone supplied the source and files used for replay. All 26 PNG plates matched across checkout locations. A second silent render took 700.98 seconds and matched all 185,523,969 bytes. Running the mixer again with the same locally retained score also reproduced the full master byte for byte. These are same-machine comparisons. The public source rebuilds the visuals. A new soundtrack generation is outside that comparison. The rebuilt paper matched byte for byte using the final dependency list. The published PDF has 20 pages and 20 bookmarks. Every page was inspected in rendered form. The file checker verified 45 internal link destinations, nine distinct HTTPS targets by syntax and count, and all 17 rows of the extracted gate table. An intentionally changed genus in a separate proof copy caused the table check to fail. Remote link availability can change. Eight target URLs answered the local HTTP check. Reference 8 redirected to a journal page that returned HTTP 403. The same equal-weight cosine example is available in [the authors’ open preprint, Figure 13 on PDF page 16](https://arxiv.org/pdf/2306.11257#page=16). No public access to the private Lattice database, specialist packet or audio continuation data is required to inspect the mathematical arguments.

The direct publication permission is for this hackathon repository and delivery to the user. No further release, unattended monitoring or real-world use is implied. Material changes to the clock, gluing or measure require new findings for the dependent results. A camera or codec change requires renewed visual and file checks. Preserve this version and identify any superseding correction at the point of distribution.
