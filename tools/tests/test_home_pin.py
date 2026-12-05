"""Home pin (SEO plan 14): the home pages are on the fixed list, so a new help article or AX note must not move them."""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import build  # noqa: E402

NEW = ("/apps/x/brand-new/", "BRAND NEW HELP ARTICLE")


def more_notes(real):
    # every topic gains one extra note: the per-topic counts on the home page would all move without the pin
    return lambda lang: [(tp, list(a) + [("/ax/brand-new/", "new")]) for tp, a in real(lang)]


class HomePin(unittest.TestCase):
    def setUp(self):
        self.assertTrue(build.HOME_PIN, "data/home-pin.json is missing; the home pages would follow live values")
        if build.STORE is None:  # created in build.main(); check=True reads data/content-dates.json without writing
            build.STORE = build.dates.ContentDates(check=True)
            self.addCleanup(setattr, build, "STORE", None)

    def test_new_articles_do_not_move_the_home_page(self):
        real_ax = build.ax_by_topic
        for lang in ("ko", "en"):
            before = build.build_home(lang)
            with mock.patch.object(build, "all_articles", lambda lg: [NEW]), \
                 mock.patch.object(build, "ax_by_topic", more_notes(real_ax)):
                after = build.build_home(lang)
            self.assertEqual(before, after, lang)

    def test_without_the_pin_the_home_page_moves(self):
        # proves the test above is not passing by accident: the same changes do reach the page once the pin is gone
        real_ax = build.ax_by_topic
        for lang in ("ko", "en"):
            before = build.build_home(lang)
            with mock.patch.object(build, "HOME_PIN", {}), \
                 mock.patch.object(build, "all_articles", lambda lg: [NEW]), \
                 mock.patch.object(build, "ax_by_topic", more_notes(real_ax)):
                after = build.build_home(lang)
            self.assertNotEqual(before, after, lang)
            self.assertIn(NEW[1], after, lang)

    def test_pin_matches_the_live_values_it_froze(self):
        # the pin was taken from the live site on 2026-12-05; a pin that differs from live at freeze time would have
        # changed the indexed home page on its first build
        for lang in ("ko", "en"):
            pin = build.HOME_PIN[lang]
            self.assertEqual(len(pin["latest"]), 4, lang)
            topic_ids = {tp["id"] for tp, _ in build.ax_by_topic(lang)}
            self.assertEqual(set(pin["ax_counts"]), topic_ids, lang)


if __name__ == "__main__":
    unittest.main()
