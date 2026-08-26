# S.T.A.R.K. Agency — Website CTF

A story-driven, browser-based CTF built with Flask. Players chase a hacker
across nine locations, submitting a flag at each stop to unlock the next.
Progress is tracked server-side via a signed session, so stages can't be
skipped by guessing a URL.

## Running it

```bash
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000

## Structure

- `app.py` — routes, stage order/gating, flag checking
- `templates/` — all pages (`base.html` is the shared layout/theme; each
  stop's story lives in `templates/stages/<key>.html`)
- `static/css/style.css` — the whole visual theme (dark "dossier/terminal"
  look, animated route tracker, flame flicker, etc.)

## Customizing

- **Flags**: edit the `flag` field per stage in the `STAGES` list in
  `app.py`.
- **Story**: edit the corresponding template in `templates/stages/`.
- **Reordering / adding stops**: add an entry to `STAGES` in `app.py` and
  create a matching `templates/stages/<key>.html` (copy an existing one as
  a starting point — they all follow the same `dossier` layout and end
  with `{% include "_flag_panel.html" %}`).
- **Session secret**: set `STARK_SECRET_KEY` as an environment variable
  before running in anything other than a local/private setting.

Players can wipe their own progress and restart from the top via the
"Wipe case file" link in the header.
