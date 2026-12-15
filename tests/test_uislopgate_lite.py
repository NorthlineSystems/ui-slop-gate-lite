import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import uislopgate_lite as ug  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as _pw:
        _pw.chromium.launch().close()
    HAVE_BROWSER = True
except Exception:
    HAVE_BROWSER = False


class ContrastMath(unittest.TestCase):
    def test_black_on_white_is_21(self):
        self.assertAlmostEqual(ug.contrast_ratio([0, 0, 0], [255, 255, 255]), 21.0, places=2)

    def test_same_colour_is_1(self):
        self.assertAlmostEqual(ug.contrast_ratio([10, 20, 30], [10, 20, 30]), 1.0, places=3)

    def test_grey_777_on_white_just_fails_aa(self):
        r = ug.contrast_ratio([0x77, 0x77, 0x77], [255, 255, 255])
        self.assertTrue(4.4 < r < 4.5, r)

    def test_large_text_rule(self):
        self.assertTrue(ug.is_large_text(24, 400))
        self.assertTrue(ug.is_large_text(19, 700))
        self.assertFalse(ug.is_large_text(19, 400))
        self.assertFalse(ug.is_large_text(16, 700))


class Evaluate(unittest.TestCase):
    def raw(self, **kw):
        base = {"vw": 375, "overflow": None, "taps": [], "texts": [], "skipped": 0}
        base.update(kw)
        return base

    def test_overflow_is_fail(self):
        ov = {"docW": 924, "items": [{"idx": 0, "sel": "div.pricing", "right": 924, "width": 900}]}
        f = ug.evaluate(self.raw(overflow=ov), "mobile")
        self.assertEqual(len(f["UG01"]), 2)
        self.assertIn("549px wider", f["UG01"][0]["msg"])

    def test_tap_target_levels(self):
        taps = [
            {"idx": 0, "sel": "a", "text": "tiny", "w": 40, "h": 18},
            {"idx": 1, "sel": "button", "text": "meh", "w": 80, "h": 36},
            {"idx": 2, "sel": "button", "text": "ok", "w": 80, "h": 48},
        ]
        mobile = ug.evaluate(self.raw(taps=taps), "mobile")["UG02"]
        self.assertEqual([x["level"] for x in mobile], ["FAIL", "WARN"])
        desktop = ug.evaluate(self.raw(taps=taps), "desktop")["UG02"]
        self.assertEqual([x["level"] for x in desktop], ["FAIL"])  # 44px advice is touch-only

    def test_contrast_uses_large_text_threshold(self):
        grey = {"idx": 0, "sel": "p", "text": "x", "fg": [0x88, 0x88, 0x88], "bg": [255, 255, 255], "size": 16, "weight": 400}
        big = dict(grey, size=32)
        self.assertEqual(len(ug.evaluate(self.raw(texts=[grey]), "desktop")["UG03"]), 1)
        self.assertEqual(len(ug.evaluate(self.raw(texts=[big]), "desktop")["UG03"]), 0)  # 3.5:1 is enough for large text


@unittest.skipUnless(HAVE_BROWSER, "Playwright + Chromium not installed")
class EndToEnd(unittest.TestCase):
    def run_tool(self, page):
        with tempfile.TemporaryDirectory() as out:
            p = subprocess.run([sys.executable, str(ROOT / "scripts" / "uislopgate_lite.py"), str(ROOT / "demo" / page), "--out", out],
                               capture_output=True, text=True, timeout=180)
            files = sorted(x.name for x in Path(out).iterdir())
            return p.returncode, p.stdout, files

    def test_broken_page_fails_with_all_three_checks(self):
        code, out, files = self.run_tool("broken.html")
        self.assertEqual(code, 1, out)
        for needle in ("Verdict: FAIL", "[FAIL] UG01", "[FAIL] UG02", "[FAIL] UG03"):
            self.assertIn(needle, out)
        self.assertIn("report.html", files)
        self.assertIn("report.md", files)
        self.assertEqual(len([f for f in files if f.endswith(".png")]), 3)

    def test_clean_page_passes(self):
        code, out, _ = self.run_tool("clean.html")
        self.assertEqual(code, 0, out)
        self.assertIn("Verdict: PASS", out)


if __name__ == "__main__":
    unittest.main()
