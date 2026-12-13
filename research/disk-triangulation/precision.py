"""Recheck both recorded triangulations from the named knot at higher working precision."""

import csv
from pathlib import Path
import snappy


def main():
    changed = []
    with (Path(__file__).parent / "layouts.csv").open() as f:
        for row in csv.DictReader(f):
            m = snappy.Manifold(row["knot"])
            c = m.copy()
            c.canonize()
            values = []
            for tag, q in (("initial_", m), ("after_", c)):
                assert q.triangulation_isosig(decorated=False) == row[tag + "isosig"]
                h = q.high_precision()
                t = h.tetrahedra_shapes("rect")
                assert len(t) == int(row[tag + "pieces"])
                hits = []
                for z in t:
                    x, y = z.real(), z.imag()
                    assert y > 0
                    polynomial = (x * x - x + 1 + y * y) ** 2 - 27 * y * y
                    assert abs(polynomial) > 1e-9
                    hits.append(polynomial > 0)
                assert sum(hits) == int(row[tag + "outside"])
                values.append((sum(hits) > 0, h.volume()))
            assert abs(values[0][1] - values[1][1]) < 1e-40
            if values[0][0] != values[1][0]:
                changed.append(row["knot"])
    print("Changed", len(changed), changed)
    assert len(changed) == 11


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
