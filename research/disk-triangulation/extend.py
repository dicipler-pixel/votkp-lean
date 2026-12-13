"""Regenerate starting points for the two disputed names and check coverage."""

import json
from pathlib import Path

from roots import np, residual, snappy, solve_all


def matches(z, points):
    return any(max(abs(z - t)) < 1e-7 for t in points)


def main():
    saved = json.loads(Path("centers.json").read_text())
    assert {k: len(v) for k, v in saved.items()} == {"8_16": 12, "8_17": 16}
    for name, points in saved.items():
        m = snappy.Manifold(name)
        seen = []
        for seed in (0, 17, 42, 138, 555, 1927, 34567):
            with np.errstate(all="ignore"):
                found = solve_all(m, seed=seed)
            for z in found:
                if not matches(z, seen):
                    seen.append(z)
            print(
                name,
                seed,
                len(found),
                len(seen),
                sum(not matches(z.conjugate(), seen) for z in seen),
                flush=True,
            )
        for z in list(seen):
            if not matches(z.conjugate(), seen):
                seen.append(z.conjugate())
        expected = [np.array([complex(x, y) for x, y in point]) for point in points]
        assert len(expected) == len(seen)
        assert all(matches(z, expected) and residual(m, z) < 1e-9 for z in seen)
        assert all(matches(z, seen) for z in expected)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
