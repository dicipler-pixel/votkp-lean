#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ -z "${PYTHONOPTIMIZE:-}" ]] || { echo "Enable Python assertions" >&2; exit 1; }
export OPENBLAS_NUM_THREADS=1
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
for test in disk flip probes;do
  python "$test.py" >"$temp/$test.txt"
  diff -u "$test.txt" "$temp/$test.txt"
done
python layouts.py "$temp/layouts.csv"
diff -u layouts.csv "$temp/layouts.csv"
python precision.py
python figure.py > "$temp/same-knot.svg"
diff -u same-knot.svg "$temp/same-knot.svg"
python audit.py
case "${1:-short}" in
  short) ;;
  full)
    python overlap.py "$temp/overlap.csv"
    python audit.py "$temp/overlap.csv"
    diff -u overlap.csv "$temp/overlap.csv"
    ;;
  *) echo 'Use short or full' >&2; exit 2 ;;
esac
echo "Requested comparisons passed"
