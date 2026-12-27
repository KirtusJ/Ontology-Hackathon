# The clock remembers widths and forgets winding

LH-01 · L1 · [Questions 3 and 4](../BASIS.md) · 27 December 2026

The mark law raises the clock on every moving path. It cannot launch the world from rest. An exact clock distribution identifies the widths in the stipulated box family. Two different connected middle surfaces yield that same distribution once winding is free.

## What moves

Use $s$ for the auxiliary parameter. In each coordinate, $\theta=\pi$ stays fixed. Everywhere else put $r=\tan(\theta/2)$. From $\dot\theta=\sin\theta$ one gets $\dot r=r$, hence $r(s)=r(0)e^s$. The sign selects an angular branch and never changes in finite $s$. A nonzero finite $r$ tends to zero backwards and to the point $\pi$ forwards, taking infinite parameter time each way. The fixed values $0,\pi$ have unique stationary solutions, since the lift of sine to the line is Lipschitz.

Let $A$ index the moving coordinates and $B$ the fixed $\pi$ coordinates. Write $w(S)=\sum_{i\in S}w_i$. With $q_i=\sin^2(\theta_i/2)$,

$$
\frac{dT}{ds}=\frac12\sum_i w_i\sin^2\theta_i
=2\sum_i w_i q_i(1-q_i).
$$

For $A\ne\varnothing$ this is positive at every finite $s$. Thus $T$ is invertible **along that orbit** onto $(w(B),w(B\cup A))$. The derivative tends to zero at both limits. A stationary mark has no inverse clock.

At $T=3$, the angular point $(\pi,0,0)$ stalls. The mark with half-angle tangents $(0,1,1/2)$ has the same clock reading and a positive clock rate of $18/5$. A path along the first axis tends to the saddle. Paths changing only angle two or three can have that saddle as their backward limit. Joining these limits in clock time requires an extra choice. No such join is a finite-$s$ solution through the saddle. The first world is a stationary point too. The stipulated level sets supply the history.

## What the exact readout identifies

