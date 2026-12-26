# Check a built site locally

After building Quartz to a fresh output directory, run:

```sh
python3 scripts/check-pages.py /path/to/the/built/site
```

This checks same-host links and assets referenced in HTML at the GitHub Pages
project URL, includes clean Quartz paths, and flags the known example draft if
it was rendered. It does not fetch offsite links, parse scripts or CSS, check
anchors, make a private-content determination, or deploy.

Run the small fixture suite with `python3 scripts/test-check-pages.py`. After
an approved custom-domain cutover, pass `--base https://erichatch.io/` against
the corresponding build. Review all intended public content independently;
even a draft in this public Git repository is visible as source.

To preview real pages and search with Quartz's clean article routes, use the
loopback-only server rather than plain `python3 -m http.server`:

```sh
python3 scripts/preview-pages.py /path/to/the/built/site
```

Open http://127.0.0.1:8000/erichatch.io/ on the same computer. Use `--root`
only for a build configured for the custom domain root. Stop with Ctrl-C.
A local preview does not prove hosted redirects, certificate or DNS behavior.
Run the route fixture checks with `python3 scripts/test-preview-pages.py`.

## Reading palette check

Run `python3 scripts/check-theme-contrast.py /path/to/the/built/site`
to check the emitted light/dark foreground palette on the plain reading surface
and the actual alpha-composited internal-link tint. This is a static ratio
guard for the named colors (4.5:1 target), not a full accessibility or browser
layout test. It does not prove computed styles, states, zoom, focus, keyboard
behavior, color vision accessibility, or WCAG conformance. Run its five
fixture tests with `python3 scripts/test-check-theme-contrast.py`.
