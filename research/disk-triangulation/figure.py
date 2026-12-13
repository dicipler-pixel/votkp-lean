"""Render the named 6_1 control from two SnapPy triangulations."""

from collections import Counter
from math import sqrt
import snappy

ink = "#192e46"
green = "#00786c"
orange = "#bc4824"
gray = "#7c858a"
print(
    '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="535" viewBox="0 0 900 535" role="img" aria-labelledby="title desc">'
)
print(
    '<title id="title">Two subdivisions of the same knot complement</title><desc id="desc">For six one, all four starting pieces have squared radius below half. Two out of six pieces after retriangulation exceed half.</desc>'
)
print(
    '<rect width="900" height="535" fill="#fafaf6"/><g font-family="DejaVu Sans, sans-serif" fill="#192e46" text-anchor="middle">'
)


def text(x, y, s, size, bold=False, color=ink):
    print(
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{s}</text>'
    )


def circle(x, y, r, color, fill="none", width=1):
    print(
        f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{color}" stroke-width="{width}" fill="{fill}"/>'
    )


text(450, 40, "Knot 6₁  /  Same volume, different disk readings", 26, True)
text(
    450,
    69,
    "Volume 3.163963229 in both subdivisions   ·   Inner circle at squared radius ½",
    16,
)
m = snappy.Manifold("6_1")
w = complex(0.5, sqrt(3) / 2)
for i, center in enumerate([236, 664]):
    if i:
        m.canonize()
    circle(center, 258, 156, gray)
    circle(center, 258, round(156 / sqrt(2), 4), green, "#ebf4ef", 1.5)
    circle(center, 258, 3, gray, gray)
    g = [
        (z - w) / (z - w.conjugate()) for z in map(complex, m.tetrahedra_shapes("rect"))
    ]
    coords = Counter((round(z.real, 6), round(z.imag, 6)) for z in g)
    for (a, b), n in sorted(coords.items()):
        x = round(center + 156 * a, 3)
        y = round(258 - 156 * b, 3)
        color = orange if a * a + b * b > 0.5 else green
        circle(x, y, 12 if n > 1 else 7, "#fff", color, 1.5)
        if n > 1:
            text(x, y + 5, n, 14, True, "white")
    hits = sum(abs(z) ** 2 > 0.5 for z in g)
    text(center, 447, ["Starting triangulation", "After retriangulation"][i], 19, True)
    text(
        center,
        474,
        f"{hits} of {len(g)} outside    /    maximum {max(abs(z) ** 2 for z in g):.6f}",
        16,
    )
text(
    450,
    512,
    "Each mark is one shape. A number counts pieces at the same plotted location.",
    14,
    False,
    gray,
)
print("</g></svg>")
