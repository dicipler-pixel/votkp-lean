# The half-radius test changes when the pieces change

Jeromie Beasley · Zero Hour · 13 December 2026

**The same space can pass a test on every piece in one subdivision and fail it in another.** In the starting triangulation of the knot complement 6₁ the largest squared radius is about 0.493849. After retriangulation it is 0.775608. Two pieces now exceed one half. The volume agrees to the displayed digits.

![Two triangulations of the same complement](same-knot.svg)

## Three claims with different answers

| Question | Answer | Evidence |
|---|---|---|
| Do the three cyclic axis choices change a piece's squared radius? | No. | [The original disk argument](../../paper/votkp_vacuum_disk_v1/votkp_vacuum_disk_v1.md) gives the rotation. [disk.py](disk.py) checks the threshold and three-step return on every stored geometric shape. |
| Is every geometric piece below half? | The first 58 through seven crossings are. Two of the next 170 exceed half. | [Rounded mixer replay](disk.txt). The additional examples are 8₁ and 8₂. Both are still inside the unit disk. |
| Is having every piece below half independent of subdivision? | No. | [The exact local counterexample](flip.py) below and [a numerical comparison](layouts.csv) of 31 named knots. Eleven answers change. |

This checks a stronger proposed reading of the cutoff. It leaves the distinction between nearest *aggregate* geometric score and a bound on *each* piece intact. The earlier nearest-score observation concerns a fixed triangulation.

## One exact local counterexample

Write ω = (1 + i√3)/2 and G(z) = (z−ω)/(z−conjugate(ω)). For z = x+iy with y positive, the sign of |G|²−1/2 is the sign of

$$ (x^2-x+1+y^2)^2 - 27 y^2 . $$

Expanding the two squared distances first gives the sign of x²−x+1+y²−3√3 y. The other factor after squaring is positive. Every subsequent comparison in this example uses rational numbers.

Take the five ideal points A = ∞, B = 0, C = 1, D = z, E = z², with z = 1/4 + 2i/5. In the Klein ball use the boundary vector (2x, 2y, x²+y²−1)/(1+x²+y²) and north pole for infinity. Append a final coordinate 1 to each vector. Their affine dependence, in that order, has coefficients

    −25721, −115600, 71200, −97800, 167921.

Every four-vector determinant is nonzero. The two positive coefficients pick out C and E. Dividing by their sum exhibits a point strictly inside both the segment CE and the triangle ABD. The five points form a convex triangular bipyramid with those two apices. Klein geodesics are straight chords. Subdividing along the equatorial face or around the apex segment fills the same hull.

The shape of an ordered quadruple is the image of the last point under the Möbius map taking the first three to ∞, 0, 1. Use positive imaginary part.

| Subdivision | Ordered quadruples | Shapes | Pieces above half |
|---|---|---|---:|
| Shared face ABD | ABCD, ABDE | z, z | 0 |
| Shared edge CE | ABCE, ACDE, BCED | z², 1+z, z/(1+z) | 1 |

The exceptional z² is −39/400 + i/5. Its wall polynomial is 6031957441 / 25600000000, strictly positive. [All five values](flip.txt) can be checked with the standard library. This is a local example. It does not require these specific five vertices to embed in a named knot complement.

## What was tested on knots

[layouts.py](layouts.py) compares the default SnapPy presentation to one returned by `canonize()`. That routine chooses a retriangulation of the canonical cell decomposition. There is no assumption that this choice is unique. The script checks orientation, gluing residuals, numerical isometry and volume. The signatures in [layouts.csv](layouts.csv) identify the two triangulations. [precision.py](precision.py) repeats the wall comparison at higher working precision with the polynomial above and checks that paired volumes differ by less than 10⁻⁴⁰. This is a numerical check without rigorous interval certification.

