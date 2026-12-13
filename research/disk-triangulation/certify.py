"""Validate isolated roots of the square edge + meridian system by contraction."""

import json
import sys
from math import prod
from pathlib import Path

import snappy
from flint import acb, acb_mat, arb, ctx

ctx.prec = 192
radius = arb(2) ** -65


def evaluate(z, eq):
    values = []
    rows = []
    for a, b, c in eq:
        f = prod(t**i * (1 - t) ** j for t, i, j in zip(z, a, b, strict=True))
        values.append([f - c])
        rows.append(
            [f * (i / t - j / (1 - t)) for t, i, j in zip(z, a, b, strict=True)]
        )
    return acb_mat(values), acb_mat(rows)


def certify(point, equations):
    n = len(point)
    assert len(equations) == n + 2
    eq = equations[: n - 1] + [equations[n]]
    p = [acb(float(x), float(y)) for x, y in point]
    for _ in range(3):
        v, j = evaluate(p, eq)
        h = j.inv() * v
        p = [(t - h[i, 0]).mid() for i, t in enumerate(p)]
    assert all(
        abs(t - acb(float(x), float(y))) < 1e-8
        for t, (x, y) in zip(p, point, strict=True)
    )
    v, j = evaluate(p, eq)
    inverse = j.inv()
    correction = inverse * v
    assert all(abs(correction[i, 0]) < radius / 4 for i in range(n))
    pad = acb(arb(0, radius), arb(0, radius))
    box = [t + pad for t in p]
    assert all(not t.contains(0) and not t.contains(1) for t in box)
    _, jac = evaluate(box, eq)
    d = inverse * jac
    assert all(
        sum(abs(int(i == j) - d[i, j]) for j in range(n)) < arb(1) / 2 for i in range(n)
    )
    # The omitted equations are diagnostic. Inclusion of zero is insufficient for a proof.
    for i in (n - 1, n + 1):
        w, _ = evaluate(box, [equations[i]])
        assert w[0, 0].contains(0) and abs(w[0, 0]) < arb("1e-12")
    omega = acb(arb(1) / 2, arb(3).sqrt() / 2)
    score = sum(abs((t - omega) / (t - omega.conjugate())) ** 2 for t in box)
    positive = all(t.imag > 0 for t in box)
    if not positive:
        assert any(t.imag < 0 for t in box)
    return p, positive, score


def main():
    data = json.loads(Path("centers.json").read_text())
    assert {k: len(v) for k, v in data.items()} == {"8_16": 12, "8_17": 16}
    for name, points in data.items():
        m = snappy.Manifold(name)
        equations = m.gluing_equations("rect")
        roots = []
        scores = []
        for point in points:
            p, positive, score = certify(point, equations)
            scores.append((positive, score))
            assert all(
                any(abs(a - b) > 2 * radius for a, b in zip(p, q, strict=True))
                for q in roots
            )
            roots.append(p)
        [best] = [s for positive, s in scores if positive]
        assert all(s > best + 1 for positive, s in scores if not positive)
        print(
            name,
            len(roots),
            "disjoint contraction balls, positive solution beats all other listed scores by > 1",
        )


if __name__ == "__main__":
    if not __debug__:
        sys.exit("enable assertions")
    main()
