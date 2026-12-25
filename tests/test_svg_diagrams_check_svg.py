"""Behavioral tests for the `check` command of the svg-diagrams skill's check-svg.py, run on SVG files they write.

The `preview` command has its own file, `test_svg_diagrams_check_svg_preview.py`.
"""

from __future__ import annotations

import unittest

from svg_test_support import (
    EXIT_DIAGRAM_PROBLEM,
    EXIT_OK,
    EXIT_USAGE,
    TEMPLATE,
    VALID,
    SvgTestCase,
    changed,
    valid_svg,
)

DATA_IMAGE = "data:image/png;base64,AAAA"
RASTER_TYPES = ("png", "jpeg", "gif", "webp")
STYLESHEET_INSTRUCTION = '<?xml-stylesheet type="text/css" href="https://example.com/a.css"?>\n'
OUTSIDE = "outside the file"


class CleanSvgTests(SvgTestCase):
    def assert_clean(self, text: str) -> None:
        path = self.write("ok.svg", text)
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_shipped_template_passes(self) -> None:
        result = self.run_script("check", TEMPLATE)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_minimal_valid_svg_passes(self) -> None:
        self.assert_clean(VALID)

    def test_fragment_and_data_references_are_not_reported(self) -> None:
        body = "\n  ".join(
            [
                '<linearGradient id="grad"/>',
                '<rect id="box" width="10" height="10" fill="url(#grad)" style="stroke: url(#grad)"/>',
                '<use href="#box"/>',
                '<use xlink:href="#box"/>',
                '<a href="#box"><rect width="1" height="1"/></a>',
                f'<image href="{DATA_IMAGE}" width="1" height="1"/>',
                f'<image xlink:href="{DATA_IMAGE}" width="1" height="1"/>',
                f"<style>.a {{ fill: url(#grad); }} .b {{ background: url({DATA_IMAGE}); }}</style>",
            ]
        )
        self.assert_clean(valid_svg(body=body))

    def test_png_jpeg_gif_and_webp_data_images_are_allowed(self) -> None:
        for kind in RASTER_TYPES:
            with self.subTest(kind):
                uri = f"data:image/{kind};base64,AAAA"
                body = (
                    f'<image href="{uri}" width="1" height="1"/><rect width="1" height="1" style="fill: url({uri})"/>'
                )
                self.assert_clean(valid_svg(body=body))

    def test_data_image_with_a_comma_and_no_base64_is_allowed_in_css(self) -> None:
        uri = "data:image/png,AAAA"
        self.assert_clean(valid_svg(body=f"<style>.a {{ background: url({uri}); }}</style>"))
        self.assert_clean(valid_svg(body=f'<rect width="1" height="1" fill="url({uri})"/>'))

    def test_image_set_of_data_images_with_a_type_hint_is_allowed(self) -> None:
        value = "image-set('data:image/png;base64,AA' type(\"image/png\") 1x, url(data:image/webp;base64,AA) 2x)"
        self.assert_clean(valid_svg(body=f"<style>.a {{ background: {value}; }}</style>"))
        attribute_value = value.replace('"', "&quot;")
        self.assert_clean(valid_svg(body=f'<rect width="1" height="1" style="background: {attribute_value}"/>'))

    def test_css_comments_and_ordinary_strings_can_mention_urls(self) -> None:
        body = """<style>
          /* A comment with url(https://example.com/comment.png) and @import */
          .example { font-family: "url(https://example.com/quoted.png)", sans-serif; }
        </style>"""
        self.assert_clean(valid_svg(body=body))

    def test_xml_declaration_is_allowed(self) -> None:
        for declaration in ('<?xml version="1.0"?>', '<?xml version="1.0" encoding="UTF-8" standalone="no"?>'):
            with self.subTest(declaration):
                self.assert_clean(declaration + "\n" + VALID)

    def test_comments_that_mention_declarations_and_instructions_are_ignored(self) -> None:
        before_root = "<!-- <!DOCTYPE svg> and <!ENTITY a 'b'> and <?xml-stylesheet href='a.css'?> -->\n" + VALID
        inside_root = valid_svg(body="<!-- <!DOCTYPE svg> <?php echo 1; ?> -->")
        over_several_lines = "<!--\n <!DOCTYPE svg>\n -->\n<!-- second -->\n" + VALID
        self.assert_clean(before_root)
        self.assert_clean(inside_root)
        self.assert_clean(over_several_lines)

    def test_scientific_notation_sizes_and_transform_lists_are_allowed(self) -> None:
        scientific = changed('width="960"', 'width="9.6e2"', valid_svg(960, 600))
        self.assert_clean(changed('height="600"', 'height="6E2"', scientific))
        self.assert_clean(valid_svg(body='<rect width="1" height="1" transform="translate(10,20)"/>'))

    def test_width_and_height_may_still_carry_a_px_unit(self) -> None:
        self.assert_clean(changed('height="30"', 'height="30px"', changed('width="40"', 'width="40px"')))

    def test_viewbox_may_use_whitespace_one_comma_exponents_and_negative_origins(self) -> None:
        for view_box in (
            "0,0,40,30",
            "0, 0, 40, 30",
            "0 , 0 , 40 , 30",
            "  0 0 40 30\t",
            "0\t0\n40  30",
            "-10 -5.5 40 30",
            "-1e1,+.5e0 4e1 3E1",
        ):
            with self.subTest(view_box=view_box):
                self.assert_clean(changed("0 0 40 30", view_box))


