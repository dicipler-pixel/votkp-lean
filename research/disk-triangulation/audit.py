"""Check all 31 joined rows. This checks receipts, not completeness of a root search."""

import csv
import json
from pathlib import Path
import sys
from disk import MIXER

HERE = Path(__file__).resolve().parent


def load(p):
    with p.open() as f:
        rows = list(csv.DictReader(f))
        assert len(rows) == 31
        return {r["knot"]: r for r in rows}


def main():
    names = {k for _, _, k in json.loads(MIXER.read_text())["tet"]}
    a = load(HERE / "roots.csv")
    b = load(HERE / "seed17.csv")
    r = load(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "overlap.csv")
    assert set(a) == set(b) == set(r) == names

    def total(rows, key):
        return sum(int(t[key]) for t in rows.values())

    for tag, table in [("seed0", a), ("seed17", b)]:
        for k, row in table.items():
            assert int(row["sampled_solutions_including_geometric"]) == int(r[k][tag])
            assert row["geo_is_min"] == "1" and row["geometric_added"] == "0"
            assert (
                row["all_equations_failures"] == "0"
                and float(row["max_residual"]) < 1e-8
            )
            assert int(row["other_total"]) == int(row["pieces"]) * (int(r[k][tag]) - 1)
        assert total(table, "pieces") == 228 and total(table, "geo_inside") == 226
    for row in r.values():
        assert int(row["seed0"]) + int(row["seed17"]) - int(row["shared"]) == int(
            row["union"]
        )
        assert float(row["max_equation_residual"]) < 1e-8
        assert float(row["min_separation"]) > 1e-7 > float(row["max_match_distance"])
        assert float(row["min_chart_gap"]) > 0
    totals = [total(r, key) for key in ("seed0", "seed17", "shared", "union")]
    print("Candidates for each seed, shared, union", totals)
    assert totals == [291, 292, 290, 293]
    print("31 comparisons passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
