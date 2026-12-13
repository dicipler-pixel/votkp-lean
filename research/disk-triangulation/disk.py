"""Exact arithmetic on the rounded public mixer. Stdlib only."""

from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import json
import math

HERE = Path(__file__).resolve().parent
MIXER = (
    HERE.parents[1] / "paper/votkp_vacuum_disk_v1/mixer_film_src/mixer/votkp_data.json"
)


def above(x, y):
    # 2 |z-omega|² > |z-conjugate(omega)|², for positive imaginary part.
    assert y > 0
    a = x * x - x + 1 + y * y
    return a * a > 27 * y * y


def rotate(x, y):
    norm = (1 - x) ** 2 + y**2
    return (1 - x) / norm, y / norm


def main():
    data = json.loads(MIXER.read_text(), parse_float=F)
    pieces = Counter()
    hits = []
    omega = complex(0.5, math.sqrt(3) / 2)
    for i, (x, y, k) in enumerate(data["tet"]):
        group = "up to 7" if int(k.split("_")[0]) < 8 else "8"
        pieces[group] += 1
        r = abs((complex(x, y) - omega) / (complex(x, y) - omega.conjugate())) ** 2
        a, b = rotate(x, y)
        c, d = rotate(a, b)
        assert rotate(c, d) == (x, y)
        assert above(x, y) == above(a, b) == above(c, d) == (r > 0.5)
        if above(x, y):
            hits.append(k)
            print(
                "piece outside half",
                k,
                "row (1-based)",
                i + 1,
                "shape",
                float(x),
                float(y),
                "r2",
                round(r, 9),
            )
    assert pieces == {"up to 7": 58, "8": 170} and sorted(hits) == ["8_1", "8_2"]
    print("piece counts", dict(pieces))


if __name__ == "__main__":
    main()
