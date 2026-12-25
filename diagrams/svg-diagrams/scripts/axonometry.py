#!/usr/bin/env python3
# MIT License
#
# Copyright (c) 2025 Cathryn Lavery
# Copyright (c) 2026 Joonas Onatsu
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
"""Project model points and rounded prisms into SVG for axonometric diagrams, in a 2:1 dimetric view.

    axonometry.py point --origin OX OY X Y Z                     print the SVG point of model point (X, Y, Z)
    axonometry.py prism --origin OX OY --rect X0 Y0 X1 Y1 --z Z0 Z1 [--radius R] [--focal]
    axonometry.py flat  --origin OX OY --rect X0 Y0 X1 Y1 --z Z [--radius R] [--class NAME]

The projection is iso(x, y, z) = (OX + x - y, OY + (x + y) / 2 - z): model x runs right and down, y runs left and
down, and z runs up, so whole model units that are multiples of 4 land on whole pixels. A footprint is a rectangle
from (X0, Y0) to (X1, Y1) with corner radius R: R = 0 is a box or a slab, and R equal to half the width and depth is
a cylinder. Each rounded corner projects to a quarter of one ellipse with rx = R * sqrt(2) and ry = R / sqrt(2).

`prism` prints a `<g>` holding the shaded solid from Z0 up to Z1: an opaque silhouette fill, the top face, the left
(lit) and right (shaded) side faces, the inner top-front edge, and the outline, using the template's `face-*`,
`edge-inner`, and `outline` classes, or their `-accent` versions with `--focal`. Its `data-anchor` attribute holds
the right extreme of the prism at mid-height, where a label's leader starts. `flat` prints one path for a mark with
no thickness lying on the plane at height Z, such as a road or a floor tint, in class `flat` unless `--class` names
another. Generators can import the module and call `Projection`, `Rect`, `prism`, and `flat` directly.

Uses only the Python standard library. Exit status: 0 on success, 2 on a usage error, such as a number that is not
finite or a class name that is not a plain CSS identifier.

Adapted from `scripts/axonometry.py` of the diagram-design skill by Cathryn Lavery. The MIT notice above travels
with every copy of this file, so a project can keep a copy beside its diagram generator.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from dataclasses import dataclass

SQRT2 = math.sqrt(2)
CLASS_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")
EPSILON = 1e-9
# Outline angles in degrees, measured in the model's x-y plane: 45 is the front corner, which faces the viewer,
# 135 the left extreme, and -45 the right extreme.
FRONT, LEFT_EXTREME, RIGHT_EXTREME = 45, 135, -45


def number(value: float) -> str:
    """Format a coordinate with at most two decimals and no trailing zeros."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


@dataclass(frozen=True)
class Projection:
    """The 2:1 dimetric projection, shifted so model point (0, 0, 0) lands on (ox, oy)."""

    ox: float
    oy: float

    def iso(self, x: float, y: float, z: float) -> tuple[float, float]:
        return (self.ox + x - y, self.oy + (x + y) / 2 - z)


@dataclass(frozen=True)
class Rect:
    """A rounded-rectangle footprint in model units."""

    x0: float
    y0: float
    x1: float
    y1: float
    r: float = 0

    def __post_init__(self) -> None:
        if self.x1 <= self.x0 or self.y1 <= self.y0:
            raise ValueError(f"footprint must have x1 > x0 and y1 > y0, got {self}")
        if self.r < 0 or 2 * self.r > min(self.x1 - self.x0, self.y1 - self.y0) + EPSILON:
            raise ValueError(f"corner radius must be between 0 and half the shorter side, got {self.r}")

    def centres(self) -> list[tuple[float, float]]:
        """Corner centres in outline order: front (+x +y), left (-x +y), back (-x -y), right (+x -y)."""
        r = self.r
        return [
            (self.x1 - r, self.y1 - r),
            (self.x0 + r, self.y1 - r),
            (self.x0 + r, self.y0 + r),
            (self.x1 - r, self.y0 + r),
        ]

    def inset(self, margin: float, r: float | None = None) -> Rect:
        """The footprint shrunk by margin on every side; its corner centres stay put unless r is given."""
        radius = max(0.0, self.r - margin) if r is None else r
        return Rect(self.x0 + margin, self.y0 + margin, self.x1 - margin, self.y1 - margin, radius)


