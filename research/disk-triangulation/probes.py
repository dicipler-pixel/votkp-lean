"""Secondary checks of lost angular information and normalization dependence."""

import cmath
import math
from fractions import Fraction as F


def volumes():
    # Sum of Lobachevsky functions, truncation bounded by 3/(2N) before roundoff.
    nmax = 500_000
    w = complex(0.5, math.sqrt(3) / 2)
    for sign in (1, -1):
        g = sign / math.sqrt(2)
        z = (w - w.conjugate() * g) / (1 - g)
        a = cmath.phase(z)
        b = cmath.phase(1 / (1 - z))
        c = math.pi - a - b
        assert min(a, b, c) > 0
        assert abs(abs((z - w) / (z - w.conjugate())) ** 2 - 0.5) < 1e-12
        v = sum(
            math.fsum(math.sin(2 * j * t) / (2 * j * j) for j in range(1, nmax + 1))
            for t in (a, b, c)
        )
        print(
            "radial sign",
            sign,
            "volume",
            round(v, 9),
            "series tail bound",
            3 / (2 * nmax),
        )


def normalization():
    # Fixed rational test vector, no positivity extension beyond the printed finite blocks.
    S = {
        2: F(4, 3),
        1: F(2, 3),
        0: F(1),
        -1: F(2),
        -2: F(9, 2),
        -3: F(43, 4),
        -4: F(319, 12),
        -5: F(9673, 144),
        -6: F(297541, 1728),
    }
    invalid = 0
    for base in range(-6, 0):

        def inner(p, q):
            return sum(
                a * b * S[base + i + j]
                for i, a in enumerate(p)
                for j, b in enumerate(q)
            )

        polynomials, norm, diagonal = [], [], []
        for k in range((3 - base) // 2):
            p = [F(0)] * k + [F(1)]
            for u, h in zip(polynomials, norm):
                c = inner(p, u) / h
                for j, a in enumerate(u):
                    p[j] -= c * a
            h = inner(p, p)
            assert h > 0
            polynomials.append(p)
            norm.append(h)
            diagonal.append(inner([0] + p, p) / h)
        for i, (x, y) in enumerate(zip(diagonal, diagonal[1:])):
            b2 = norm[i + 1] / norm[i]
            assert x > 0 and y > 0 and x * y > b2
            band = 4 * b2 / (x * x)
            block = ((x - y) ** 2 + 4 * b2) / (x + y) ** 2
            assert 0 <= block < 1
            invalid += band >= 1
            print("shift", base, "index", i, "band", band, "block", block)
            if base == -2:
                assert (band, block) == (F(1, 2), F(1, 3))
    assert invalid == 5
    print("band at or above one", invalid)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    volumes()
    normalization()
