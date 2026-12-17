"""og_check.compare: stale, missing and unused share images (no Pillow, no drawing)."""
import os, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import og_check  # noqa: E402


def put(root, path, data):
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as f:
        f.write(data)


class Compare(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo, self.drawn = os.path.join(self.tmp.name, "repo"), os.path.join(self.tmp.name, "drawn")
        for root in (self.repo, self.drawn):
            put(root, "assets/og/same.png", b"one")
            put(root, "assets/og/old.png", b"ten cars" if root == self.repo else b"eleven cars")
        put(self.drawn, "assets/og/new.png", b"new")
        put(self.repo, "assets/og/left-over.png", b"x")
        self.written = ["assets/og/same.png", "assets/og/old.png", "assets/og/new.png"]

    def test_stale_missing_unused(self):
        self.assertEqual(og_check.compare(self.repo, self.drawn, self.written),
                         (["assets/og/old.png"], ["assets/og/new.png"], ["assets/og/left-over.png"]))

    def test_svg_line_endings_are_not_stale(self):
        put(self.repo, "assets/favicon.svg", b"<svg>\r\n</svg>")
        put(self.drawn, "assets/favicon.svg", b"<svg>\n</svg>")
        self.assertNotIn("assets/favicon.svg", og_check.compare(self.repo, self.drawn, self.written + ["assets/favicon.svg"])[0])

    def test_png_line_ending_bytes_are_stale(self):
        put(self.repo, "assets/og/b.png", b"a\r\nb")
        put(self.drawn, "assets/og/b.png", b"a\nb")
        self.assertIn("assets/og/b.png", og_check.compare(self.repo, self.drawn, self.written + ["assets/og/b.png"])[0])


if __name__ == "__main__":
    unittest.main()
