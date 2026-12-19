#!/usr/bin/env python3
"""Check a built Quartz folder using its intended Pages URL; never deploy it."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

DEFAULT_BASE = "https://erichatch-1.github.io/erichatch.io/"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attributes):
        for key, val in attributes:
            if key in {"href", "src"} and val and not val.startswith("#"):
                self.links.append((self.getpos()[0], val))


def check(root, base):
    if not (root / "index.html").is_file():
        return 0, ["missing index.html: provide the generated site, not the source vault"]
    origin = urlsplit(base)
    prefix = origin.path.rstrip("/") + "/"
    errors, count = [], 0
    for page in sorted(root.rglob("*.html")):
        relative = page.relative_to(root).as_posix()
        if relative in {"posts/example-draft.html", "posts/example-draft/index.html"}:
            errors.append(f"{relative}: the example draft is part of the output")
        # Quartz directory indexes are served from the directory route.
        route = relative.removesuffix("index.html") if page.name == "index.html" else relative
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8"))
        for line, value in parser.links:
            loc = urlsplit(urljoin(base, route))
            link = urlsplit(urljoin(loc.geturl(), value))
            if link.scheme not in {"http", "https"} or link.netloc != origin.netloc:
                continue
            count += 1
            path = unquote(link.path)
            if path == prefix.rstrip("/"):
                path = prefix
            if not path.startswith(prefix):
                errors.append(f"{relative}:{line}: outside the site base: {value}")
                continue
            name = path[len(prefix):]
            if any(part in {".", ".."} for part in name.split("/")):
                errors.append(f"{relative}:{line}: invalid local path: {value}")
                continue
            target = root / name
            candidates = [target, target / "index.html"]
            if name and not name.endswith("/"):
                candidates.append(target.with_suffix(target.suffix + ".html"))
            if not any(p.is_file() and p.resolve().is_relative_to(root) for p in candidates):
                errors.append(f"{relative}:{line}: missing generated target: {value}")
    return count, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="generated Quartz directory")
    parser.add_argument("--base", default=DEFAULT_BASE, help="intended public base URL, e.g. https://erichatch.io/")
    args = parser.parse_args()
    base = urlsplit(args.base)
    if base.scheme != "https" or not base.netloc or base.query or base.fragment:
        parser.error("--base must be an HTTPS URL without a query or fragment")
    count, errors = check(args.output.resolve(), args.base.rstrip("/") + "/")
    for error in errors:
        print(error)
    print(f"Checked {count} same-site references; {len(errors)} errors.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
