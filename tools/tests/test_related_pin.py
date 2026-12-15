"""Related pin (SEO plan 14): the AX notes on the fixed list must keep their "More AX notes" list when new notes come out."""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import build  # noqa: E402

# the AX notes on the fixed list (ax-notes-desk SEO-PLAN-14, 2026-12-05); the other five fixed pages have no such list
FIXED_AX = ["/en/ax/android-assets-gz-suffix/", "/en/ax/build-measures-contrast/", "/en/ax/hwp-hancom-resave-check/",
            "/en/ax/integration-review-defects/", "/en/ax/llm-explain-cost-limits/", "/en/ax/result-card-tap-through/",
            "/en/ax/string-version-compare/", "/en/ax/subagent-brief-rules/",
            "/ax/adsense-low-value-replicated-content/"]  # indexed 2026-12-12, added to the fixed list
NEW = ("/en/ax/brand-new/", "BRAND NEW AX NOTE")


def relpath(u): return u.lstrip("/") + "index.html"


def new_note_wins(path, lang, tp, pool, n):
    # what a new note does to the ranking: it takes a slot in the list (2026-12-06, two fixed pages moved this way)
    return [NEW] + [(u, h) for u, h in pool if u != path][:n - 1], True


class RelatedPin(unittest.TestCase):
    def setUp(self):
        self.assertTrue(build.RELATED_PIN, "data/related-pin.json is missing; the fixed notes would follow live values")
        if build.STORE is None:  # created in build.main(); check=True reads data/content-dates.json without writing
            build.STORE = build.dates.ContentDates(check=True)
            self.addCleanup(setattr, build, "STORE", None)

    def test_every_fixed_note_is_pinned(self):
        self.assertEqual(sorted(build.RELATED_PIN), sorted(FIXED_AX))
        for u, pin in build.RELATED_PIN.items():
            self.assertTrue(pin["related"], u)
            for link, h1 in pin["related"]:
                self.assertTrue(build.exists(relpath(link)), (u, link))  # a pinned link must not go dead

    def test_a_new_note_does_not_move_the_fixed_notes(self):
        for u in FIXED_AX:
            before = build.wrap_hand(relpath(u))
            with mock.patch.object(build, "ax_related", new_note_wins):
                after = build.wrap_hand(relpath(u))
            self.assertEqual(before, after, u)

    def test_without_the_pin_the_fixed_notes_move(self):
        # proves the test above is not passing by accident: the same ranking change reaches the page once the pin is gone
        for u in FIXED_AX:
            before = build.wrap_hand(relpath(u))
            with mock.patch.object(build, "RELATED_PIN", {}), mock.patch.object(build, "ax_related", new_note_wins):
                after = build.wrap_hand(relpath(u))
            self.assertNotEqual(before, after, u)
            self.assertIn(NEW[1], after, u)


if __name__ == "__main__":
    unittest.main()
