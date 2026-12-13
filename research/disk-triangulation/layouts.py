"""Numerical control for the dependence on the chosen triangulation."""

import csv, json, sys
import snappy
from disk import MIXER
from roots import residual
import numpy as np


def row(m):
    w = complex(0.5, 3**0.5 / 2)
    z = np.array([complex(x) for x in m.tetrahedra_shapes("rect")])
    v = abs((z - w) / (z - w.conjugate())) ** 2
    assert residual(m, z) < 1e-8
    return [
        m.triangulation_isosig(decorated=False),
        len(z),
        sum(z.imag <= 1e-10),
        round(float(max(v)), 9),
        int((v > 0.5).sum()),
    ]


def main():
    compared, switched, skipped = [], [], []
    with open(sys.argv[1], "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        labels = ["isosig", "pieces", "nonpositive_or_flat", "max_r2", "outside"]
        writer.writerow(
            ["knot", "volume"]
            + ["initial_" + s for s in labels]
            + ["after_" + s for s in labels]
            + ["status"]
        )
        for k in dict.fromkeys(k for x, y, k in json.loads(MIXER.read_text())["tet"]):
            a = snappy.Manifold(k)
            b = a.copy()
            b.canonize()
            x, y = row(a), row(b)
            assert abs(float(a.volume()) - float(b.volume())) < 1e-8
            if x[2] or y[2]:
                skipped.append(k)
                status = "orientation excluded"
            else:
                assert a.is_isometric_to(b)
                compared.append(k)
                if bool(x[4]) != bool(y[4]):
                    switched.append(k)
                    status = "changes"
                else:
                    status = "same"
            writer.writerow([k, round(float(a.volume()), 9)] + x + y + [status])
    print(
        "compared",
        len(compared),
        "changes",
        len(switched),
        switched,
        "excluded",
        skipped,
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
