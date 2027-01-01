# Contributing

Spinning Top has two deliberate surfaces: a Python local app and a static GitHub Pages version. Keep their differences documented and tested.

## Development

Python 3.9+ is supported.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts\validate_catalog.py
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe app.py
```

Artwork rules live in `artwork/` and are shared by both surfaces. Read [docs/artwork.md](docs/artwork.md) before changing imagery, composition, or SVG output. Bump `artwork/versions.py` when a change must invalidate cached plates. Regenerate the fixed review sample with:

```powershell
.venv\Scripts\python.exe scripts\artwork_review.py
```

Build and test the static site. The smoke test starts its own local server and closes it when the test finishes.

```powershell
.venv\Scripts\python.exe build_site.py
.venv\Scripts\python.exe -m pip install playwright
.venv\Scripts\python.exe -m playwright install chromium
.venv\Scripts\python.exe tests\site_smoke.py
```

For a manual preview, run `.venv\Scripts\python.exe -m http.server 8080 --bind 127.0.0.1 --directory _site`. Open `http://127.0.0.1:8080/` and press Ctrl+C in the terminal when done.

## Data changes

- Run `catalog.py` and `cache_articles.py` only against the documented Wikipedia source categories.
- Record the snapshot date, row count, source URL, and command in [docs/data-provenance.md](docs/data-provenance.md).
- Run `scripts/validate_catalog.py`; duplicate IDs, duplicate page IDs and missing article records fail validation. Case-only title differences require distinct, source-backed entries from different years. The validator allows historical articles up to the greater of 50 records or 5% of all article records, rounded down.
- Keep article attribution and `intro_source` intact.
- Do not commit `data/runtime/`, SQLite databases, caches, generated `_site/`, or private draw history.
- Images remain externally hosted and have individual licenses; code licensing does not replace content licensing.
- Do not describe algorithm plates as Wikipedia images, official posters, or proof of plot understanding.
- Do not add a per-show artwork override to make one title look better. Extend a generic rule or record an abstract fallback.

## Pull requests

Add regression tests for discovery, storage, catalogue validation, or static-site behavior. Include screenshots for visible UI changes. Maintainers perform releases and deploy Pages.

Security issues must follow [SECURITY.md](SECURITY.md), not the public issue tracker.