def corner(theta: float) -> int:
    return int(math.floor(theta / 90)) % 4


def point(proj: Projection, rect: Rect, theta: float, z: float, k: int | None = None) -> tuple[float, float]:
    """The projected outline point at angle theta, on corner k's arc."""
    k = corner(theta) if k is None else k
    cx, cy = rect.centres()[k]
    t = math.radians(theta)
    return proj.iso(cx + rect.r * math.cos(t), cy + rect.r * math.sin(t), z)


def next_quadrant(theta: float, end: float, step: int) -> float:
    """The next multiple of 90 degrees from theta in the direction of step, but never past end."""
    if step > 0:
        return min(end, (math.floor(theta / 90) + 1) * 90)
    return max(end, (math.ceil(theta / 90) - 1) * 90)


def walk(proj: Projection, rect: Rect, a: float, b: float, z: float) -> str:
    """Path commands along the outline from angle a to angle b at height z, one ellipse arc per corner."""
    commands: list[str] = []
    rx, ry = rect.r * SQRT2, rect.r / SQRT2
    step = 1 if b > a else -1
    theta = a
    # The pen starts where the caller's move left it: the outline point at angle a.
    pen = point(proj, rect, a, z, corner(a + step / 2))
    while (b - theta) * step > EPSILON:
        following = next_quadrant(theta, b, step)
        end = point(proj, rect, following, z, corner((theta + following) / 2))
        if rect.r > 0:
            sweep = 1 if step > 0 else 0
            commands.append(f"A {number(rx)} {number(ry)} 0 0 {sweep} {number(end[0])} {number(end[1])}")
        elif (number(end[0]), number(end[1])) != (number(pen[0]), number(pen[1])):
            # A square corner is one point, so a quadrant that starts on it draws nothing.
            commands.append(f"L {number(end[0])} {number(end[1])}")
        pen = end
        theta = following
        # A square corner ends where the next straight edge starts, so only an arc needs the connecting line.
        if rect.r > 0 and (b - theta) * step > EPSILON:
            start = point(proj, rect, theta, z, corner(theta + step))
            commands.append(f"L {number(start[0])} {number(start[1])}")
    return " ".join(commands)


def move(p: tuple[float, float]) -> str:
    return f"M {number(p[0])} {number(p[1])}"


def line(p: tuple[float, float]) -> str:
    return f"L {number(p[0])} {number(p[1])}"


def outline(proj: Projection, rect: Rect, z: float) -> str:
    """The closed outline of the footprint at height z."""
    return f"{move(point(proj, rect, 0, z, 0))} {walk(proj, rect, 0, 360, z)} Z"


def anchor(proj: Projection, rect: Rect, z0: float, z1: float) -> tuple[float, float]:
    """The prism's right extreme at mid-height, where a label leader starts."""
    top, bottom = point(proj, rect, RIGHT_EXTREME, z1), point(proj, rect, RIGHT_EXTREME, z0)
    return (top[0], (top[1] + bottom[1]) / 2)


