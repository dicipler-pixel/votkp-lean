"""Compare the mixer names with KnotInfo via DT reconstruction, volume and Fox colorings."""

import ast
import csv
from importlib.metadata import version
from pathlib import Path

import database_knotinfo
import snappy
from sympy import Matrix


def determinant(pd):
    # Overpassing half-arcs share a color. Delete one row and column.
    labels = {i for crossing in pd for i in crossing}
    arc = {i: i for i in labels}
    for a, b, c, d in pd:
        old, new = arc[d], arc[b]
        arc = {i: new if j == old else j for i, j in arc.items()}
    cols = sorted(set(arc.values()))
    assert len(cols) == len(pd)
    rows = []
    for a, b, c, d in pd:
        assert arc[b] == arc[d]
        row = [0] * len(cols)
        for i, v in ((a, 1), (c, 1), (b, -2)):
            row[cols.index(arc[i])] += v
        rows.append(row)
    return abs(Matrix(rows)[:-1, :-1].det())


def main():
    entries = {r["name"]: r for r in database_knotinfo.link_list()}
    print(
        [
            version(p)
            for p in ("database_knotinfo", "snappy", "snappy_manifolds", "sympy")
        ]
    )
    with Path("layouts.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len({r["knot"] for r in rows}) == len(rows) == 31
    for row in rows:
        k = row["knot"]
        r = entries[k]
        dt = ast.literal_eval(r["dt_notation"])
        m = snappy.Manifold(k)
        d = snappy.Manifold("DT:" + str([tuple(dt)]))
        sig = m.isometry_signature()
        assert d.isometry_signature() == sig
        assert m.triangulation_isosig(decorated=False) == row["initial_isosig"]
        delta = abs(float(m.volume()) - float(r["volume"]))
        assert delta < 1e-9 and abs(float(d.volume()) - float(r["volume"])) < 1e-9
        det = determinant(m.link().PD_code())
        assert (
            det
            == int(r["determinant"])
            == determinant(ast.literal_eval(r["pd_notation"]))
        )
        m.canonize()
        assert m.isometry_signature() == sig
        same = sig == row["after_isosig"]
        assert same == (k != "8_18")
        print(k, r["dt_name"], det, "same strings" if same else "different strings")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
