"""Behavioral tests for the svg-diagrams skill's axonometry.py, run as the command and imported as generators do.

Expected values are worked by hand from the projection iso(x, y, z) = (ox + x - y, oy + (x + y) / 2 - z), never
computed by the script.
"""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
import unittest
from types import ModuleType

from svg_test_support import EXIT_OK, EXIT_USAGE, SKILL, TEMPLATE, SvgTestCase

AXONOMETRY = SKILL / "scripts" / "axonometry.py"

# A 40 by 20 footprint at origin (100, 50). Its prism from z 0 to 10 has the front corner at x 120 on the page and
# the left and right extremes at x 80 and 140.
ORIGIN = ["--origin", "100", "50"]
BOX_RECT = ["--rect", "0", "0", "40", "20"]
BOX_HEIGHT = ["--z", "0", "10"]

# Origin 0 0 and a 40 by 20 footprint with radius 4, z 0 to 10. The corner centres are front (36, 16), left (4, 16),
# back (4, 4) and right (36, 4); the arcs have rx = 4 sqrt(2) = 5.66 and ry = 4 / sqrt(2) = 2.83.
SMALL_ORIGIN = ["--origin", "0", "0"]
ROUNDED_RECT = ["--rect", "0", "0", "40", "20", "--radius", "4"]
ARC = "A 5.66 2.83 0 0"

PATH_PATTERN = re.compile(r'<path class="([^"]+)" d="([^"]+)"/>')
ANCHOR_PATTERN = re.compile(r'<g data-anchor="([^"]+)">')
NUMBER_PATTERN = re.compile(r"-?\d+(?:\.\d+)?")
ARC_RADII_PATTERN = re.compile(r"A (\S+) (\S+) 0 0 [01] ")

PLAIN_CLASSES = ["face-base", "face-top", "face-left", "face-right", "edge-inner", "outline"]
FOCAL_CLASSES = [
    "face-base",
    "face-top-accent",
    "face-left-accent",
    "face-right-accent",
    "edge-inner",
    "outline-accent",
]


def load_module() -> ModuleType:
    """Import axonometry.py by path, the way a generator script that sits beside it would."""
    spec = importlib.util.spec_from_file_location("axonometry_under_test", AXONOMETRY)
    assert spec is not None and spec.loader is not None, f"cannot load {AXONOMETRY}"
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def paths_of(prism_svg: str) -> list[tuple[str, str]]:
    """The (class, d) pairs of a prism's `<path>` elements, in document order."""
    return PATH_PATTERN.findall(prism_svg)


class AxonometryTestCase(SvgTestCase):
    def run_axonometry(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(AXONOMETRY), *args],
            check=False,
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            cwd=self.root,
            timeout=60,
        )

    def prism_output(self, *args: str) -> str:
        result = self.run_axonometry("prism", *args)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout + result.stderr)
        return result.stdout

    def paths_by_class(self, *args: str) -> dict[str, str]:
        return dict(paths_of(self.prism_output(*args)))


