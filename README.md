# whistleblwrs.com · VAR Error Tracker 26/27

Every Premier League VAR error of 2026/27, logged as it happens.

- `data/` — the case data (`links.json`, `verdicts.json`); `src/make_data.py` holds the case log and builds `data/cases.json`.
- `src/build.py` — builds the static site into `docs/` (GitHub Pages serves `docs/` on `main`).
- `src/shoot.py` — renders the link-preview images and review stills.

Update: edit the data, run `python3 src/make_data.py && python3 src/build.py && python3 src/shoot.py --og-only`, commit, push.