Take exactly three independent uniforms on $[0,w_i]$, with positive integral widths and a known time scale. Their sum has a convolution density as in [Bradley and Gupta, pp. 4–5](https://arxiv.org/pdf/math/0411298#page=4). For this case, the positive simplex below $t$ has volume $(t_+)^3/6$, where $u_+=\max(u,0)$. Translating the coordinates above their upper bounds and applying inclusion and exclusion gives

$$
C(t)=\frac{\sum_{S\subseteq\{1,2,3\}}(-1)^{|S|}(t-w(S))_+^3}
{6w_1 w_2 w_3}.
$$

At integer $j$ take the right limit of $C'''$ minus the left limit, denoted $J_j$. Then $J_0=1/(w_1w_2w_3)$ and

$$
\sum_{j\ge0}(J_j/J_0)z^j=\prod_{i=1}^3(1-z^{w_i}).
$$

The least positive exponent with nonzero coefficient is the minimum width. Its coefficient is minus the multiplicity of that width, since two widths sum to strictly more than the minimum. Divide out one such factor and repeat. This determines the unordered triple, including ties. The argument assumes the exact law. It gives no robustness guarantee for noisy data.

For L1 the coefficients at $0,3,4,5,7,8,9,12$ are $+1,-1,-1,-1,+1,+1,+1,-1$. Widths $(1,2,3)$ expose a trap. The singleton of width 3 and the pair of widths 1 and 2 have opposite signs. Their jumps cancel exactly even though both critical points exist.

The chosen law has $\mathrm{Var}(T)=50/12$. Independent uniform angles give $50/8$, because each squared half-sine has variance $1/8$ under that choice. The box law also changes under mark transport. Initially $\mathbb E[\dot T]=2\sum_i w_i(1/2-1/3)=4$. The clock rate is bounded, so this is the initial derivative of the mean.

## An observational tie with different topology

For winding $k=1,2$ let $p_k(\phi)=(k\phi_1,\phi_2,\phi_3)$ modulo $2\pi$ and $T_k=T\circ p_k$. To draw a mark, sample the base law $\mu$ and choose one of its $k$ lifts uniformly. Equivalently, the density on the cover is $p_k^*\mu/k$. Mapping the lift down recovers the original sample, so $C_k(t)=C(t)$ for every real $t$. This changes the one-fold clock convention. Both history manifolds are three-tori.

Each endpoint has $k$ points, which distinguishes the two worlds immediately. There is also a discriminator far from any singular time.

* At $t=6$ the plane cuts all six box faces. The $8k$ angular sectors each supply a hexagon. Two sectors share an open edge and four share a vertex. Thus $\chi=12k-24k+8k=-4k$.
* The base surface is connected since all sign flips occur. A loop winding the first angle once with $q_2=q_3=(6-3q_1)/9$ stays on this level, using a continuous positive branch for both remaining angles. Those coordinates stay in $[1/3,2/3]$ in $q$. The lifted loop interchanges the two sheets when $k=2$. Lifting paths from the loop to each base point therefore reaches both lifts, proving connectivity.
* Each level here is a compact boundaryless regular surface oriented by its nonzero normal in the oriented torus. By [Lurie, Lecture 33, Theorem 1](https://www.math.ias.edu/~lurie/937notes/937Lecture33.pdf), $\chi=2-2g$. The two genera are **3 and 5**. Clock readings alone fail to identify the genus even with a connected middle world.

## Executed checks

Run the following from the repository root.

~~~sh
python check_observables.py --compare
~~~

The assigned AI reviewer ran this on CPython 3.14.7 with exact integers and rational arithmetic. This exposed review shares the parent model family. The proof covers the continuum. The tests exercise finite instances.

| Test | Coverage and result |
|---|---|
| Signed half-angle grid | Eight choices per axis, including the two fixed points. All 512 marks passed forward and backward steps at scales 7 and 1/7. Eight were stationary, 504 moving. |
| Exact inverse | All 816 triples $1\le a\le b\le c\le16$ recovered. The cancellation at 3 was observed and deleting L1's last jump caused rejection. |
| CDF comparison | All 63,240 grid values agreed with the simulator. The grid includes every third of a time unit from zero through the upper endpoint for each triple. |
| Angular sector adjacency | Connected at 6 with Euler characteristics −4 and −8. At 1 and 11, the base has one component and the double cover has two. |

The comparison partitions the box into unit cubes. For three unit uniforms, integrate the triangular density of the first two over $[x-1,x]$ to get the sum density. Integrating once more gives the unit CDF. At $x=j/3$ for $j=0,\ldots,9$, its values times 162 are $0,1,8,27,61,101,135,154,161,162$. Translate this table by each cube's lower-corner sum and average. The CDF on each unit interval is cubic, so 27 times the third forward difference at spacing $1/3$ recovers its third derivative there. The simulator enters only in the optional comparison.

## The film's change of coordinates

The film tracks marks with all three initial half-angle tangents $a_i$ nonzero and finite. They asymptotically span the entire lifetime. They sample no stationary mark. Add the NumPy test with

~~~sh
python check_observables.py --compare --film
~~~

For $t>6$ the renderer stores local phases $\delta_i=\theta_i-\pi$ modulo $2\pi$. Then $\tan(\delta_i/2)=-e^{-s}/a_i$. The local clock reads $12-t$. Time reversal combined with the antipodal translation sends the orbit seed to $-1/a$ componentwise. At $t=6$ **omitting the translation still passes a clock test**. In that adverse control every angle missed its true position by more than 3 radians.

The position test also uses a separate exact reference. For each supplied binary64 seed and clock distance interpreted as exact dyadic rationals, solve for $z=e^{2s}$ in the original chart. Write $u=z/(1+z)$ and bisect $[0,1]$ 160 times. For $u=n/d$ and $a_i^2=p_i/b_i$ use

$$
q_i=\frac{n p_i}{n p_i+(d-n)b_i}.
$$

Every denominator is positive. The sum of weighted coordinates rises strictly from 0 to 12, so integer comparisons enclose its unique root. All 420 resulting brackets for $z$ had relative width below $2^{-60}$. The final square root, arctangent and comparisons use binary64. The figures below are observed maxima, without a guarantee on rounding, unsampled frames or projected pixels.

| Tested quantity | Maximum | Rejection threshold |
|---|---:|---:|
| Wrapped position difference against reference, radians | 2.382e−10 | 1e−8 |
| Prescribed orbit and reversed orbit difference, radians | 4.167e−11 | 1e−8 |
| Midpoint chart mismatch after translation, radians | 3.598e−10 | 1e−8 |
| Relative clock error measured from nearer endpoint | 5.243e−10 | 1e−8 |
| Absolute clock residual before packing | 1.034e−9 | 1e−8 |
| Absolute clock residual after decoding camera-relative float32 positions | 1.145e−6 | 1e−5 |

The test used NumPy 2.5.5. It sampled all 6,144 marks at 21 frames, including 121 and 2399 where the clock distance to the nearest endpoint was about $3.98\times10^{-14}$. It checked the phase sign and clock for each mark, 265,153 packed copies, and 20 reference positions per frame. The separate prescribed-orbit check used two rational seeds at nine powers of two each, in both time directions. Sample selection and thresholds are in [the script](../check_observables.py).
