[![LIMEN · A universe in eight events. The world at time six.](release/cover.jpg)](release/LIMEN.pdf)

**[Watch the film in 4K · MP4](https://github.com/KirtusJ/Ontology-Hackathon/raw/refs/heads/main/release/LIMEN.mp4)** &nbsp; · &nbsp; **[Read the illustrated paper · PDF](release/LIMEN.pdf)** &nbsp; · &nbsp; **[Get the simulator · Python](limen.py)**

Imagine that the surface of a bubble is all of space. Opposite ends meet. A tunnel opens, then another, then a third. The tunnels close in reverse order. At the last instant, one point remains.

LIMEN is a fictional mathematical universe. It has no separate matter or external physical clock. A three-dimensional torus holds all events. Each angle wraps independently. The entire world at time $t$ is the level

$$
X(t)=\{\theta\in(\mathbb R/2\pi\mathbb Z)^3:\ 3\sin^2(\theta_1/2)+4\sin^2(\theta_2/2)+5\sin^2(\theta_3/2)=t\}.
$$

Eight critical times are enough. The regular worlds on the seven intervals between them have **0, 1, 2, 3, 2, 1, 0** handles. At each interior critical instant, one point has a double cone as its local model. The two endpoint worlds consist of one point each. Outside $[0,12]$ the level is empty. **Page 7** gives all 17 cases, including the instants when ordinary surface genus is undefined.

## Follow one lifetime

The 84-second film has 2,520 frames and an original instrumental score. Start at **00:04** for birth. The first step advances the dimensionless clock by about $3.98\times10^{-14}$. Watch the six changes at **00:30, 00:34, 00:38, 00:46, 00:50, 00:54**. The final point arrives at **01:20**.

The camera lifts the world into a repeating angular chart. Patches several turns apart can show the same event. Light, magnification and contour lines guide the eye. The moving dots follow an optional transport law. The film works with sound off. Page 17 explains how the clock is mapped to screen time.

## Simulate every time

Download [limen.py](https://raw.githubusercontent.com/KirtusJ/Ontology-Hackathon/main/limen.py) or clone this repository. Use Python 3.11 or later. The following commands need only the standard library.

~~~sh
python limen.py
python limen.py at 7/2
python limen.py at 3
python limen.py sweep --json
~~~

Compare the second and third commands. At $7/2$ the level is a torus. At 3 the critical vertex has mask 7, so all eight signs coalesce there. Separating the two branches recovers a sphere.

The sweep solves whole intervals. A plane cuts a box. Every vertex of that cut moves affinely until the next event. The JSON records those moving coordinates, the eight-sheet gluing rule and a piecewise cubic clock distribution. Rational requests are evaluated exactly. Pass fractions or decimal strings to avoid floating-point approximations near a gate. Text input is limited to 4,096 characters and absolute decimal exponent 4,096.

For dense replay, install NumPy. The optional benchmark consumes all integer time labels, polygon coordinates and cumulative probability numerators. Topology is shared by rows in the same interval.

~~~sh
python -m pip install numpy
python limen.py bench --ticks 100000 --repeat 5
~~~

On the production laptop the median time was **105.52 ms for 1,200,001 readings** after a warm-up, including checksums. This measures one machine and excludes interpreter startup, rendering and file output. Larger grids are supported up to 250,000 steps per clock unit.

## What can a clock tell us?

Under the selected box measure, the complete clock distribution recovers all three positive integer widths, including multiplicities. It cannot decide how to join the seams. Reflecting a seam preserves the distribution and both endpoints. At $7/2$ one history then gives a Klein bottle and the other a torus. They even have the same binary Betti numbers. Transporting a local orientation around a loop distinguishes them.

Read the [topology challenge](review/topology.md) and [readout and transport challenge](review/observables.md). The [initial target](BASIS.md) and [grounding record](GROUNDING.md) preserve the questions asked before execution. The [release review](review/release.md) covers the five questions, the defects found and the limits of the checks. The thirteen physical correspondence gates in the Z29 source are a separate issue. They all remain open here. No empirical correspondence, claim of priority or independent human certification is offered.

## Reproduce and challenge the work

To check the downloaded media, cover and simulator against [the manifest](release/SHA256SUMS), run `python check_release.py --hashes` from a clone. This check uses only the standard library.

The production environment used CPython 3.14.7 on Windows x64. In a fresh virtual environment install the [pinned dependencies](requirements.txt). Use a computer with OpenGL 3.3 for the shader check and four-sample framebuffers for rendering. The mathematical tests and file checks can run without graphics.

~~~sh
python -m pip install -r requirements.txt
python -m unittest -v
python check_topology.py
python check_dense.py
python check_observables.py --compare --film
python check_frames.py
python check_projection.py
python check_release.py
~~~

The dense check compares all 3,000,001 readings at the maximum grid size against an independent strip-area integral. The last command decodes both streams in the published MP4, checks all frame times, and extracts the 17 rows from the actual PDF. To check just the paper, use `python check_release.py --paper-only`. To rebuild, choose unused output names and begin with an empty build directory.

~~~sh
python plates.py
python book.py build/paper.pdf
python cover.py
python film.py build/preview.mp4 --width 960 --steps 36 --stride 3
python film.py build/silent.mp4
~~~

The last command renders the full 3840 × 2160 film at 30 fps. It uses a four-sample framebuffer, 84 subdivisions per fan edge and H.264 encoding. The published screening copy has the same dimensions and timing with a lower bitrate. Use `python film.py build/scored.mp4 --mux build/silent.mp4 score.wav` with a supplied score to reproduce the mix envelope. The Sound-generated score is included in the released films. Its private generation files are excluded. Fonts and their licenses are in [fonts](fonts/).

Built with OpenAI Codex for the Ontology Hackathon, 27 December 2026. The user commissioned the model and adversarial review. Three exposed AI reviewers participated in the checks. Lattice tracked versions, impact and decisions. The film, paper and simulation stand on their own.
