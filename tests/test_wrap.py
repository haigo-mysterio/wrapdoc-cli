import unittest

from wrapdoc.wrap import wrap_text


class WrapProseTest(unittest.TestCase):
    def test_reflows_soft_wrapped_lines(self):
        source = "one two three four five six seven eight\n"
        result = wrap_text(source, 15)
        self.assertEqual(result, "one two three\nfour five six\nseven eight\n")

    def test_keeps_short_paragraph_on_one_line(self):
        self.assertEqual(wrap_text("hello there\n", 40), "hello there\n")

    def test_separates_paragraphs_with_blank_line(self):
        source = "alpha beta gamma\n\ndelta epsilon zeta\n"
        result = wrap_text(source, 10)
        self.assertEqual(result, "alpha beta\ngamma\n\ndelta\nepsilon\nzeta\n")

    def test_preserves_fenced_code(self):
        source = (
            "text before the block that should wrap\n"
            "\n"
            "```python\n"
            "print('this line stays exactly as written even when it is long')\n"
            "```\n"
            "\n"
            "text after\n"
        )
        result = wrap_text(source, 20)
        self.assertIn(
            "print('this line stays exactly as written even when it is long')\n",
            result,
        )
        self.assertIn("text before the\nblock that should\nwrap\n", result)

    def test_preserves_indented_code(self):
        source = "example:\n\n    x = 1\n    y = 2\n"
        self.assertEqual(wrap_text(source, 30), source)

    def test_headings_stay_on_one_line(self):
        heading = "# a heading that is longer than the width\n"
        self.assertEqual(wrap_text(heading, 20), heading)

    def test_rejects_narrow_width(self):
        with self.assertRaises(ValueError):
            wrap_text("hello\n", 4)


if __name__ == "__main__":
    unittest.main()
