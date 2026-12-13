"""Five ideal vertices, one unchanged convex hull, two classifications. Exact rational check."""

from fractions import Fraction as Q
from itertools import combinations
from disk import above


def sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def div(a, b):
    x, y = a
    u, v = b
    return (x * u + y * v) / (u * u + v * v), (y * u - x * v) / (u * u + v * v)


def cross(a, b, c, d):
    # Image of d under the Mobius map taking (a,b,c) to (infinity,0,1).
    if a is None:
        return div(sub(d, b), sub(c, b))
    return div(div(sub(d, b), sub(d, a)), div(sub(c, b), sub(c, a)))


def klein(p):
    if p is None:
        return (Q(0), Q(0), Q(1), Q(1))
    x, y = p
    r = x * x + y * y
    return (2 * x / (1 + r), 2 * y / (1 + r), (r - 1) / (r + 1), Q(1))


def det(rows):
    if len(rows) == 1:
        return rows[0][0]
    return sum(
        (-1) ** i * rows[0][i] * det([r[:i] + r[i + 1 :] for r in rows[1:]])
        for i in range(len(rows))
    )


def main():
    a = None
    b = (Q(0), Q(0))
    c = (Q(1), Q(0))
    d = (Q(1, 4), Q(2, 5))
    e = (d[0] ** 2 - d[1] ** 2, 2 * d[0] * d[1])
    points = list(map(klein, [a, b, c, d, e]))
    assert all(det(list(group)) != 0 for group in combinations(points, 4))
    weights = (-25721, -115600, 71200, -97800, 167921)
    assert all(sum(v * t for v, t in zip(col, weights)) == 0 for col in zip(*points))
    two = [cross(a, b, c, d), cross(a, b, d, e)]
    three = [cross(a, b, c, e), cross(a, c, d, e), cross(b, c, e, d)]
    assert two == [d, d] and three == [
        e,
        (Q(5, 4), Q(2, 5)),
        (Q(189, 689), Q(160, 689)),
    ]
    for name, items in [("shared face", two), ("shared edge", three)]:
        for x, y in items:
            diff = (x * x - x + 1 + y * y) ** 2 - 27 * y * y
            assert y > 0 and diff != 0 and above(x, y) == (diff > 0)
            print(name, x, y, "wall polynomial", diff)
    assert not any(above(*q) for q in two) and sum(above(*q) for q in three) == 1
    print("Same ideal bipyramid, zero outside before, one outside after")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
