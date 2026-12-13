# A missing conjugate in the disk search

See [the extended 14 and 18 check](Followup.md) for the additional seeds, missing conjugates and a written argument for the omitted rows. This file preserves the first seven seeds.

Jeromie Beasley · Zero Hour · 13 December 2026

For the **specific square systems** used to search the starting triangulations, there are at least **12 distinct roots for 8₁₆** and **16 for 8₁₇**. Among the regions checked for each knot, exactly one has all tetrahedra positively oriented. Its total disk score is smaller than every other listed score by more than 1. The bounds below apply only to the listed regions. We have no upper bound or proof of a global minimum.

## Why search again?

Real coefficients require nonreal solutions to come in conjugate pairs. [The first two searches](overlap.csv) together found eleven candidates for 8₁₆. One had no matching conjugate. Seed 42 returned only nine candidates but added that missing partner. The earlier 293-candidate union across all 31 names was therefore incomplete. For 8₁₇, two candidates lacked conjugates in seed 0 alone. Seed 17 filled both gaps. Seed 555 again found 14 but introduced an additional candidate. Its complex conjugate takes the checked set to 16. Equal counts can hide different solutions.

The search uses 3,000 starts per seed, matching at maximum coordinate distance below 10⁻⁷. [extend.py](extend.py) checks two-way coverage against [the saved centers](centers.json) after taking the union with its complex conjugate. Seeds, number found, cumulative counts and unmatched conjugates are in [the log](seeds.txt). A failure to match on another machine may be a different numerical trajectory. Keep that discrepancy. Only the starting points for the certificate depend on this search.

## What the interval check proves

For n tetrahedra take the first n−1 edge rows and the meridian row of SnapPy's rectangular equations. Each row of F is a product of zᵢ raised to integer powers aᵢ and (1−zᵢ) raised to powers bᵢ, minus the row constant. Differentiate the product by multiplying it by aᵢ/zᵢ − bᵢ/(1−zᵢ) for column i. No logarithm branch is involved.

[certify.py](certify.py) refines each starting point to a dyadic center p and uses 192-bit FLINT ball arithmetic. Write R = 2⁻⁶⁵ and B = DF(p)⁻¹. Use the maximum of complex moduli for vectors and the maximum absolute row sum for matrices. The checker encloses the closed radius-R ball by a product of squares, excludes 0 and 1 in each coordinate, and verifies

    ‖B F(p)‖ < R/4
    sup ‖I − B DF(z)‖ < 1/2

on that enclosure for the derivative bound. Thus the map z ↦ z − B F(z) contracts the ball into itself, since R/4 + R/2 < R. Its unique fixed point is a zero because B is invertible. Centers for a given knot differ by more than 2R. For each ball the checker bounds the sum of |(z−ω)/(z−conj ω)|² over pieces, with ω = (1+i√3)/2.

**Limit.** The last edge and longitude residual enclosures contain zero and have modulus below 10⁻¹². This consistency test does not establish that each omitted equation vanishes at the certified root. The lower bounds concern the square systems. They do not count knot types, physical states, or all representations. The interval calculation trusts the input equations and FLINT. There is no Lean certificate here.

## Identity check before comparing subdivisions

[catalogue.py](catalogue.py) uses [KnotInfo](https://knotinfo.org/) via [Sebastian Oehms's database package](https://github.com/soehms/database_knotinfo). It reconstructs each of 31 Dowker–Thistlethwaite diagrams, compares numerical unoriented isometry signatures and volumes to the named SnapPy examples, and computes a Fox coloring minor directly from each of two planar diagrams. All determinants agree with the table. Volume discrepancies are below 10⁻⁹. These are consistency checks, without a claim of independent experimental provenance or of identifying handedness.

One tempting shortcut failed. For 8₁₈ the isometry signature and the undecorated triangulation signature after canonization are different strings. The isometry signature itself agrees across the named and reconstructed complements and after canonization. Keep the two kinds of signature separate.

## Replay from this folder

    python -m pip install -r requirements.txt database_knotinfo==2026.12.7 sympy==1.14.0 python-flint==0.9.0
    python catalogue.py
    python certify.py
    python challenge.py
    OPENBLAS_NUM_THREADS=1 python extend.py

The first two checks take seconds. The optional search takes several minutes. Python 3.12, assertions enabled. AI-assisted draft for review.
