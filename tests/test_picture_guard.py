# -*- coding: utf-8 -*-
"""data/picture_guard.py and robots_check.py's warn-only hosts, with every request stubbed:
no test here reaches a picture or a robots.txt.

    python3 -m unittest discover tests
"""
import contextlib, io, os, re, sys, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "data"))
import picture_guard as G          # noqa: E402
import robots_check                # noqa: E402

REFUSED = [
    "https://www.muis.ee/digitaalhoidla/api/meedia/pisipilt?id=123",
    "https://opendata.muis.ee/dhmedia/123",
    "https://digikogu.ekm.ee/static/preview/image/a/b/t2_c.jpg",
    "https://cms.tutar.ee/uploads/gallery/_frontendDisplay/image00006.jpeg?v=2026-10-01T11%3A07%3A55.000Z",
    "https://alleegalerii.ee/wp-content/uploads/2026/10/a.jpg",
    "https://www.alleegalerii.ee/wp-content/uploads/2026/10/a.jpg",
]


class Resp:
    status = 200
    def __init__(self, txt): self.txt = txt
    def read(self, *a): return self.txt.encode()
    def __enter__(self): return self
    def __exit__(self, *a): return False


def robots_files(files):
    """urlopen that answers robots.txt from `files` by host, refuses anything else, and logs"""
    calls = []
    def urlopen(req, timeout=None):
        url = req.full_url; calls.append(url)
        assert url.endswith("/robots.txt"), url
        host = url.split("/")[2]
        if host not in files: raise OSError("no answer")
        return Resp(files[host])
    return urlopen, calls


class Guard(unittest.TestCase):
    def setUp(self): G._live.clear()

    def test_the_four_hosts_stay_shut_with_no_request_even_when_robots_cannot_be_read(self):
        urlopen, calls = robots_files({})
        with mock.patch("urllib.request.urlopen", urlopen):
            for u in REFUSED: self.assertFalse(G.may_read(u), u)
        self.assertEqual(calls, [])

    def test_what_those_hosts_allow_stays_open(self):
        urlopen, _ = robots_files({})
        with mock.patch("urllib.request.urlopen", urlopen):
            self.assertTrue(G.may_read("https://digikogu.ekm.ee/ekm/search/?_page=2&searchtype=simple"))
            self.assertTrue(G.may_read("https://www.tutar.ee/uploads/a.jpg"))

    def test_a_live_file_is_read_once_and_its_wildcards_honoured(self):
        urlopen, calls = robots_files({"a.ee": "User-agent: *\nDisallow: /*.png$\nDisallow: /private\nAllow: /private/open\n"})
        with mock.patch("urllib.request.urlopen", urlopen):
            self.assertFalse(G.may_read("https://a.ee/x/y.png"))
            self.assertTrue(G.may_read("https://a.ee/x/y.png?size=2"))
            self.assertFalse(G.may_read("https://a.ee/private/a.jpg"))
            self.assertTrue(G.may_read("https://a.ee/private/open/a.jpg"))
        self.assertEqual(calls, ["https://a.ee/robots.txt"])

    def test_a_refusal_to_claudebot_or_to_our_agent_counts(self):
        urlopen, _ = robots_files({"a.ee": "User-agent: ClaudeBot\nDisallow: /pics\n",
                                   "b.ee": "User-agent: EstonianArtCatalogue\nDisallow: /\n",
                                   "c.ee": "User-agent: *\nContent-Signal: search=no\n",
                                   "d.ee": "User-agent: SomeoneElse\nDisallow: /\n"})
        with mock.patch("urllib.request.urlopen", urlopen):
            self.assertFalse(G.may_read("https://a.ee/pics/a.jpg"))
            self.assertTrue(G.may_read("https://a.ee/other/a.jpg"))
            self.assertFalse(G.may_read("https://b.ee/a.jpg"))
            self.assertFalse(G.may_read("https://c.ee/a.jpg"))
            self.assertTrue(G.may_read("https://d.ee/a.jpg"))

    def test_another_host_with_no_file_to_read_is_a_yes(self):
        urlopen, _ = robots_files({})
        with mock.patch("urllib.request.urlopen", urlopen):
            self.assertTrue(G.may_read("https://a.ee/a.jpg"))

    def test_readable_keeps_the_order_and_prints_the_count_per_host(self):
        urlopen, _ = robots_files({})
        items = [("m", "123"), ("g", "https://a.ee/1.jpg"), ("m", "456"), ("g", "https://cms.tutar.ee/uploads/1.jpg"), ("g", "https://a.ee/2.jpg")]
        url = lambda t: "https://www.muis.ee/digitaalhoidla/api/meedia/pisipilt?id=" + t[1] if t[0] == "m" else t[1]
        out = io.StringIO()
        with mock.patch("urllib.request.urlopen", urlopen), contextlib.redirect_stdout(out):
            self.assertEqual(G.readable(items, url, "test"), [items[1], items[4]])
        self.assertIn("test: 3 of 5 pictures", out.getvalue())
        self.assertIn("cms.tutar.ee 1, www.muis.ee 2", out.getvalue())

    def test_nothing_refused_still_says_so(self):
        urlopen, _ = robots_files({})
        out = io.StringIO()
        with mock.patch("urllib.request.urlopen", urlopen), contextlib.redirect_stdout(out):
            self.assertEqual(G.readable([], label="test"), [])
        self.assertIn("test: 0 of 0 pictures", out.getvalue())


