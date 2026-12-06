"""Merged pages (data/redirects.json): redirect stubs are not site pages, and the stub points where the content went."""
import json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import checks  # noqa: E402
import redirects  # noqa: E402
from fixture_site import good_site  # noqa: E402

SITE = "https://sugarmount21.com"


def with_redirects(pairs):
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "data"))
    with open(os.path.join(d, "data", "redirects.json"), "w", encoding="utf-8") as f:
        json.dump({"redirects": [{"from": a, "to": b} for a, b in pairs]}, f)
    return d


class RedirectsTest(unittest.TestCase):
    def test_load_maps_relpath_to_target(self):
        d = with_redirects([("/apps/x/old/", "/apps/x/new/#old")])
        self.assertEqual(redirects.load(d), {"apps/x/old/index.html": "/apps/x/new/#old"})

    def test_load_rejects_self_redirect(self):
        d = with_redirects([("/apps/x/old/", "/apps/x/old/#a")])
        with self.assertRaises(SystemExit):
            redirects.load(d)

    def test_stub_canonical_drops_fragment_and_refresh_keeps_it(self):
        s = redirects.page_html("apps/x/old/index.html", "/apps/x/new/#old", SITE, "ko")
        self.assertIn('<link rel="canonical" href="https://sugarmount21.com/apps/x/new/">', s)
        self.assertIn('content="0; url=https://sugarmount21.com/apps/x/new/#old"', s)
        self.assertNotIn("noindex", s)

    def test_stub_is_not_a_checked_page(self):
        # a stub has no description, <main> or hreflang: the gates must not see it, or every merge fails the build
        d = with_redirects([("/apps/x/old/", "/apps/x/new/")])
        out = good_site()
        out["apps/x/old/index.html"] = redirects.page_html("apps/x/old/index.html", "/apps/x/new/", SITE, "ko")
        self.assertNotIn("apps/x/old/index.html", checks.Site(d, out).html_pages())
        plain = tempfile.mkdtemp()
        self.assertIn("apps/x/old/index.html", checks.Site(plain, out).html_pages())


if __name__ == "__main__":
    unittest.main()