class ProblemReportTests(SvgTestCase):
    """Each problem class is reported on stdout against the file's path, and the exit status is 1."""

    def assert_reported(self, text: str, fragment: str) -> None:
        path = self.write("bad.svg", text)
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stdout + result.stderr)
        self.assertIn(fragment, result.stdout)
        for line in result.stdout.splitlines():
            self.assertTrue(line.startswith(f"{path}: "), line)

    def assert_each_reported(self, cases: dict[str, tuple[str, str]]) -> None:
        for label, (text, fragment) in cases.items():
            with self.subTest(label):
                self.assert_reported(text, fragment)

    def test_unparseable_xml(self) -> None:
        self.assert_each_reported(
            {
                "unclosed element": (VALID.replace("</svg>", ""), "does not parse"),
                "not xml": ("this is not xml", "does not parse"),
            }
        )

    def test_dtd_and_entity_declarations(self) -> None:
        declares = "declares a DTD or an entity"
        self.assert_each_reported(
            {
                "doctype": ("<!DOCTYPE svg>\n" + VALID, declares),
                "entity with a doctype": ('<!DOCTYPE svg [<!ENTITY a "b">]>\n' + VALID, declares),
                "entity alone": ('<!ENTITY a "b">\n' + VALID, declares),
                "doctype after a comment": ("<!-- note -->\n<!DOCTYPE svg>\n" + VALID, declares),
            }
        )

    def test_processing_instructions(self) -> None:
        instruction = "processing instruction"
        self.assert_each_reported(
            {
                "stylesheet link before the root": (STYLESHEET_INSTRUCTION + VALID, instruction),
                "stylesheet link after a comment": ("<!-- note -->\n" + STYLESHEET_INSTRUCTION + VALID, instruction),
                "stylesheet link between two comments": (
                    "<!-- a -->\n" + STYLESHEET_INSTRUCTION + "<!-- b -->\n" + VALID,
                    instruction,
                ),
                "instruction inside the root": (valid_svg(body="<?target data?>"), instruction),
                "instruction after the declaration": (
                    '<?xml version="1.0"?>\n' + STYLESHEET_INSTRUCTION + VALID,
                    instruction,
                ),
            }
        )

    def test_root_must_be_an_svg_element_in_the_svg_namespace(self) -> None:
        self.assert_each_reported(
            {
                "no namespace": (changed(' xmlns="http://www.w3.org/2000/svg"', ""), "not an <svg>"),
                "other element": (changed("<svg ", "<g ").replace("</svg>", "</g>"), "not an <svg>"),
            }
        )

    def test_root_size_must_match_the_viewbox(self) -> None:
        self.assert_each_reported(
            {
                "no viewBox": (changed(' viewBox="0 0 40 30"', ""), "no viewBox"),
                "no width": (changed(' width="40"', ""), "no width"),
                "no height": (changed(' height="30"', ""), "no height"),
                "width differs": (changed('width="40"', 'width="41"'), "differs from the viewBox width"),
                "height differs": (changed('height="30"', 'height="31"'), "differs from the viewBox height"),
            }
        )

    def test_viewbox_width_and_height_must_be_positive(self) -> None:
        zero_width = changed('width="40"', 'width="0"', changed("0 0 40 30", "0 0 0 30"))
        negative_width = changed('width="40"', 'width="-40"', changed("0 0 40 30", "0 0 -40 30"))
        zero_height = changed('height="30"', 'height="0"', changed("0 0 40 30", "0 0 40 0"))
        negative_height = changed('height="30"', 'height="-30"', changed("0 0 40 30", "0 0 40 -30"))
        self.assert_each_reported(
            {
                "zero width": (zero_width, "viewBox width is not positive"),
                "negative width": (negative_width, "viewBox width is not positive"),
                "zero height": (zero_height, "viewBox height is not positive"),
                "negative height": (negative_height, "viewBox height is not positive"),
            }
        )

    def test_numbers_that_are_not_finite_are_rejected(self) -> None:
        self.assert_each_reported(
            {
                "inf in the viewBox": (changed("0 0 40 30", "0 0 inf 30"), "not four finite numbers"),
                "nan in the viewBox": (changed("0 0 40 30", "0 0 40 nan"), "not four finite numbers"),
                "overflowing viewBox": (
                    changed('viewBox="0 0 40 30" width="40"', 'viewBox="0 0 1e999 30" width="1e999"'),
                    "not four finite numbers",
                ),
                "inf width": (changed('width="40"', 'width="inf"'), "no width"),
                "nan height": (changed('height="30"', 'height="nan"'), "no height"),
            }
        )

    def test_viewbox_that_breaks_the_svg_grammar_is_rejected_although_a_browser_ignores_it(self) -> None:
        self.assert_each_reported(
            {
                "repeated commas": (changed("0 0 40 30", "0,,0,40,30"), "not four finite numbers"),
                "comma between spaces twice": (changed("0 0 40 30", "0 , , 0 40 30"), "not four finite numbers"),
                "doubled comma at the end of a pair": (changed("0 0 40 30", "0 0 40,, 30"), "not four finite numbers"),
                "leading comma": (changed("0 0 40 30", ",0 0 40 30"), "not four finite numbers"),
                "trailing comma": (changed("0 0 40 30", "0 0 40 30,"), "not four finite numbers"),
                "units on width and height": (changed("0 0 40 30", "0 0 40px 30px"), "not four finite numbers"),
                "unit on the origin": (changed("0 0 40 30", "0px 0 40 30"), "not four finite numbers"),
                "three numbers": (changed("0 0 40 30", "0 0 40"), "not four finite numbers"),
                "five numbers": (changed("0 0 40 30", "0 0 40 30 5"), "not four finite numbers"),
                "empty": (changed("0 0 40 30", ""), "not four finite numbers"),
            }
        )

    def test_root_needs_the_img_role(self) -> None:
        self.assert_each_reported(
            {
                "no role": (changed(' role="img"', ""), 'role="img"'),
                "other role": (changed('role="img"', 'role="presentation"'), 'role="img"'),
            }
        )

    def test_title_must_be_the_first_child(self) -> None:
        text = changed('  <title id="t">', '  <rect width="1" height="1"/>\n  <title id="t">')
        path = self.write("bad.svg", text)
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stdout + result.stderr)
        self.assertEqual(result.stdout, f"{path}: <title> is not the first child of <svg>\n")

    def test_title_and_desc_must_exist_and_have_text(self) -> None:
        self.assert_each_reported(
            {
                "no title": (changed('  <title id="t">A title</title>\n', ""), "no <title>"),
                "no desc": (changed('  <desc id="d">A description.</desc>\n', ""), "no <desc>"),
                "empty title": (changed(">A title<", "><"), "<title> is empty"),
                "blank desc": (changed(">A description.<", ">  <"), "<desc> is empty"),
            }
        )

    def test_title_and_desc_must_be_in_the_svg_namespace(self) -> None:
        self.assert_each_reported(
            {
                "title in another namespace": (
                    changed('<title id="t">', '<title xmlns="urn:example:other" id="t">'),
                    "no <title>",
                ),
                "desc in another namespace": (
                    changed('<desc id="d">', '<desc xmlns="urn:example:other" id="d">'),
                    "no <desc>",
                ),
            }
        )

    def test_aria_labelledby_must_name_both_title_and_desc(self) -> None:
        self.assert_each_reported(
            {
                "names only the title": (changed('"t d"', '"t"'), "does not name the <desc>"),
                "names only the desc": (changed('"t d"', '"d"'), "does not name the <title>"),
                "absent": (changed(' aria-labelledby="t d"', ""), "does not name the <title>"),
                "names other ids": (changed('"t d"', '"x y"'), "does not name the <title>"),
            }
        )

    def test_duplicate_id(self) -> None:
        body = '<rect id="same" width="1" height="1"/><rect id="same" width="2" height="2"/>'
        self.assert_reported(valid_svg(body=body), "'same' appears more than once")

    def test_script_and_foreign_object_elements(self) -> None:
        foreign = '<foreignObject width="1" height="1"><p xmlns="http://www.w3.org/1999/xhtml"/></foreignObject>'
        self.assert_each_reported(
            {
                "script": (valid_svg(body="<script>alert(1)</script>"), "<script>"),
                "foreignObject": (valid_svg(body=foreign), "<foreignObject>"),
            }
        )

    def test_animation_elements(self) -> None:
        for name in ("animate", "set", "animateMotion", "animateTransform", "discard"):
            with self.subTest(name):
                body = f'<rect id="box" width="1" height="1"><{name} attributeName="x" to="5"/></rect>'
                self.assert_reported(valid_svg(body=body), f"contains a <{name}> element")

    def test_event_attributes(self) -> None:
        self.assert_each_reported(
            {
                "onclick on a child": (valid_svg(body='<rect width="1" height="1" onclick="x()"/>'), "onclick"),
                "onload on the root": (changed("<svg ", '<svg onload="x()" '), "onload"),
            }
        )

    def test_xml_base(self) -> None:
        self.assert_each_reported(
            {
                "on a child": (valid_svg(body='<g xml:base="https://example.com/"><use href="#t"/></g>'), "xml:base"),
                "on the root": (changed("<svg ", '<svg xml:base="https://example.com/" '), "xml:base"),
            }
        )

    def test_references_outside_the_file(self) -> None:
        self.assert_each_reported(
            {
                "href to a web address": (
                    valid_svg(body='<a href="https://example.com/"><rect width="1" height="1"/></a>'),
                    "https://example.com/",
                ),
                "xlink:href to a web address": (
                    valid_svg(body='<image xlink:href="https://example.com/a.png" width="1" height="1"/>'),
                    "https://example.com/a.png",
                ),
                "href to a neighbouring file": (valid_svg(body='<use href="other.svg#shape"/>'), "other.svg#shape"),
                "href to a file with a fragment": (
                    valid_svg(body='<use xlink:href="./parts.svg#shape"/>'),
                    "parts.svg#shape",
                ),
            }
        )

    def test_data_uris_that_are_not_raster_images(self) -> None:
        svg_uri = "data:image/svg+xml;base64,AAAA"
        font_uri = "data:font/woff2;base64,AAAA"
        self.assert_each_reported(
            {
                "svg image in href": (valid_svg(body=f'<image href="{svg_uri}" width="1" height="1"/>'), svg_uri),
                "font in xlink:href": (
                    valid_svg(body=f'<image xlink:href="{font_uri}" width="1" height="1"/>'),
                    font_uri,
                ),
                "html in href": (valid_svg(body='<a href="data:text/html;base64,AAAA"><g/></a>'), "data:text/html"),
                "svg image in a style block": (
                    valid_svg(body=f"<style>.a {{ background: url({svg_uri}); }}</style>"),
                    "data:image/svg+xml",
                ),
                "font in a style attribute": (
                    valid_svg(body=f'<rect width="1" height="1" style="fill: url({font_uri})"/>'),
                    "data:font/woff2",
                ),
            }
        )

    def test_css_animation_and_transition(self) -> None:
        self.assert_each_reported(
            {
                "keyframes": (valid_svg(body="<style>@keyframes spin { to { opacity: 0; } }</style>"), "@keyframes"),
                "prefixed keyframes": (
                    valid_svg(body="<style>@-webkit-keyframes spin { to { opacity: 0; } }</style>"),
                    "@-webkit-keyframes",
                ),
                "animation in a style block": (
                    valid_svg(body="<style>.a { animation: spin 1s infinite; }</style>"),
                    "animation",
                ),
                "animation longhand": (
                    valid_svg(body="<style>.a { ANIMATION-NAME : spin }</style>"),
                    "animation-name",
                ),
                "prefixed animation": (
                    valid_svg(body="<style>.a { -webkit-animation/**/: spin 1s; }</style>"),
                    "-webkit-animation",
                ),
                "transition in a style block": (
                    valid_svg(body="<style>.a { transition: opacity 1s; }</style>"),
                    "transition",
                ),
                "transition longhand": (
                    valid_svg(body="<style>.a { transition-duration: 1s; }</style>"),
                    "transition-duration",
                ),
                "animation in a style attribute": (
                    valid_svg(body='<rect width="1" height="1" style="animation: spin 1s"/>'),
                    "animation",
                ),
                "transition in a style attribute": (
                    valid_svg(body='<rect width="1" height="1" style="fill: red; transition: fill 1s"/>'),
                    "transition",
                ),
                "starting style": (
                    valid_svg(body="<style>@starting-style { .a { opacity: 0; } }</style>"),
                    "@starting-style",
                ),
            }
        )

    def test_css_names_that_only_resemble_animation_are_not_reported(self) -> None:
        body = '<style>.animation-box:hover, #transition { fill: red; } .a { --x: 1; }</style><rect class="animation-box"/>'
        path = self.write("ok.svg", valid_svg(body=body))
        result = self.run_script("check", path)
        self.assertEqual((result.returncode, result.stdout), (EXIT_OK, ""), result.stderr)

    def test_css_import_font_face_and_escapes(self) -> None:
        self.assert_each_reported(
            {
                "import of a bare string": (valid_svg(body='<style>@import "x.css";</style>'), "@import"),
                "import of a url": (
                    valid_svg(body='<style>@import url("https://example.com/a.css");</style>'),
                    "@import",
                ),
                "font face": (
                    valid_svg(body="<style>@font-face { font-family: x; src: local(Arial); }</style>"),
                    "@font-face",
                ),
                "escape in a style block": (
                    valid_svg(body=r"<style>.a { fill: \75rl(https://example.com/x.svg#g); }</style>"),
                    "CSS escape",
                ),
                "escape in a style attribute": (
                    valid_svg(body=r'<rect width="1" height="1" style="fill: u\72l(other.svg#g)"/>'),
                    "CSS escape",
                ),
                "escape in a style attribute without a function": (
                    valid_svg(body=r'<rect width="1" height="1" style="fill: \72ed"/>'),
                    "CSS escape",
                ),
                "escape in a presentation attribute": (
                    valid_svg(body=r'<rect width="1" height="1" fill="\75rl(other.svg#g)"/>'),
                    "CSS escape",
                ),
            }
        )

    def test_css_url_outside_the_file(self) -> None:
        self.assert_each_reported(
            {
                "style block": (
                    valid_svg(body="<style>.a { fill: url(https://example.com/p.svg#g); }</style>"),
                    "https://example.com/p.svg#g",
                ),
                "style block, quoted relative file": (
                    valid_svg(body="<style>.a { background: url( 'tile.png' ); }</style>"),
                    "tile.png",
                ),
                "style attribute": (
                    valid_svg(body='<rect width="1" height="1" style="fill: url(other.svg#g)"/>'),
                    "other.svg#g",
                ),
                "presentation attribute": (
                    valid_svg(body='<rect width="1" height="1" fill="url(https://example.com/g.svg#g)"/>'),
                    "https://example.com/g.svg#g",
                ),
                "uppercase function in a presentation attribute": (
                    valid_svg(body='<rect width="1" height="1" fill="URL(https://example.com/g.svg#g)"/>'),
                    "https://example.com/g.svg#g",
                ),
                "uppercase function in a style block": (
                    valid_svg(body="<style>.a { fill: Url(https://example.com/p.svg#g); }</style>"),
                    "https://example.com/p.svg#g",
                ),
            }
        )

    def test_css_string_ends_at_a_raw_newline_so_a_later_url_is_still_checked(self) -> None:
        css = '.a{font-family:"x\n ;background:url(https://evil.example/x.png);} .b{content:""}'
        self.assert_reported(valid_svg(body=f"<style>{css}</style>"), "https://evil.example/x.png")

    def test_unquoted_css_url_is_raw_text_so_a_comment_opener_inside_it_hides_nothing(self) -> None:
        css = ".a{background:url(#a/*) ,url(https://evil.example/x) */)}"
        self.assert_reported(valid_svg(body=f"<style>{css}</style>"), "https://evil.example/x")

    def test_css_url_whose_quoted_string_breaks_at_a_newline_is_reported_as_unterminated(self) -> None:
        css = '.a{background:url("#a\n);}'
        self.assert_reported(valid_svg(body=f"<style>{css}</style>"), "unterminated CSS URL")

    def test_css_image_functions_pointing_outside_the_file(self) -> None:
        self.assert_each_reported(
            {
                "image in a style block": (
                    valid_svg(body='<style>.a { background: image("https://example.com/b.png"); }</style>'),
                    "https://example.com/b.png",
                ),
                "image-set in a style attribute": (
                    valid_svg(
                        body='<rect width="1" height="1" style="background: image-set(\'https://example.com/a.png\' 1x)"/>'
                    ),
                    "example.com/a.png",
                ),
                "image-set with a descriptor in a style block": (
                    valid_svg(body="<style>.a { background: image-set('https://example.com/y.png' 2x); }</style>"),
                    "references 'https://example.com/y.png' outside the file",
                ),
                "image-set nested in another image function": (
                    valid_svg(
                        body='<style>.a { background: cross-fade(image-set("https://example.com/nested.png" 1x), '
                        "url(#preview)); }</style>"
                    ),
                    "references 'https://example.com/nested.png' outside the file",
                ),
                "image-set of an unquoted name in a presentation attribute": (
                    valid_svg(body='<rect width="1" height="1" fill="image-set(other.png 1x)"/>'),
                    "references the unquoted image 'other.png' outside the file",
                ),
            }
        )

    def test_several_problems_in_one_file_are_all_reported(self) -> None:
        text = changed(' role="img"', "", valid_svg(body="<script>1</script>"))
        path = self.write("bad.svg", text)
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stdout + result.stderr)
        self.assertIn('role="img"', result.stdout)
        self.assertIn("<script>", result.stdout)


