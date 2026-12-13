"""Replay ROOTS-DISK-02 on the 31 mixer knots. Numerical search, no completeness claim."""

import sys
import csv
import json
import numpy as np
import snappy
from disk import MIXER
from collections import Counter


# Adapted from ../2026-11-07/scripts/roots_disk_02.py in this repository.
def solve_all(M, starts=3000, seed=0):
    g = M.gluing_equations("rect")
    A = np.array([r[0] for r in g], float)
    B = np.array([r[1] for r in g], float)
    c = np.array([r[2] for r in g], complex)
    n = A.shape[1]
    rows = list(range(n - 1)) + [n]  # n-1 edges + meridian
    A, B, c = A[rows], B[rows], c[rows]

    def F(z):
        return (
            np.exp(A @ np.log(z) + B @ np.log(1 - z)) - c
        )  # principal logs only enter through exp: branch-free

    def J(z):
        f = np.exp(A @ np.log(z) + B @ np.log(1 - z))
        return f[:, None] * (A / z[None, :] - B / (1 - z)[None, :])

    rng = np.random.default_rng(seed)
    sols = []
    for _ in range(starts):
        sc = rng.choice([0.3, 1, 3, 10])
        z = rng.normal(0.5, sc, n) + 1j * rng.normal(0, sc, n)
        for it in range(120):
            try:
                dz = np.linalg.solve(J(z), -F(z))
            except np.linalg.LinAlgError:
                break
            st = min(1.0, 0.5 / max(1e-12, np.max(abs(dz)) / max(1, np.max(abs(z)))))
            z = z + st * dz
            if np.max(abs(dz)) < 1e-13:
                break
        if (
            np.all(np.isfinite(z))
            and np.max(abs(F(z))) < 1e-9
            and np.min(abs(z)) > 1e-6
            and np.min(abs(1 - z)) > 1e-6
        ):
            if not any(np.max(abs(z - s)) < 1e-7 for s in sols):
                sols.append(z)
    return sols


def residual(M, z):
    g = M.gluing_equations("rect")
    return max(
        abs(
            np.prod(z ** np.array(a, dtype=int) * (1 - z) ** np.array(b, dtype=int))
            - complex(c)
        )
        for a, b, c in g
    )


def main():
    print("SnapPy", snappy.__version__, "NumPy", np.__version__, flush=True)
    data = json.loads(MIXER.read_text())["tet"]
    omega = complex(0.5, np.sqrt(3) / 2)
    names = list(dict.fromkeys(k for x, y, k in data))
    assert len(names) == 31
    counts = Counter()
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "knot",
                "pieces",
                "sampled_solutions_including_geometric",
                "geometric_added",
                "all_equations_failures",
                "geo_is_min",
                "geo_inside",
                "other_inside",
                "other_total",
                "geo_max_r2",
                "max_residual",
            ]
        )
        for name in names:
            M = snappy.Manifold(name)
            assert M.solution_type() == "all tetrahedra positively oriented"
            geo = np.array([complex(x) for x in M.tetrahedra_shapes("rect")])
            expected = np.array([complex(x, y) for x, y, k in data if k == name])
            same_order = np.allclose(expected, geo, atol=1e-6, rtol=0)
            if not same_order:
                print("different triangulation or ordering", name, flush=True)
            assert residual(M, geo) < 1e-8
            with np.errstate(all="ignore"):
                solutions = solve_all(
                    M, seed=int(sys.argv[2]) if len(sys.argv) > 2 else 0
                )
            alt = [s for s in solutions if max(abs(s - geo)) >= 1e-6]
            added = len(alt) == len(solutions)
            if not added and len(alt) != len(solutions) - 1:
                raise ValueError(name + " geometric duplicates")
            rs = [abs((s - omega) / (s - omega.conjugate())) ** 2 for s in [geo] + alt]
            assert all(np.isfinite(r).all() for r in rs)
            errors = [residual(M, s) for s in [geo] + alt]
            fails = sum(e >= 1e-8 for e in errors)
            inside = sum(int((r < 0.5).sum()) for r in rs[1:])
            nearest = all(rs[0].sum() < r.sum() for r in rs[1:])
            row = [
                name,
                len(geo),
                len(rs),
                int(added),
                fails,
                int(nearest),
                int((rs[0] < 0.5).sum()),
                inside,
                len(geo) * len(alt),
                round(float(max(rs[0])), 9),
                format(float(max(errors)), ".3g"),
            ]
            w.writerow(row)
            f.flush()
            print(*row, flush=True)
            counts.update(
                knots=1,
                solutions=len(rs),
                added=int(added),
                failures=fails,
                nearest=int(nearest),
                geo_inside=row[6],
                other_inside=inside,
                other_total=row[8],
                mixer_mismatch=int(not same_order),
            )
            if name == "7_7":
                print("through seven", dict(counts), flush=True)
    print("all", dict(counts), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
