"""Check the exact edge redundancy and diagnose the chosen cusp markings."""

import csv
from math import prod

import snappy

if not __debug__:
    raise SystemExit("enable assertions")
with open("layouts.csv") as f:
    names = [row["knot"] for row in csv.DictReader(f)]
assert len(set(names)) == len(names) == 31
for name in names:
    m = snappy.Manifold(name)
    n = m.num_tetrahedra()
    g = m.gluing_equations("rect")
    assert m.num_cusps() == 1 and m.cusp_info(0)["complete?"]
    assert len(g) == n + 2
    assert prod(c for a, b, c in g[:n]) == 1
    for j in (0, 1):
        assert all(sum(column) == 0 for column in zip(*(r[j] for r in g[:n])))
    assert m.gluing_equations_pgl().explain_rows[-2:] == [
        "meridian_0_0",
        "longitude_0_0",
    ]
    m.dehn_fill((1, 0))
    assert m.fundamental_group().num_generators() == 0, name
print(len(names), "edge and meridian controls passed")