class ProjectionTests(AxonometryTestCase):
    def test_point_command_applies_the_dimetric_formula(self) -> None:
        # x = 100 + 8 - 4, y = 50 + (8 + 4) / 2 - 3
        result = self.run_axonometry("point", *ORIGIN, "8", "4", "3")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (EXIT_OK, "104 53\n", ""))

    def test_point_command_tells_x_y_and_z_apart(self) -> None:
        cases = {
            "x alone": (["1", "0", "0"], "1 0.5"),
            "y alone": (["0", "1", "0"], "-1 0.5"),
            "z alone": (["0", "0", "1"], "0 -1"),
        }
        for label, (coordinates, expected) in cases.items():
            with self.subTest(label):
                result = self.run_axonometry("point", "--origin", "0", "0", *coordinates)
                self.assertEqual((result.returncode, result.stdout), (EXIT_OK, expected + "\n"), result.stderr)

    def test_point_command_prints_at_most_two_decimals_without_trailing_zeros(self) -> None:
        cases = {
            "rounds to two decimals": (["0.3333", "0", "0.1"], "0.33 0.07"),
            "drops the zero of one decimal": (["1.304", "0", "0"], "1.3 0.65"),
            "negative and fractional": (["0", "4.5", "-3"], "-4.5 5.25"),
        }
        for label, (coordinates, expected) in cases.items():
            with self.subTest(label):
                result = self.run_axonometry("point", "--origin", "0", "0", *coordinates)
                self.assertEqual((result.returncode, result.stdout), (EXIT_OK, expected + "\n"), result.stderr)

    def test_point_command_never_prints_negative_zero(self) -> None:
        result = self.run_axonometry("point", "--origin", "0", "0", "-0.004", "0", "0")
        self.assertEqual((result.returncode, result.stdout), (EXIT_OK, "0 0\n"), result.stderr)

    def test_point_command_keeps_two_decimals_at_large_magnitudes_and_drops_signed_zero(self) -> None:
        # y = 0 + 12345.67 / 2 - 0 = 6172.835, which prints as 6172.84; a tiny negative rounds to 0, never -0.
        cases = {
            "five digits before the point": (["12345.67", "0", "0"], "12345.67 6172.84"),
            "seven digits, no exponent": (["1234567.5", "0", "0"], "1234567.5 617283.75"),
            "tiny negative on both axes": (["-0.001", "0", "0"], "0 0"),
        }
        for label, (coordinates, expected) in cases.items():
            with self.subTest(label):
                result = self.run_axonometry("point", "--origin", "0", "0", *coordinates)
                self.assertEqual((result.returncode, result.stdout), (EXIT_OK, expected + "\n"), result.stderr)

    def test_projection_iso_gives_the_formula_result_for_importing_generators(self) -> None:
        module = load_module()
        projection = module.Projection(10, 20)
        # x = 10 + 2 - 6, y = 20 + (2 + 6) / 2 - 1
        self.assertEqual(projection.iso(2, 6, 1), (6, 23))
        self.assertEqual(projection.iso(0, 0, 0), (10, 20))

    def test_importing_generators_get_the_same_prism_flat_mark_and_anchor_as_the_command(self) -> None:
        module = load_module()
        projection = module.Projection(100, 50)
        footprint = module.Rect(0, 0, 40, 20, 4)
        self.assertEqual(
            module.prism(projection, footprint, 0, 10, focal=True),
            self.prism_output(*ORIGIN, *BOX_RECT, *BOX_HEIGHT, "--radius", "4", "--focal").rstrip("\n"),
        )
        self.assertEqual(module.anchor(projection, module.Rect(0, 0, 40, 20), 0, 10), (140, 65))
        self.assertRegex(module.flat(projection, footprint, 0), r'^<path class="flat" d="M ')


