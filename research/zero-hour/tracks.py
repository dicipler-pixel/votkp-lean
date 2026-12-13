"""Compare VOTKP visible-band reflection scores across optical source choices."""

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import argparse
import subprocess
import numpy as np
import yaml

REV = "e6d15e364f70de1cad8a96a20f75689f2fba8b21"
HERE = Path(__file__).resolve().parent
MIXER = (
    HERE.parents[1] / "paper/votkp_vacuum_disk_v1/mixer_film_src/mixer/votkp_data.json"
)
GRID = np.linspace(0.38, 0.78, 81)
SHORT = np.linspace(0.40, 0.70, 31)
NEGATIVE = {"B", "C", "Ge", "Se", "Si", "Te"}


def reflect(n, k):
    return ((n - 1) ** 2 + k**2) / ((n + 1) ** 2 + k**2)


def load(path):
    record = yaml.safe_load(path.read_bytes())
    for block in record.get("DATA", []):
        if block.get("type") == "tabulated nk":
            return np.array(
                [
                    [float(v) for v in line.split()[:3]]
                    for line in block["data"].splitlines()
                    if line.strip()
                ]
            ).T
    return None


def summary(name, rows):
    high = [r for r in rows if r["metal"]]
    low = [r for r in rows if not r["metal"]]
    print(name, len(high), len(low))
    for key in ["mean81", "mean31"]:
        misses = [r for r in rows if (r[key] > 0.5) != r["metal"]]
        a = max(low, key=lambda r: r[key])
        b = min(high, key=lambda r: r[key])
        print(
            key, "misses", len(misses), "symbols", sorted({m["symbol"] for m in misses})
        )
        print("max negative", a["file"], a[key], "min positive", b["file"], b[key])
    print("single-point misses", sum(r["wrong31"] for r in rows), "of", len(rows) * 31)


def run(db, output):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(db), *args]).decode().strip()

    if git("rev-parse", "HEAD") != REV or git(
        "status", "--porcelain", "--untracked-files=all", "--", "database/data/main"
    ):
        raise ValueError("use the clean pinned database checkout")
    root = db / "database/data/main"
    original = json.loads(MIXER.read_text())["elements"]
    if len(original) != 41 or {r["el"] for r in original if not r["metal"]} != NEGATIVE:
        raise ValueError("mixer labels changed")
    all_rows = []
    rejected = Counter()
    missing = []
    ambiguous = []
    for rec in original:
        el = rec["el"]
        label = rec["metal"]
        rows = []
        for path in sorted((root / el).rglob("*.yml")):
            rel = path.relative_to(root).as_posix()
            raw = load(path)
            if raw is None:
                rejected["no tabulated nk"] += 1
                continue
            w, n, k = raw
            if not np.isfinite(raw).all() or np.any(np.diff(w) <= 0) or w.min() <= 0:
                print("invalid wavelength order or values", rel)
                rejected["invalid"] += 1
                continue
            if w[0] > 0.38 or w[-1] < 0.78:
                rejected["partial coverage"] += 1
                continue
            n81, k81 = np.interp(GRID, w, n), np.interp(GRID, w, k)
            n31, k31 = np.interp(SHORT, w, n), np.interp(SHORT, w, k)
            r81 = reflect(n81, k81)
            r31 = reflect(n31, k31)
            if not np.allclose(
                r81,
                abs((1 - (n81 + 1j * k81)) / (1 + (n81 + 1j * k81))) ** 2,
                rtol=0,
                atol=2e-15,
            ):
                raise ValueError("complex check")
            match = np.array_equal(np.round(n31, 4), rec["n"]) and np.array_equal(
                np.round(k31, 4), rec["k"]
            )
            rows.append(
                dict(
                    symbol=el,
                    file=rel,
                    metal=label,
                    widest=False,
                    matches_mixer=match,
                    min_um=w[0],
                    max_um=w[-1],
                    mean81=round(float(r81.mean()), 12),
                    mean31=round(float(r31.mean()), 12),
                    wrong31=int(((r31 > 0.5) != label).sum()),
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                )
            )
        if not rows:
            missing.append(el)
            continue
        best = max(r["max_um"] / r["min_um"] for r in rows)
        top = [r for r in rows if r["max_um"] / r["min_um"] == best]
        if len(top) > 1:
            ambiguous.append([r["file"] for r in top])
        top[0]["widest"] = True
        all_rows.extend(rows)
    print("rejections", sorted(rejected.items()), "missing", missing, "ties", ambiguous)
    print(
        "widest files differing from rounded mixer",
        [r["file"] for r in all_rows if r["widest"] and not r["matches_mixer"]],
    )
    print(
        "symbols without a mixer match",
        sorted(
            {r["el"] for r in original}
            - {r["symbol"] for r in all_rows if r["matches_mixer"]}
        ),
    )
    summary("widest", [r for r in all_rows if r["widest"]])
    summary("all", all_rows)
    with output.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.database, args.output)
