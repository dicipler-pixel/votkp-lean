"""Regenerate two independent start sets and match their roots within each fixed triangulation."""

from roots import solve_all, residual, snappy, np, MIXER
import csv, itertools, json, sys


def distance(a, b):
    return float(max(abs(a - b)))


def main(path):
    names = list(dict.fromkeys(k for x, y, k in json.loads(MIXER.read_text())["tet"]))
    w = complex(0.5, np.sqrt(3) / 2)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "knot",
                "seed0",
                "seed17",
                "shared",
                "union",
                "min_separation",
                "max_match_distance",
                "max_equation_residual",
                "min_chart_gap",
                "max_condition",
            ]
        )
        for name in names:
            m = snappy.Manifold(name)
            geo = np.array([complex(z) for z in m.tetrahedra_shapes("rect")])
            with np.errstate(all="ignore"):
                x, y = [solve_all(m, seed=s) for s in (0, 17)]
            pairs = [
                (i, j, distance(u, v))
                for i, u in enumerate(x)
                for j, v in enumerate(y)
                if distance(u, v) < 1e-7
            ]
            assert (
                len(pairs)
                == len({i for i, j, d in pairs})
                == len({j for i, j, d in pairs})
            )
            merged = x + [
                v for j, v in enumerate(y) if not any(t == j for _, t, d in pairs)
            ]
            assert sum(distance(u, geo) < 1e-6 for u in merged) == 1
            separation = min(
                distance(u, v) for u, v in itertools.combinations(merged, 2)
            )
            err = max(residual(m, u) for u in x + y)

            def score(u):
                return sum(abs((u - w) / (u - w.conjugate())) ** 2)

            gap = min(score(u) - score(geo) for u in merged if distance(u, geo) >= 1e-6)
            eq = m.gluing_equations("rect")
            rows = list(range(len(geo) - 1)) + [len(geo)]
            A = np.array([eq[i][0] for i in rows], float)
            B = np.array([eq[i][1] for i in rows], float)
            condition = max(
                np.linalg.cond(A / u[None, :] - B / (1 - u[None, :])) for u in merged
            )
            row = [
                name,
                len(x),
                len(y),
                len(pairs),
                len(merged),
                *[
                    format(float(z), ".6g")
                    for z in (
                        separation,
                        max(d for i, j, d in pairs),
                        err,
                        gap,
                        condition,
                    )
                ],
            ]
            writer.writerow(row)
            f.flush()
            print(*row, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main(sys.argv[1])
