# Two more conjugate pairs

Jeromie Beasley · 13 December 2026 · Supplement to [the seven-seed check](Certificates.md)

The improved lower bounds are **14 for 8₁₆ and 18 for 8₁₇**, in the same two starting triangulations. [extra.py](extra.py) certifies all 32 regions using the previous interval routine and [two additional starting points](extra.json) plus their conjugates. Exactly one region per knot has all imaginary parts positive. In each case the sum of squared disk radii there beats all other listed regions by more than 1. Nothing establishes that the list is exhaustive.

| Knot | First two seeds, union | Seven seeds, union | After adding conjugates | Extended certificate |
|---|---:|---:|---:|---:|
| 8₁₆ | 11 | 12 | 12 | 14 |
| 8₁₇ | 14 | 15 | 16 | 18 |

## Disagreement and resolution

The Open Math comparison ran the same 3,000-start solver at additional seeds. For 8₁₆, seed 3 returned 13 candidates there and 12 here. Open Math supplied the unmatched ordered vector. It and its conjugate passed the interval check separately here. For 8₁₇, seed 2 returned 15 there and 16 here. Our local run added one candidate to the previous 16, and conjugating supplied one more. The two totals of 16 described different lists.

Local counts at seeds 1, 2 and 3 in that order were 11, 10, 12 for 8₁₆ and 14, 16, 12 for 8₁₇. The cause of the variation between machines remains unresolved. We keep the vectors because a particular Newton trajectory is unnecessary for replay. The lower bounds count distinct ordered tuples within each fixed presentation. They do not count distinct knot types or inequivalent representations.

## Why the remaining multiplicative equations follow

This is a written argument for review, separate from the interval checker. It uses the actual meridian of a one-cusped knot complement in the 3-sphere, a nondegenerate solution and the standard PSL(2,C) multiplicative equations.

1. Each edge exponent column sums to zero. The edge constants multiply to one. As no coordinate is 0 or 1, division recovers the last edge equation.
2. The edge equations give an equivariant development with distinct vertices on each lifted tetrahedron. There is just one orbit of ideal vertices because there is one cusp. A trivial representation would send them all to a single point by equivariance, a contradiction.
3. The meridian normally generates the knot group. Killing it by filling recovers the 3-sphere, so a representation killing the meridian would be trivial. Place a lift of the cusp at infinity. The meridian cusp equation makes the peripheral affine multiplier 1. Thus the meridian acts as z ↦ z + b with b ≠ 0.
4. The longitude acts as z ↦ az + c and commutes with this translation. Comparing compositions gives ab = b, so a = 1. This is precisely its multiplicative cusp equation. Inverting the multiplier convention leaves the conclusion unchanged.

The implication uses the knot and marking hypotheses. It does not establish any chosen logarithm branch, extend automatically to links with several cusps or prove physical storage of light.

- [Segerman and Tillmann](https://arxiv.org/abs/1107.1030), pseudo-developing maps, construction and Lemmas 8–9.
- [Garoufalidis, Goerner and Zickert](https://arxiv.org/abs/1207.6711), Theorem 3.1 and §13, especially Definition 13.1 and Remark 13.3 for peripheral multipliers.
- [SnapPy equation order](https://snappy.computop.org/manifold.html#snappy.Manifold.gluing_equations). [peripheral.py](peripheral.py) checks the edge identity on all 31 starting presentations and tests the markings by filling. The group simplification is a diagnostic. Normal generation follows from meridional filling and van Kampen.

## Replay

Use the [same dependencies](Certificates.md#replay-from-this-folder) and run from this directory with assertions enabled.

    python certify.py
    python extra.py
    python peripheral.py

The first command intentionally retains the earlier 12 and 16 check. The second recomputes the enlarged bounds. The third checks the input conventions. AI-assisted work for review. No Lean statements added.
