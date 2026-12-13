"""Replay both independent additions without relying on Newton search trajectories."""

import itertools
import json
from pathlib import Path

import snappy

from certify import certify, radius

if not __debug__:
    raise SystemExit("enable assertions")
extra = json.loads(Path("extra.json").read_text())
assert set(extra) == {"8_16", "8_17"}
data = json.loads(Path("centers.json").read_text())
for name, point in extra.items():
    assert len(data[name]) == {"8_16": 12, "8_17": 16}[name]
    eq = snappy.Manifold(name).gluing_equations("rect")
    points = data[name] + [point, [[x, -y] for x, y in point]]
    checks = [certify(t, eq) for t in points]
    for x, y in itertools.combinations(checks, 2):
        assert any(abs(a - b) > 2 * radius for a, b in zip(x[0], y[0], strict=True))
    [best] = [score for _, positive, score in checks if positive]
    assert all(score > best + 1 for _, positive, score in checks if not positive)
    print(name, len(checks), "disjoint, gap > 1")