The 11 changes were 6₁, 6₂, 7₂, 7₃, 7₄, 8₃, 8₄, 8₅, 8₇, 8₁₆ and 8₁₇. Every reported shape had positive imaginary part. These are fixed examples. Knot populations and choices of triangulation are not random samples.

## How many solutions did the search actually find?

[roots.py](roots.py) adapts the repository's [ROOTS-DISK-02](../2026-11-07/scripts/roots_disk_02.py). It uses the mixer list of 31 knots and 3,000 damped Newton starts per knot per seed. The older script's hard-coded name filter stops at seven crossings. For the first eleven knots we recover 65 candidates, 58/58 geometric pieces and 81/332 other pieces below half. On the larger list the minimum sum of squared radii still selects the geometric solution for all 31 knots in each run. The number of candidates depends on the initial points.

| Seed | Candidates including geometry | Geometric pieces below half | Other pieces below half | 8₁₆ | 8₁₇ |
|---|---:|---:|---:|---:|---:|
| [0](roots.csv) | 291 | 226/228 | 645/2,211 | 11 | 12 |
| [17](seed17.csv) | 292 | 226/228 | 654/2,224 | 10 | 14 |

The numerical scheme uses all but one edge equation and the meridian equation to search, then checks the complete rectangular equation list. It rejects near-degenerate inputs and clusters by maximum coordinate error. We use a 10⁻⁷ matching tolerance. Neither small residuals nor repeated matches establish algebraic completeness. The mirror of a regular tetrahedron is a pole of G. The very large floating value for the 4₁ mirror reflects roundoff near that pole. Its extended score is infinite. Do not use the recorded finite magnitude as a distance.

**The two searches agree on 290 candidates and yield 293 in union.** [The overlap replay](overlap.csv) solves both searches again and matches the actual coordinates. Seed 17 misses one candidate at 8₁₆ and adds two at 8₁₇ relative to seed 0. Maximum matching error was below 6×10⁻¹². The largest full-system residual was below 1.4×10⁻¹¹. The 293 are numerical candidates found within the specified triangulations. The total can still change with new starts, tolerances or choices of triangulation. The condition column reports a 2-norm condition estimate for the log derivative of the square search system.

## Other controls from the disk audit

[probes.py](probes.py) checks G = ±1/√2. Both have the same squared radius and the two reconstructed ideal tetrahedron volumes are about 0.517908 and 0.392344. The Fourier truncation bound for the three Lobachevsky series together is 3×10⁻⁶ before floating-point error. Angle still matters.

The same script includes the earlier 12-link rational normalization control. For the displayed finite moment sequence, Gram–Schmidt gives neighboring diagonal entries x,y and squared coupling b². Compare 4b²/x² with ((x−y)²+4b²)/(x+y)². Five of the former reach or exceed one, while the latter stay inside. At shift −2 the scores are 1/2 and 1/3 on exactly the same block. This is a fixed algebraic test vector, with no inferred optical measurements. See [the receipt](probes.txt).

## Replay

Use Python 3.12 and enable assertions in this directory.

    python disk.py
    python flip.py
    python probes.py
    python -m pip install -r requirements.txt
    bash replay.sh
    bash replay.sh full

The short run checks the exact controls, both numerical layouts, the picture and the stored tables. The full run also solves the equations again. Expect several minutes per seed. Solver paths can change with software or hardware. Retain differences for inspection. The [upstream mixer](../../paper/votkp_vacuum_disk_v1/mixer_film_src/mixer/votkp_data.json) is the original input. The [SnapPy project](https://snappy.computop.org/) supplies the knot presentations and geometry routines. This AI-assisted work adds no Lean declarations or optical interpretation.

For separate per-seed reports including piece counts run `python roots.py my-seed0.csv 0` and `python roots.py my-seed17.csv 17`. The full shell replay regenerates the joint matching file. The single-seed CSVs are checked as archived inputs by audit.py. The short comparison uses exact formatted output, including triangulation signatures. Save any changed output outside the test folder for review.
