#!/usr/bin/env python3
import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("preview", Path(__file__).with_name("preview-pages.py"))
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)


class PreviewRoutes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "public"
        self.root.mkdir()
        (self.root / "posts").mkdir()
        (self.root / "posts" / "first.html").write_text("article")
        (self.root / "index.html").write_text("home")
        (self.root / "main.css").write_text("body")
        (self.root / "posts" / "two words.html").write_text("spaces")
        (Path(self.tmp.name) / "outside.html").write_text("private")
        (self.root / "outside.html").symlink_to(Path(self.tmp.name) / "outside.html")
        self.handler = object.__new__(preview.PagesHandler)
        self.handler.root = self.root
        self.handler.directory = str(self.root)
        self.handler.prefix = "/erichatch.io"

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, route, expected):
        self.assertEqual(Path(self.handler.translate_path(route)), self.root / expected)

    def test_clean_and_standard_routes(self):
        for route, expected in [
            ("/erichatch.io/posts/first", "posts/first.html"),
            ("/erichatch.io/posts/first?x=1", "posts/first.html"),
            ("/erichatch.io/posts/two%20words", "posts/two words.html"),
            ("/erichatch.io/main.css", "main.css"),
            ("/erichatch.io/posts/first.html", "posts/first.html"),
            ("/erichatch.io/", ""),
            ("/erichatch.io/posts/", "posts"),
            ("/erichatch.io/posts/missing", "posts/missing"),
        ]:
            with self.subTest(route=route):
                self.check(route, expected)

    def test_mount_boundary_and_symlink(self):
        for route in ["/", "/posts/first", "/erichatch.io-other/posts/first",
                      "/erichatch.io/outside", "/erichatch.io/outside.html"]:
            with self.subTest(route=route):
                self.check(route, ".preview-not-found")
        path = Path(self.handler.translate_path("/erichatch.io/../outside.html"))
        self.assertTrue(path.resolve().is_relative_to(self.root))

    def test_root_build(self):
        self.handler.prefix = ""
        self.check("/posts/first", "posts/first.html")
        self.check("/main.css", "main.css")


if __name__ == "__main__":
    unittest.main()