class EveryReader(unittest.TestCase):
    def test_every_script_that_opens_a_picture_asks_the_guard(self):
        data = os.path.join(HERE, "..", "data")
        # a retired one-off for a source already dropped: it reads nothing in any run
        known = {"kipskassid_check.py"}
        for f in sorted(os.listdir(data)):
            if not f.endswith(".py") or f in known or f == "picture_guard.py": continue
            with open(os.path.join(data, f), encoding="utf-8") as fh: src = fh.read()
            if re.search(r"Image\.open\(|\"Range\"|jpeg_size|size_of\(", src):
                self.assertIn("from picture_guard import readable", src, f)
                self.assertIn("readable(", src.split("from picture_guard import readable", 1)[1], f)

    def test_the_smoke_tests_chrome_stays_off_every_pinned_host(self):
        with open(os.path.join(HERE, "..", "check_site.js"), encoding="utf-8") as fh: src = fh.read()
        listed = re.search(r"const REFUSED = \[(.*?)\]", src).group(1)
        for h in G.PINNED: self.assertIn(f'"{h}"', listed)


class WarnOnly(unittest.TestCase):
    def run_main(self, files):
        urlopen, calls = robots_files(files)
        out = io.StringIO()
        with mock.patch("urllib.request.urlopen", urlopen), contextlib.redirect_stdout(out):
            robots_check.main()
        return out.getvalue(), calls

    def test_the_watch_hosts_warn_and_do_not_stop_the_run(self):
        files = {h: "User-agent: *\nDisallow:\n" for h in robots_check.HOSTS}
        files.update({"www.muis.ee": G.MUIS, "opendata.muis.ee": G.MUIS, "cms.tutar.ee": "",           # Tütar opened up
                      "digikogu.ekm.ee": "User-agent: *\nDisallow: /static\n", "alleegalerii.ee": G.ALLEE,
                      "artrovert.ee": "User-agent: *\nDisallow: /wp-content\n"})                         # a new refusal
        out, calls = self.run_main(files)                                                                # images.auctionet.com: no answer
        self.assertIn("none says no", out)
        self.assertTrue(re.search(r"shut\s+www\.muis\.ee", out), out)
        self.assertTrue(re.search(r"WARN\s+cms\.tutar\.ee .*no longer", out), out)
        self.assertTrue(re.search(r"WARN\s+artrovert\.ee .*closes", out), out)
        self.assertTrue(re.search(r"\?\s+images\.auctionet\.com", out), out)
        self.assertTrue(all(c.endswith("/robots.txt") for c in calls))
        for h in G.PINNED:
            self.assertNotIn(h, robots_check.HOSTS)      # HOSTS is a hard stop

    def test_a_refusal_in_hosts_still_stops_the_run(self):
        files = {h: "User-agent: *\nDisallow:\n" for h in robots_check.HOSTS}
        files["haus.ee"] = "User-agent: *\nDisallow: /\n"
        with self.assertRaises(SystemExit) as e: self.run_main(files)
        self.assertEqual(e.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
