# Spinning Top

Draw a musical each day, read its Wikipedia summary and follow the sources. Refresh in the same browser to return to today’s choice.

[简体中文与数据参考](README.zh-CN.md) · [Live site](https://styayur.github.io/musical-spinningtop/) · [Releases](https://github.com/styayur/musical-spinningtop/releases) · [Data provenance](docs/data-provenance.md)

**Experimental.** The catalogue snapshot from 25 September 2026 (UTC+8) contains 2,650 titles, including some related forms of theatre. Coverage, metadata and artwork vary. For current performances and tickets, check the theatre’s own listings.

Each show has an original offline SVG plate derived from its local title and summary. That plate is a conceptual drawing, not a plot reading, poster, or Wikipedia image. See [docs/artwork.md](docs/artwork.md).

![Borderless artwork, programme synopsis and sharing action](docs/ui-sharing-review/desktop-en.png)

## Use the web edition

Open the [GitHub Pages site](https://styayur.github.io/musical-spinningtop/). It needs no Python and uses `crypto.getRandomValues` with rejection sampling plus IndexedDB transactions. A day's first visit saves that day's draw; refresh and catalogue updates preserve it. Daily and free-draw modes each avoid repeats within their own cycle, but can overlap with each other.

Dates follow the browser timezone. An unopened past/future date gets its draw when first visited; this is not a historical performance archive. Tabs share browser storage, while devices/browsers have independent histories. Clearing site data resets them.

The site caches catalogue data after its first download and uses summaries from its published snapshot. It has no offline app shell: reopening without a network depends on the browser's page cache. Algorithm plates are part of the published files. Unverified remote covers are retained as source data and are not the main image. “Check catalogue updates” downloads a published snapshot; it does not crawl Wikipedia in the browser.

## Share a work

The share icon below the card actions opens device sharing (when supported), X, Facebook, WhatsApp, Threads, copy-link and save-card options. Sharing is always initiated by you; nothing is posted automatically. Platform previews may differ. Save the 1200 × 630 original-art PNG and attach it manually when a platform cannot attach an image from a link.

Share card cache version 2 uses resvg-py for offline PNG rendering and fontTools for the bundled Noto Serif CJK font metrics. PyPNG checks the output during review. The deployed site does not need these packages or the font file.

Each published work has a stable `works/<encoded-id>.html` URL. Opening it shows that work in a read-only mode, without drawing, consuming a cycle or changing a saved day. Choose **today** or **explore** explicitly to leave this mode. Unknown/removed works show an unavailable page; local-only works cannot advertise a public share link. Flask shares the published HTTPS URL, never localhost. Work pages contain Open Graph/X Card metadata directly in HTML.

The invitation and share controls follow the browser's preferred language: Chinese for `zh` variants, English otherwise. Work text and the rest of the interface are not automatically translated.

Local share links are unverified until checked against the public catalogue. Local-only works can still be saved as cards. See the [sharing examples](docs/ui-sharing-review/verification.md).

## Start Flask

Requires Python 3.9+; recorded maintainer validation used Windows/Python 3.14. macOS/Linux use `.venv/bin/python` in place of the Windows venv path.

```powershell
git clone https://github.com/styayur/musical-spinningtop.git
cd musical-spinningtop
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

The Flask app listens on `127.0.0.1:5000`. Change port and suppress automatic browser opening with:

```powershell
.venv\Scripts\python.exe app.py 8000 --no-browser
```

`PORT`, `NO_BROWSER=1` and `SPINNINGTOP_DATA_DIR` also configure startup. The data directory defaults to `data/runtime`; preserve its SQLite database to keep draw history, cycles, cached details, and generated plates. Installs sharing that directory share daily results; draws use the host's local date.

The local app uses `secrets.choice` and SQLite `BEGIN IMMEDIATE` transactions. It can fetch details and refresh the catalogue directly from Wikipedia. Complete refreshes replace the catalogue; failures retain the old one. Startup attempts refresh when the local catalogue is over seven days old. Free draws use POST and are not blindly retried after uncertain network outcomes.

## Data and content boundaries

The bundled snapshot traversed 156 direct year categories under Wikipedia's Musicals by year, handled pagination, deduplicated page IDs and excluded 26 identified non-target entries from 2,676 candidates. The recorded result is 2,650. It does not recursively include musical-film categories or certify a uniform Broadway premiere year.

Flask prefers Chinese Wikipedia when available. The static edition uses bundled Chinese summaries or English excerpts. Some entries lack an introduction. They are excerpts, not official synopses or new machine translations. Each item retains source links. Remote images remain externally linked and are not mirrored. They are shown as the main image only with an explicit verified-reuse mark; otherwise the page shows the original plate. Official links are limited to maintained entries; the Fever button performs a site search and does not establish current performances or ticket availability.

Catalogue and article requests run one at a time, with up to three attempts for transient errors. See the [Wikimedia refresh policy](docs/wikimedia-refresh.md), [source/rebuild details](docs/data-provenance.md) and the [full reference](README.zh-CN.md#数据范围与来源). Run the offline validator before submitting catalogue changes:

```powershell
.venv\Scripts\python.exe scripts/validate_catalog.py
```

## Tests and static builds

This repository is the sole application upstream for future website integration. Use a pinned checkout and the Python environment above to build either target. The personal output is designed for `/spinningtop/`; it is not a live deployment. GitHub's existing `.html` work links remain unchanged. See the [integration contract](docs/deployment-integration.md) for manifest verification, extensionless routes, CSP/404 requirements and offline Flask configuration, and [dual-target evidence](docs/portable-deployment/verification.md). Histories remain independent across origins.

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe build_site.py
.venv\Scripts\python.exe -m http.server 8080 --bind 127.0.0.1 --directory _site
```

Open `http://127.0.0.1:8080/` for a manual preview. Stop the server with Ctrl+C before continuing. The optional Flask smoke test starts its own temporary server and database when called without a URL. Passing a URL instead writes draws to that instance. `python scripts/artwork_review.py` regenerates the fixed visual sample; it is not required for CI.

```powershell
.venv\Scripts\python.exe -m pip install playwright
.venv\Scripts\python.exe -m playwright install chromium
.venv\Scripts\python.exe tests/browser_smoke.py
.venv\Scripts\python.exe tests/site_smoke.py
```

`site_smoke.py` expects the static build first. Tests cover reachability/non-repeating cycles, persistence/concurrency, offline initial data, error dates, update fallback, pagination and desktop/mobile interactions. Statistical checks are not proof of physical randomness.

## Contributing and roadmap

Read [CONTRIBUTING.md](CONTRIBUTING.md); use [Issues](https://github.com/styayur/musical-spinningtop/issues) for redacted reproductions and [SECURITY.md](SECURITY.md) for vulnerabilities. Catalogue additions need real source IDs and reviewed exclusions. Do not commit runtime databases or represent example/excerpt content as official material.

Catalogue-pipeline maintenance remains next work; extra discovery modes are future ideas. Audio streaming, copyrighted recording downloads and user accounts are outside scope. The web page no longer offers a local-download button; local running stays documented here.

## License

Program code uses [AGPL-3.0](LICENSE). Bundled Wikipedia text excerpts use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) with original page/contributor history reachable through `intro_source`. Remote images retain individual terms and attribution at `image_source`; they are not downloaded into the bundle. Algorithm plates are program output and do not inherit Wikipedia image credit. Code licensing does not relicense content or grant image rights.
