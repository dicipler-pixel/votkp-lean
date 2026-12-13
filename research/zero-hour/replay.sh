#!/usr/bin/env bash
set -euo pipefail
db="${1:?provide the path to the pinned optical database}"
[[ -z "${PYTHONOPTIMIZE:-}" ]] || { echo "Enable assertions"; exit 1; }
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
python mixer.py >"$scratch/mixer.txt"
python tracks.py "$db" "$scratch/tracks.csv" >"$scratch/tracks.txt"
for file in mixer.txt tracks.csv tracks.txt; do
  diff -u "$file" "$scratch/$file"
done
python exact.py "$db" "$scratch/visible.csv" >"$scratch/exact.txt"
diff -u exact.txt "$scratch/exact.txt"
diff -u visible.csv "$scratch/visible.csv"

python plot.py >"$scratch/reflection.svg"
diff -u reflection.svg "$scratch/reflection.svg"
echo "Disk, optical tables, chart and rational replay all match"
