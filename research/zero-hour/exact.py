"""Independent exact interpolation and scoring on the pinned visible bands."""

from bisect import bisect_left
from collections import defaultdict
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import yaml

HERE = Path(__file__).resolve().parent
MIXER = (
    HERE.parents[1] / "paper/votkp_vacuum_disk_v1/mixer_film_src/mixer/votkp_data.json"
)
REV = "e6d15e364f70de1cad8a96a20f75689f2fba8b21"


def assess(data):
    # A secondary rule allows order defects entirely outside the visible interpolation stencil.
    w = [x for x, n, k in data]
    if min(w) > F(38, 100) or max(w) < F(78, 100):
        return None
    lo = max(i for i, x in enumerate(w) if x <= F(38, 100))
    hi = min(i for i, x in enumerate(w) if x >= F(78, 100))
    if not (
        lo < hi
        and max(w[: lo + 1]) == w[lo]
        and min(w[hi:]) == w[hi]
        and all(a < b for a, b in zip(w[lo:hi], w[lo + 1 : hi + 1]))
    ):
        raise ValueError("conflict at visible wavelengths")
    # For each target, interpolate the two constants with common rational weights.
    scores = []
    for nm in range(380, 781, 5):
        target = F(nm, 1000)
        j = bisect_left(w, target, lo, hi + 1)
        if w[j] == target:
            _, n, k = data[j]
        else:
            a, u, v = data[j - 1]
            b, x, y = data[j]
            n = ((b - target) * u + (target - a) * x) / (b - a)
            k = ((b - target) * v + (target - a) * y) / (b - a)
        scores.append(1 - 4 * n / ((1 + n) ** 2 + k * k))
    short = scores[4:65:2]
    assert len(short) == 31 and len(scores) == 81
    return sum(scores) / 81, sum(short) / 31


def main(db, destination):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(db), *args]).decode().strip()

    assert git("rev-parse", "HEAD") == REV
    assert not git(
        "status", "--porcelain", "--untracked-files=all", "--", "database/data/main"
    )
    labels = {r["el"]: r["metal"] for r in json.loads(MIXER.read_text())["elements"]}
    with (HERE / "tracks.csv").open() as f:
        reference = {row["file"]: row for row in csv.DictReader(f)}
    root = db / "database/data/main"
    scored = defaultdict(list)
    extra = []
    for el, label in labels.items():
        for path in sorted((root / el).rglob("*.yml")):
            name = path.relative_to(root).as_posix()
            source = yaml.safe_load(path.read_bytes())
            block = next(
                (b for b in source.get("DATA", []) if b["type"] == "tabulated nk"), None
            )
            if block is None:
                continue
            data = [
                tuple(F(s) for s in line.split()[:3])
                for line in block["data"].splitlines()
                if line.strip()
            ]
            means = assess(data)
            if means is None:
                continue
            a, b = means
            span = max(r[0] for r in data) / min(r[0] for r in data)
            scored[el].append((name, a, b, span))
            if name not in reference:
                print(
                    "visible-only admission",
                    name,
                    round(float(a), 12),
                    round(float(b), 12),
                )
            if name in reference:
                old = reference.pop(name)
                for v, key in ((a, "mean81"), (b, "mean31")):
                    assert abs(v - F(old[key])) < F(1, 10**12)
                    assert (v > F(1, 2)) == (F(old[key]) > F(1, 2))
            else:
                extra.append(name)
            if (a > F(1, 2)) != label or (b > F(1, 2)) != label:
                print("exception", name, round(float(a), 9), round(float(b), 9))
    assert not reference
    print("additional files", extra)
    print("total files", sum(map(len, scored.values())), "symbols", len(scored))
    assert set(scored) == set(labels)
    for el, rows in scored.items():
        top = max(row[3] for row in rows)
        for name, a, b, span in rows:
            if top == span and ((a > F(1, 2)) != labels[el]):
                raise ValueError(name)
        if any((r[1] > F(1, 2)) != labels[el] for r in rows):
            print(
                el,
                "81-point range",
                round(float(min(r[1] for r in rows)), 9),
                round(float(max(r[1] for r in rows)), 9),
            )
    with destination.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "symbol",
                "path",
                "metal",
                "top_span",
                "visible_only_admission",
                "mean81",
                "mean31",
                "miss81",
                "miss31",
            ]
        )
        for el, rows in scored.items():
            widest = max(r[3] for r in rows)
            for name, a, b, span in rows:
                w.writerow(
                    [
                        el,
                        name,
                        int(labels[el]),
                        int(span == widest),
                        int(name in extra),
                        f"{float(a):.12f}",
                        f"{float(b):.12f}",
                        int((a > F(1, 2)) != labels[el]),
                        int((b > F(1, 2)) != labels[el]),
                    ]
                )
    for j in (1, 2):
        for tag in ("all", "widest", "any tied widest"):
            misses = []
            count = 0
            for el, rows in scored.items():
                widest = max(r[3] for r in rows)
                top = [r for r in rows if r[3] == widest]
                for row in (
                    rows if tag == "all" else top[:1] if tag == "widest" else top
                ):
                    count += 1
                    if (row[j] > F(1, 2)) != labels[el]:
                        misses.append(row[0])
            print(["", "81", "31"][j], tag, count, misses)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