def prism(proj: Projection, rect: Rect, z0: float, z1: float, focal: bool = False) -> str:
    """A `<g>` with the shaded solid from z0 up to z1, in the template's face classes."""
    if z1 <= z0:
        raise ValueError(f"prism needs z1 > z0, got {z0} and {z1}")
    suffix = "-accent" if focal else ""
    left_top, front_top = point(proj, rect, LEFT_EXTREME, z1), point(proj, rect, FRONT, z1)
    front_bottom, right_bottom = point(proj, rect, FRONT, z0), point(proj, rect, RIGHT_EXTREME, z0)
    silhouette = (
        f"{move(left_top)} {walk(proj, rect, LEFT_EXTREME, RIGHT_EXTREME + 360, z1)} {line(right_bottom)} "
        f"{walk(proj, rect, RIGHT_EXTREME, LEFT_EXTREME, z0)} Z"
    )
    left = f"{move(left_top)} {walk(proj, rect, LEFT_EXTREME, FRONT, z1)} {line(front_bottom)} {walk(proj, rect, FRONT, LEFT_EXTREME, z0)} Z"
    right = (
        f"{move(front_top)} {walk(proj, rect, FRONT, RIGHT_EXTREME, z1)} {line(right_bottom)} "
        f"{walk(proj, rect, RIGHT_EXTREME, FRONT, z0)} Z"
    )
    edge = f"{move(left_top)} {walk(proj, rect, LEFT_EXTREME, RIGHT_EXTREME, z1)}"
    if rect.r == 0:
        edge += f" {move(front_top)} {line(front_bottom)}"
    ax, ay = anchor(proj, rect, z0, z1)
    return "\n".join(
        [
            f'<g data-anchor="{number(ax)} {number(ay)}">',
            f'  <path class="face-base" d="{silhouette}"/>',
            f'  <path class="face-top{suffix}" d="{outline(proj, rect, z1)}"/>',
            f'  <path class="face-left{suffix}" d="{left}"/>',
            f'  <path class="face-right{suffix}" d="{right}"/>',
            f'  <path class="edge-inner" d="{edge}"/>',
            f'  <path class="outline{suffix}" d="{silhouette}"/>',
            "</g>",
        ]
    )


def flat(proj: Projection, rect: Rect, z: float, css_class: str = "flat") -> str:
    """One path for a mark with no thickness lying on the plane at height z."""
    if not CLASS_NAME.fullmatch(css_class):
        raise ValueError(f"class name must be a plain CSS identifier, got {css_class!r}")
    return f'<path class="{css_class}" d="{outline(proj, rect, z)}"/>'


def parse_arguments(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n", 1)[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("point", "prism", "flat"):
        sub = commands.add_parser(name)
        sub.add_argument("--origin", nargs=2, type=float, required=True, metavar=("OX", "OY"))
        if name == "point":
            sub.add_argument("coordinates", nargs=3, type=float, metavar="COORD")
            continue
        sub.add_argument("--rect", nargs=4, type=float, required=True, metavar=("X0", "Y0", "X1", "Y1"))
        sub.add_argument("--radius", type=float, default=0)
        if name == "prism":
            sub.add_argument("--z", nargs=2, type=float, required=True, metavar=("Z0", "Z1"))
            sub.add_argument("--focal", action="store_true")
        else:
            sub.add_argument("--z", type=float, required=True)
            sub.add_argument("--class", dest="css_class", default="flat")
    return parser.parse_args(argv)


def _as_list(value: float | list[float] | None) -> list[float]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def main(argv: list[str] | None = None) -> int:
    arguments = parse_arguments(sys.argv[1:] if argv is None else argv)
    numbers = [
        value for name in ("origin", "coordinates", "rect", "z") for value in _as_list(getattr(arguments, name, []))
    ]
    numbers += [getattr(arguments, "radius", 0)]
    if not all(math.isfinite(value) for value in numbers):
        print("axonometry.py: error: every number must be finite", file=sys.stderr)
        return 2
    proj = Projection(*arguments.origin)
    try:
        if arguments.command == "point":
            x, y = proj.iso(*arguments.coordinates)
            print(f"{number(x)} {number(y)}")
            return 0
        x0, y0, x1, y1 = arguments.rect
        rect = Rect(x0, y0, x1, y1, arguments.radius)
        if arguments.command == "prism":
            print(prism(proj, rect, *arguments.z, focal=arguments.focal))
        else:
            print(flat(proj, rect, arguments.z, arguments.css_class))
    except ValueError as error:
        print(f"axonometry.py: error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
