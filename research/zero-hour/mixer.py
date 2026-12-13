"""Exact arithmetic on the rounded public mixer. Stdlib only."""

from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import json


HERE = Path(__file__).resolve().parent
MIXER = (
    HERE.parents[1] / "paper/votkp_vacuum_disk_v1/mixer_film_src/mixer/votkp_data.json"
)


def main():
    data = json.loads(MIXER.read_text(), parse_float=F)
    books = []
    individual = Counter()
    for a in data["elements"]:
        n, k = a["n"], a["k"]
        assert len(n) == len(k) == 31
        r = [((x - 1) ** 2 + y * y) / ((x + 1) ** 2 + y * y) for x, y in zip(n, k)]
        avg = sum(r) / len(r)
        assert (avg > F(1, 2)) == a["metal"]
        books.append((avg, a["el"], a["metal"]))
        for v in r:
            if (v > F(1, 2)) != a["metal"]:
                individual[a["el"]] += 1
    assert len(books) == 41 and sum(m for _, _, m in books) == 35
    print("mixer mean matches", len(books))
    for value, el, _ in (
        max(b for b in books if not b[2]),
        min(b for b in books if b[2]),
    ):
        print("limiting mean", el, round(float(value), 12))
    print("single-wavelength misses", sum(individual.values()), dict(individual))
    # Keeping intensity loses the reflected phase.
    g = lambda p: (1 - p) / (1 + p)
    assert g(F(2)) == -g(F(1, 2)) != 0 and g(F(2)) ** 2 == g(F(1, 2)) ** 2
    print("two real indices 2 and 1/2 give opposite amplitudes at R=1/9")


if __name__ == "__main__":
    main()