class FlatMarkTests(AxonometryTestCase):
    def flat_classes(self, *extra: str) -> list[str]:
        result = self.run_axonometry("flat", *ORIGIN, *BOX_RECT, "--z", "0", *extra)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        return [css_class for css_class, _ in paths_of(result.stdout)]

    def test_flat_mark_is_one_path_in_class_flat_unless_another_is_named(self) -> None:
        self.assertEqual(self.flat_classes(), ["flat"])
        self.assertEqual(self.flat_classes("--class", "leader"), ["leader"])

    def test_flat_mark_lies_on_the_plane_at_its_height(self) -> None:
        # Footprint corners at z 3: (x, y) lands at (100 + x - y, 50 + (x + y) / 2 - 3).
        corners = {
            "front (40, 20)": (120, 77),
            "left (0, 20)": (80, 57),
            "back (0, 0)": (100, 47),
            "right (40, 0)": (140, 67),
        }
        result = self.run_axonometry("flat", *ORIGIN, *BOX_RECT, "--z", "3")
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        numbers = [float(n) for n in NUMBER_PATTERN.findall(paths_of(result.stdout)[0][1])]
        self.assertEqual(set(zip(numbers[0::2], numbers[1::2], strict=True)), set(corners.values()), corners)

    def test_flat_class_accepts_a_plain_css_identifier(self) -> None:
        for name in ("floor-zone", "_private", "Zone2"):
            with self.subTest(name):
                self.assertEqual(self.flat_classes("--class", name), [name])

    def test_flat_class_rejects_anything_else_as_a_usage_error(self) -> None:
        for name in ("a&b", 'a"b', "1abc", "", "a b", "a\n"):
            with self.subTest(name):
                result = self.run_axonometry("flat", *ORIGIN, *BOX_RECT, "--z", "0", "--class", name)
                self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
                self.assertIn("class name", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_flat_function_raises_value_error_for_a_bad_class_name(self) -> None:
        module = load_module()
        projection, footprint = module.Projection(0, 0), module.Rect(0, 0, 4, 4)
        self.assertIn('class="floor-zone"', module.flat(projection, footprint, 0, "floor-zone"))
        for name in ("a&b", 'a"b', "1abc", ""):
            with self.subTest(name), self.assertRaises(ValueError):
                module.flat(projection, footprint, 0, css_class=name)


class PrismShapeTests(AxonometryTestCase):
    def test_radius_zero_uses_only_straight_segments(self) -> None:
        for command in ("prism", "flat"):
            with self.subTest(command):
                z = BOX_HEIGHT if command == "prism" else ["--z", "0"]
                result = self.run_axonometry(command, *ORIGIN, *BOX_RECT, *z)
                self.assertEqual(result.returncode, EXIT_OK, result.stderr)
                found = paths_of(result.stdout)
                self.assertNotEqual(found, [])
                for css_class, d in found:
                    self.assertEqual(set(re.findall(r"[A-Za-z]", d)) - {"M", "L", "Z"}, set(), f"{css_class}: {d}")

    def test_radius_above_zero_draws_arcs_with_radii_r_sqrt2_and_r_over_sqrt2(self) -> None:
        # r = 4: rx = 5.656... prints as 5.66, ry = 2.828... prints as 2.83
        paths = self.paths_by_class(*ORIGIN, *BOX_RECT, *BOX_HEIGHT, "--radius", "4")
        self.assertEqual(sorted(paths), sorted(PLAIN_CLASSES))
        for css_class, d in paths.items():
            with self.subTest(css_class):
                radii = set(ARC_RADII_PATTERN.findall(d))
                self.assertEqual(radii, {("5.66", "2.83")}, d)

    def test_arc_radii_scale_with_the_radius(self) -> None:
        # r = 5: rx = 7.07..., ry = 3.535... prints as 3.54
        paths = self.paths_by_class(*ORIGIN, *BOX_RECT, *BOX_HEIGHT, "--radius", "5")
        self.assertEqual(set(ARC_RADII_PATTERN.findall(paths["outline"])), {("7.07", "3.54")})

    def test_silhouette_and_side_faces_walk_the_outline_with_the_sweep_of_their_direction(self) -> None:
        # Page point of outline angle t on a corner with centre (cx, cy), at height z:
        # (cx + r cos t - cy - r sin t, (cx + r cos t + cy + r sin t) / 2 - z). The sweep flag is 1 when the walk
        # runs to increasing outline angle and 0 when it runs to decreasing angle.
        #
        # Silhouette: top 135 to 315 at z 10, down the right extreme, bottom -45 to 135 at z 0, all increasing.
        # Top: left (-17.66, 0), 180 on the left corner (-16, -2), 180 on the back corner (-4, -8), 270 (4, -8),
        # 270 on the right corner (36, 8), -45 (37.66, 10). Bottom: -45 (37.66, 20), 0 (36, 22), 0 on the front
        # corner (24, 28), 90 (16, 28), 90 on the left corner (-16, 12), 135 (-17.66, 10).
        silhouette = (
            f"M -17.66 0 {ARC} 1 -16 -2 L -4 -8 {ARC} 1 4 -8 L 36 8 {ARC} 1 37.66 10 "
            f"L 37.66 20 {ARC} 1 36 22 L 24 28 {ARC} 1 16 28 L -16 12 {ARC} 1 -17.66 10 Z"
        )
        # Left face: top 135 to 45 decreasing (sweep 0) via (-16, 2), (16, 18), (20, 18.83); down to the front
        # bottom (20, 28.83); bottom 45 to 135 increasing (sweep 1) via (16, 28), (-16, 12), (-17.66, 10).
        left = (
            f"M -17.66 0 {ARC} 0 -16 2 L 16 18 {ARC} 0 20 18.83 L 20 28.83 {ARC} 1 16 28 L -16 12 {ARC} 1 -17.66 10 Z"
        )
        # Right face: top 45 to -45 decreasing (sweep 0) via (24, 18), (36, 12), (37.66, 10); down to (37.66, 20);
        # bottom -45 to 45 increasing (sweep 1) via (36, 22), (24, 28), (20, 28.83).
        right = f"M 20 18.83 {ARC} 0 24 18 L 36 12 {ARC} 0 37.66 10 L 37.66 20 {ARC} 1 36 22 L 24 28 {ARC} 1 20 28.83 Z"
        paths = self.paths_by_class(*SMALL_ORIGIN, *ROUNDED_RECT, *BOX_HEIGHT)
        self.assertEqual(paths["face-base"], silhouette)
        self.assertEqual(paths["outline"], silhouette)
        self.assertEqual(paths["face-left"], left)
        self.assertEqual(paths["face-right"], right)

    def test_paths_come_in_painting_order(self) -> None:
        classes = [css_class for css_class, _ in paths_of(self.prism_output(*ORIGIN, *BOX_RECT, *BOX_HEIGHT))]
        self.assertEqual(classes, PLAIN_CLASSES)

    def test_focal_switches_face_and_outline_classes_but_keeps_base_and_inner_edge(self) -> None:
        plain = paths_of(self.prism_output(*ORIGIN, *BOX_RECT, *BOX_HEIGHT))
        focal = paths_of(self.prism_output(*ORIGIN, *BOX_RECT, *BOX_HEIGHT, "--focal"))
        self.assertEqual([css_class for css_class, _ in focal], FOCAL_CLASSES)
        self.assertEqual([d for _, d in focal], [d for _, d in plain], "--focal must change classes only")

    def test_left_face_lies_left_of_the_front_corner_and_right_face_right_of_it(self) -> None:
        # The front corner of the box is at page x 120, between the left extreme (80) and the right extreme (140).
        paths = self.paths_by_class(*ORIGIN, *BOX_RECT, *BOX_HEIGHT)
        extents = {}
        for name in ("face-left", "face-right"):
            xs = [float(n) for n in NUMBER_PATTERN.findall(paths[name])][0::2]
            extents[name] = (min(xs), max(xs))
        self.assertEqual(extents, {"face-left": (80, 120), "face-right": (120, 140)})


class AnchorTests(AxonometryTestCase):
    def anchor_of(self, *args: str) -> str:
        match = ANCHOR_PATTERN.search(self.prism_output(*args))
        assert match is not None, "prism output has no data-anchor"
        return match.group(1)

    def test_anchor_is_the_right_extreme_at_mid_height_of_a_box(self) -> None:
        # The right extreme is model corner (40, 0): x = 100 + 40 - 0 = 140, and at z 10 and 0
        # y = 50 + 20 - 10 = 60 and 50 + 20 - 0 = 70, so mid-height is 65.
        self.assertEqual(self.anchor_of(*ORIGIN, *BOX_RECT, *BOX_HEIGHT), "140 65")

    def test_anchor_follows_the_footprint_and_heights(self) -> None:
        # Right extreme is (50, 4): x = 0 + 50 - 4 = 46; y = (50 + 4) / 2 - z = 27 - 6 and 27 - 2, mid-height 23.
        arguments = ["--origin", "0", "0", "--rect", "10", "4", "50", "24", "--z", "2", "6"]
        self.assertEqual(self.anchor_of(*arguments), "46 23")

    def test_anchor_of_a_rounded_prism_is_on_the_arc_at_minus_45_degrees(self) -> None:
        # Corner centre (36, 4), r = 4: the outline point is (36 + 4 cos 45, 4 - 4 sin 45) = (38.83, 1.17),
        # so x = 100 + 38.83 - 1.17 = 132 + 4 sqrt(2) = 137.66, and mid-height y is 65 as for the box.
        self.assertEqual(self.anchor_of(*ORIGIN, *BOX_RECT, *BOX_HEIGHT, "--radius", "4"), "137.66 65")


class UsageErrorTests(AxonometryTestCase):
    def assert_usage_error(self, args: list[str], fragment: str) -> None:
        result = self.run_axonometry(*args)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn(fragment, result.stderr)
        self.assertEqual(result.stdout, "")

    def assert_succeeds(self, args: list[str]) -> None:
        result = self.run_axonometry(*args)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout + result.stderr)
        self.assertNotEqual(result.stdout, "")

    def test_footprint_must_have_positive_width_and_depth(self) -> None:
        for command, z in (("prism", BOX_HEIGHT), ("flat", ["--z", "0"])):
            with self.subTest(command):
                self.assert_succeeds([command, *ORIGIN, "--rect", "10", "0", "11", "5", *z])
                self.assert_usage_error([command, *ORIGIN, "--rect", "10", "0", "10", "5", *z], "footprint")
                self.assert_usage_error([command, *ORIGIN, "--rect", "10", "0", "9", "5", *z], "footprint")
                self.assert_usage_error([command, *ORIGIN, "--rect", "0", "5", "10", "5", *z], "footprint")

    def test_radius_may_be_at_most_half_the_shorter_side(self) -> None:
        for command, z in (("prism", BOX_HEIGHT), ("flat", ["--z", "0"])):
            with self.subTest(command):
                rect = [command, *ORIGIN, "--rect", "0", "0", "20", "10", *z]
                self.assert_succeeds([*rect, "--radius", "5"])
                self.assert_usage_error([*rect, "--radius", "5.5"], "corner radius")
                self.assert_usage_error([*rect, "--radius", "-1"], "corner radius")

    def test_prism_must_rise_from_z0_to_a_higher_z1(self) -> None:
        self.assert_succeeds(["prism", *ORIGIN, *BOX_RECT, "--z", "5", "6"])
        self.assert_usage_error(["prism", *ORIGIN, *BOX_RECT, "--z", "5", "5"], "z1 > z0")
        self.assert_usage_error(["prism", *ORIGIN, *BOX_RECT, "--z", "6", "5"], "z1 > z0")

    def test_non_finite_numbers_are_a_usage_error_without_a_traceback(self) -> None:
        # A bare -inf cannot reach the script inside a multi-value option, because argparse reads it as a flag, so
        # the negative cases use the --option=value form.
        cases = {
            "inf origin": ["point", "--origin", "inf", "0", "1", "1", "1"],
            "nan origin": ["point", "--origin", "0", "nan", "1", "1", "1"],
            "inf point coordinate": ["point", *ORIGIN, "1", "inf", "1"],
            "nan point coordinate": ["point", *ORIGIN, "1", "1", "nan"],
            "inf rect": ["flat", *ORIGIN, "--rect", "0", "0", "inf", "20", "--z", "0"],
            "nan rect": ["prism", *ORIGIN, "--rect", "0", "nan", "40", "20", *BOX_HEIGHT],
            "inf flat z": ["flat", *ORIGIN, *BOX_RECT, "--z", "inf"],
            "-inf flat z": ["flat", *ORIGIN, *BOX_RECT, "--z=-inf"],
            "inf prism z": ["prism", *ORIGIN, *BOX_RECT, "--z", "0", "inf"],
            "nan prism z": ["prism", *ORIGIN, *BOX_RECT, "--z", "nan", "10"],
            "nan radius": ["flat", *ORIGIN, *BOX_RECT, "--z", "0", "--radius", "nan"],
            "inf radius": ["prism", *ORIGIN, *BOX_RECT, *BOX_HEIGHT, "--radius", "inf"],
            "-inf radius": ["flat", *ORIGIN, *BOX_RECT, "--z", "0", "--radius=-inf"],
        }
        for label, args in cases.items():
            with self.subTest(label):
                self.assert_usage_error(args, "finite")
                self.assertNotIn("Traceback", self.run_axonometry(*args).stderr)

    def test_missing_required_option_is_a_usage_error(self) -> None:
        cases = {
            "prism without --rect": (["prism", *ORIGIN, *BOX_HEIGHT], "--rect"),
            "prism without --z": (["prism", *ORIGIN, *BOX_RECT], "--z"),
            "prism without --origin": (["prism", *BOX_RECT, *BOX_HEIGHT], "--origin"),
            "flat without --z": (["flat", *ORIGIN, *BOX_RECT], "--z"),
            "point without coordinates": (["point", *ORIGIN], "COORD"),
        }
        for label, (args, fragment) in cases.items():
            with self.subTest(label):
                self.assert_usage_error(args, fragment)


