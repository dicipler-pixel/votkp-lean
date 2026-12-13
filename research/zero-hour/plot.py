"""Render the selected visible-band comparisons as a local SVG."""

import csv
from pathlib import Path

here = Path(__file__).resolve().parent
with (here / "visible.csv").open() as f:
    rows = list(csv.DictReader(f))
symbols = ["Zr", "Ti", "V", "W", "Ge", "Te"]
ink = "#1b3444"
teal = "#00786c"
red = "#bd4822"
out = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 490" width="900" height="490" role="img" aria-labelledby="title desc">',
    '<title id="title">Visible band reflection across source tables</title>',
    '<desc id="desc">Each of Zr, Ti, V and W has tables on both sides of one half. Ge and Te are shown for comparison. Diamonds denote widest spans.</desc>',
    '<rect width="900" height="490" fill="#fafaf6"/>',
    '<g font-family="DejaVu Sans, sans-serif" fill="' + ink + '">',
]


def label(x, y, text, size=15, bold=False, anchor="start"):
    weight = 700 if bold else 400
    out.append(
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{text}</text>'
    )


def x(score):
    return round(100 + 1000 * (score - 0.25), 3)


def line(x1, y1, x2, y2, color, width=1):
    out.append(
        f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>'
    )


label(35, 40, "One element can fall on both sides of the line", 26, True)
label(
    35, 70, "Mean reflection score over 380–780 nm   /   One mark per source table", 16
)
for i in range(3, 10):
    t = x(i / 10)
    line(t, 109, t, 417, "#c9d4d2" if i != 5 else ink, 2 if i == 5 else 1)
    label(t, 101, str(i / 10), 14, i == 5, "middle")
for j, el in enumerate(symbols):
    y = 140 + 48 * j
    if j >= 4:
        y += 13
    label(36, y + 6, el, 19, True)
    data = [r for r in rows if r["symbol"] == el]
    scores = [x(float(r["mean81"])) for r in data]
    line(min(scores), y, max(scores), y, "#95a9ab", 2)
    label(
        861,
        y + 5,
        str(len(data)) + " files" if len(data) > 1 else "1 file",
        14,
        False,
        "end",
    )
    placed = []
    center = y
    for r, t in zip(data, scores):
        y = next(
            center + dy
            for dy in [0, -13, 13]
            if all(
                abs(px - t) >= 11 or abs(center + dy - py) >= 13 for px, py in placed
            )
        )
        placed.append((t, y))
        color = red if r["miss81"] == "1" else teal
        if r["top_span"] == "1":
            out.append(
                f'<path d="M{t} {y - 7} l7 7 -7 7 -7 -7 Z" fill="{color}" stroke="white"/>'
            )
        else:
            out.append(
                f'<circle cx="{t}" cy="{y}" r="5" fill="{color}" stroke="white"/>'
            )
line(35, 315, 861, 315, "#c9d4d2")
out.extend(
    [
        '<circle cx="43" cy="450" r="6" fill="' + red + '"/>',
        '<circle cx="250" cy="450" r="6" fill="' + teal + '"/>',
        '<path d="M480 441 l9 9 -9 9 -9 -9 Z" fill="' + ink + '"/>',
    ]
)
label(58, 455, "Misses the label")
label(265, 455, "Matches the label")
label(500, 455, "Widest wavelength span (ties kept)")
out.append("</g></svg>")
print("\n".join(out))