class PathArgumentTests(SvgTestCase):
    def test_folder_is_searched_recursively_and_only_svg_files_are_read(self) -> None:
        _ = self.write("diagrams/good.svg", VALID)
        bad = self.write("diagrams/deep/er/bad.svg", valid_svg(body="<script>1</script>"))
        _ = self.write("diagrams/notes.txt", "<script>not an svg</script>")
        result = self.run_script("check", self.root / "diagrams")
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stdout + result.stderr)
        self.assertEqual(result.stdout, f"{bad}: contains a <script> element\n")

    def test_clean_folder_exits_zero(self) -> None:
        _ = self.write("diagrams/one.svg", VALID)
        _ = self.write("diagrams/sub/two.svg", VALID)
        result = self.run_script("check", self.root / "diagrams")
        self.assertEqual(result.returncode, EXIT_OK, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_one_bad_file_among_several_arguments_fails_the_run_and_names_only_that_file(self) -> None:
        good = self.write("good.svg", VALID)
        bad = self.write("bad.svg", changed(' role="img"', ""))
        result = self.run_script("check", good, bad)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stdout + result.stderr)
        self.assertEqual(result.stdout, f'{bad}: the root lacks role="img"\n')

    def test_missing_path_exits_two(self) -> None:
        result = self.run_script("check", self.root / "absent.svg")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("no such file or folder", result.stderr)

    def test_folder_without_svg_files_exits_two(self) -> None:
        _ = self.write("empty/notes.txt", "not a diagram")
        result = self.run_script("check", self.root / "empty")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("no .svg files found", result.stderr)

    def test_check_without_a_path_and_no_command_exit_two(self) -> None:
        for arguments in (["check"], []):
            with self.subTest(arguments=arguments):
                result = self.run_script(*arguments)
                self.assertEqual(result.returncode, EXIT_USAGE)
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