class TemplateFitTests(AxonometryTestCase):
    def template_with(self, fragment: str) -> str:
        text = TEMPLATE.read_text(encoding="utf-8")
        assert "</svg>" in text, "the template has no closing tag to insert before"
        return text.replace("</svg>", f"  {fragment}\n</svg>", 1)

    def assert_clean_in_template(self, name: str, fragment: str) -> None:
        path = self.write(name, self.template_with(fragment))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_prism_and_flat_mark_pass_check_svg_inside_the_template(self) -> None:
        prism = self.prism_output(*ORIGIN, *BOX_RECT, *BOX_HEIGHT, "--radius", "4", "--focal")
        flat = self.run_axonometry("flat", *ORIGIN, *BOX_RECT, "--z", "0", "--radius", "4")
        self.assertEqual(flat.returncode, EXIT_OK, flat.stderr)
        self.assert_clean_in_template("prism.svg", prism)
        self.assert_clean_in_template("flat.svg", flat.stdout)

    def test_every_class_the_output_uses_is_defined_in_the_template(self) -> None:
        template = TEMPLATE.read_text(encoding="utf-8")
        flat = self.run_axonometry("flat", *ORIGIN, *BOX_RECT, "--z", "0")
        self.assertEqual(flat.returncode, EXIT_OK, flat.stderr)
        outputs = [
            self.prism_output(*ORIGIN, *BOX_RECT, *BOX_HEIGHT),
            self.prism_output(*ORIGIN, *BOX_RECT, *BOX_HEIGHT, "--focal"),
            flat.stdout,
        ]
        used = {css_class for output in outputs for css_class, _ in paths_of(output)}
        self.assertEqual(len(used), len(set(PLAIN_CLASSES) | set(FOCAL_CLASSES) | {"flat"}), used)
        for css_class in sorted(used):
            with self.subTest(css_class):
                self.assertRegex(template, rf"\.{re.escape(css_class)}(?![\w-])")


class LicenceNoticeTests(AxonometryTestCase):
    def test_script_starts_with_the_mit_notice_naming_the_original_author(self) -> None:
        lines = AXONOMETRY.read_text(encoding="utf-8").splitlines()
        header = []
        for text in lines[1:]:
            if not text.startswith("#"):
                break
            header.append(text.removeprefix("#").strip())
        notice = " ".join(line for line in header if line)
        for fragment in (
            "MIT License",
            "Copyright (c) 2025 Cathryn Lavery",
            "Permission is hereby granted, free of charge, to any person obtaining a copy",
            "The above copyright notice and this permission notice shall be included in all copies",
            'THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND',
        ):
            with self.subTest(fragment):
                self.assertIn(fragment, notice)


if __name__ == "__main__":
    unittest.main()
