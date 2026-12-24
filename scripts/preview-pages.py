#!/usr/bin/env python3
"""Loopback-only preview for a built Quartz site with clean article URLs."""
from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


class PagesHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, directory, prefix="/erichatch.io", **kwargs):
        self.root = Path(directory).resolve(strict=True)
        self.prefix = prefix
        super().__init__(*args, directory=str(self.root), **kwargs)

    def translate_path(self, path):
        route = urlsplit(path).path
        # Keep the project path exact. Never serve the parent of the build.
        if self.prefix and not (route == self.prefix or route.startswith(self.prefix + "/")):
            return str(self.root / ".preview-not-found")
        relative = route[len(self.prefix):] or "/"
        mapped = Path(super().translate_path(relative))
        # Quartz emits article.html for the clean article route.
        if not relative.endswith("/") and not mapped.exists() and not mapped.suffix:
            clean = mapped.with_suffix(".html")
            if clean.is_file():
                mapped = clean
        if not mapped.resolve().is_relative_to(self.root):
            return str(self.root / ".preview-not-found")
        return str(mapped)

    def list_directory(self, path):
        self.send_error(404)
        return None


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Fresh Quartz output directory")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--root", action="store_true", help="Preview a build configured for the domain root")
    args = parser.parse_args()
    if not (args.directory / "index.html").is_file():
        parser.error("No index.html in the output directory")
    prefix = "" if args.root else "/erichatch.io"
    handler = partial(PagesHandler, directory=args.directory, prefix=prefix)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        print(f"Preview: http://127.0.0.1:{server.server_port}{prefix}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
