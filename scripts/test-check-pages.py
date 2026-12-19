import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

spec = importlib.util.spec_from_file_location("checker", Path(__file__).with_name("check-pages.py"))
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class PagesCheck(unittest.TestCase):
    def test_quartz_preview_and_root(self):
        with TemporaryDirectory() as work:
            root = Path(work)
            (root / "posts").mkdir()
            (root / "index.html").write_text('<a href="posts/">Notes</a><img src="figure%20one.png?x=1">')
            (root / "posts" / "index.html").write_text('<a href="../">Home</a><a href="https://example.org/">Offsite</a>')
            (root / "figure one.png").touch()
            for base in (checker.DEFAULT_BASE, "https://erichatch.io/"):
                self.assertEqual(checker.check(root, base), (3, []))

    def test_broken_link_prefix_and_draft(self):
        with TemporaryDirectory() as work:
            root = Path(work)
            (root / "posts").mkdir()
            (root / "index.html").write_text('<a href="/posts/">Notes</a><img src="missing.png">')
            (root / "posts" / "example-draft.html").touch()
            count, errors = checker.check(root, checker.DEFAULT_BASE)
            self.assertEqual(count, 2)
            for reason in ("outside the site base", "missing generated target", "example draft"):
                self.assertTrue(any(reason in error for error in errors))

    def test_missing_output(self):
        with TemporaryDirectory() as work:
            self.assertIn("missing index.html", checker.check(Path(work), checker.DEFAULT_BASE)[1][0])


if __name__ == "__main__":
    unittest.main()
